"""DocuWare-julkaisu (Pukkila): kokouslista kunnan sivulta, kokouksen asiakirjat
DocuWaren latauspalvelusta (rcipservices.dwres.es) ja pykälät koko kokouksen PDF:stä.

  python3 tools/hae_docuware.py lista <listaussivun osoite>
  python3 tools/hae_docuware.py pykalat <kokoussivun osoite>
  python3 tools/hae_docuware.py teksti "<pöytäkirja-PDF:n osoite>#pykala-<nro>"

Pykälän osoite on kokouksen PDF:n osoite ja perässä #pykala-<nro>. Fragmenttia ei lähetetä
palvelimelle, joten hae_lahteet.py hakee koko kokouksen PDF:n faktantarkistajalle.
Pukkilan pöytäkirjan otsikkona voi olla "ASIALISTA": pöytäkirjaksi tunnistetaan asiakirja,
jonka nimi kokoussivulla on "Pöytäkirja" tai jonka tekstissä on tarkastusmerkintä.
"""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verkko import hae, pura, on_pdf, pdf_tekstiksi

_valimuisti = {}


def _sivu(url):
    t, ty = hae(url.strip())
    if not t:
        raise RuntimeError(f"Haku epäonnistui: {url}")
    return t, ty


def _pvm(s):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else ""


def kokoukset(listaus):
    t, ty = _sivu(listaus)
    t = pura(t, ty)
    tulos = []
    for e in re.findall(r'<div class="nl_element">(.*?)</div>', t, re.S):
        m = re.search(r'<h2>\s*<a href="\s*([^"]+?)\s*"[^>]*>(.*?)</a>', e, re.S)
        p = re.search(r'class="stocklink">([^<]+)<', e)
        if not m:
            continue
        nimi = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))).strip()
        n = re.match(r"(.+?)\s+(\d+)\s*/\s*(\d{4})", nimi)
        toimielin = n.group(1).strip() if n else nimi
        pvm = _pvm(p.group(1) if p else nimi)
        kid = f"{toimielin.replace(' ', '_')}_{n.group(2)}-{n.group(3)}" if n else f"{toimielin.replace(' ', '_')}_{pvm}"
        tulos.append({"id": kid, "toimielin": toimielin, "pvm": pvm, "url": m.group(1)})
    return tulos


def asiakirjat(kokoussivu):
    t, ty = _sivu(kokoussivu)
    if on_pdf(t, ty):  # linkki voi viedä suoraan PDF:ään
        return [("Asiakirja", kokoussivu.strip())]
    t = pura(t, ty)
    return [(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", n))).strip(), u)
            for u, n in re.findall(r'<a[^>]+href="(https://rcipservices[^"]+)"[^>]*>(.*?)</a>', t, re.S)]


def _pdf_teksti(url):
    url = url.split("#")[0].strip()
    if url not in _valimuisti:
        b, ty = hae(url, aikaraja=180)
        _valimuisti[url] = pdf_tekstiksi(b) if b and on_pdf(b, ty) else None
    return _valimuisti[url]


_OTSIKKO = re.compile(r"^\s*(\d{1,3})\s*§\s+(\S.*)$")


def _jaa(teksti):
    """Palauttaa {nro: (otsikko, teksti)}. Sisällysluettelon jälkeen jokainen pykälä alkaa rivillä '<nro> §  OTSIKKO'."""
    rivit = teksti.splitlines()
    alut = [(i, int(m.group(1)), m.group(2).strip()) for i, r in enumerate(rivit) if (m := _OTSIKKO.match(r))]
    if not alut:
        return {}
    # Sisällysluettelo = ensimmäinen nousevien numeroiden jakso. Runko alkaa, kun ensimmäinen numero toistuu.
    eka = alut[0][1]
    toisto = next((k for k, (_, n, _) in enumerate(alut) if k > 0 and n == eka), None)
    sis, runko = (alut[:toisto], alut[toisto:]) if toisto else ([], alut)
    otsikot = {}
    for i, n, o in sis:  # otsikko voi jatkua seuraaville sisennetyille riveille
        osat = [o]
        for r in rivit[i + 1:i + 5]:
            if _OTSIKKO.match(r) or not r.strip() or not r.startswith(" " * 10):
                break
            osat.append(r.strip())
        otsikot[n] = " ".join(osat)
    tulos = {}
    nrot = [n for _, n, _ in sis] or [n for _, n, _ in runko]
    alku_idx = {}
    for i, n, o in runko:
        if n in nrot and n not in alku_idx and (not alku_idx or n > max(alku_idx)):
            alku_idx[n] = i
    jarj = sorted(alku_idx.items(), key=lambda x: x[1])
    for k, (n, i) in enumerate(jarj):
        loppu = jarj[k + 1][1] if k + 1 < len(jarj) else len(rivit)
        osa = "\n".join(rivit[i:loppu]).strip()
        o = otsikot.get(n) or _OTSIKKO.match(rivit[i]).group(2).strip()
        tulos[n] = (o, osa)
    return tulos


def on_poytakirja(nimi, teksti):
    return "pöytäkirja" in (nimi or "").lower() or bool(re.search(r"Pöytäkirja on tarkastettu", teksti or "", re.I))


def pykalat(kokoussivu):
    docs = asiakirjat(kokoussivu)
    if not docs:
        raise RuntimeError(f"Kokoussivulla ei asiakirjoja: {kokoussivu}")
    nimi, url = docs[0]  # pääasiakirja on ensimmäisenä, liitteet sen jälkeen
    t = _pdf_teksti(url)
    if t is None:
        raise RuntimeError(f"PDF:ää ei saatu luettua: {url}")
    osat = _jaa(t)
    return {"tyyppi": "pk" if on_poytakirja(nimi, t) else "epj", "pdf": url, "liitteet": docs[1:],
            "pykalat": [{"nro": str(n), "otsikko": o.capitalize() if o.isupper() else o,
                         "url": f"{url}#pykala-{n}"} for n, (o, _) in sorted(osat.items())]}


def teksti(url):
    m = re.search(r"#pykala-(\d+)$", url)
    t = _pdf_teksti(url)
    if t is None:
        return None
    if not m:
        return t
    osa = _jaa(t).get(int(m.group(1)))
    return osa[1] if osa else None


if __name__ == "__main__":
    k, a = sys.argv[1], sys.argv[2]
    if k == "lista":
        for x in kokoukset(a):
            print(x["pvm"], x["toimielin"], x["id"], x["url"][:90], sep=" | ")
    elif k == "pykalat":
        p = pykalat(a)
        print(p["tyyppi"], p["pdf"][:90])
        for x in p["pykalat"]:
            print(x["nro"], x["otsikko"], sep=" | ")
        for n, u in p["liitteet"]:
            print("LIITE:", n)
    else:
        t = teksti(a)
        if t is None:
            sys.exit("Tekstiä ei saatu")
        print(t)
