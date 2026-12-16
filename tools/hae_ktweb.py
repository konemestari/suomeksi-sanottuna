"""KTweb-julkaisun haku (Riihimäki, Hyvinkää). Host = kunnat.json-tiedoston lahde-osoitteen palvelin.

Komennot (tulostavat sarkaimilla erotettuja rivejä tai tekstin):
  python3 tools/hae_ktweb.py toimielimet <host>
  python3 tools/hae_ktweb.py kokoukset <host> [kirjaamo] [pp.kk.vvvv pp.kk.vvvv]   pöytäkirjat
  python3 tools/hae_ktweb.py esityslistat <host> [kirjaamo] [pp.kk.vvvv pp.kk.vvvv]
  python3 tools/hae_ktweb.py pykalat <host> <bid> [pk|epj]
  python3 tools/hae_ktweb.py liitteet <host> <asia-id> [vhp]                       asia-id = pykälän docid; vhp = viranhaltijapäätöksen liitteet
  python3 tools/hae_ktweb.py vhp <host> <pp.kk.vvvv> <pp.kk.vvvv>                  viranhaltijapäätökset
  python3 tools/hae_ktweb.py teksti <url>                                          pykälän tai päätöksen koko teksti

Pykälän verkkosivu: https://<host>/ktwebscr/fileshow?doctype=7&docid=<id> (UTF-16-HTML)
Pykälän PDF:      https://<host>/ktwebscr/fileshow?doctype=3&docid=<id>
"""
import sys, re, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verkko import hae, pura, html_tekstiksi

P = "/ktwebscr/"


def _sivu(host, polku, data=None):
    url = f"https://{host}{P}{polku}"
    t, ty = hae(url, data)
    if not t:  # virhe ei saa näyttää siltä, ettei uusia kokouksia ole
        raise RuntimeError(f"Haku epäonnistui: {url}")
    return pura(t, ty)


def _siisti(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _solut(rivi):
    # Solut <td>-tagien kohdalta: Riihimäen päätöslistassa ensimmäinen <td> jää sulkematta.
    return [re.sub(r"(?i)</td>\s*$", "", s.strip()) for s in re.split(r"(?i)<td\b[^>]*>", rivi)[1:]]


def toimielimet(host, tyyppi="pk"):
    t = _sivu(host, f"{tyyppi}_tek_tweb.htm")
    # Sivulla on kaksi valintalistaa: sama toimielin vain kerran.
    return list(dict.fromkeys((v, _siisti(n)) for v, n in re.findall(r'<option[^>]*value="(\d+)"[^>]*>([^<]+)', t)))


def kokoukset(host, kirjaamo="", pvm1="", pvm2="", tyyppi="pk"):
    q = f"{tyyppi}_kokl_tweb.htm?oper=where&kirjaamo={kirjaamo}"
    if pvm1:
        q += f"&pvm1={pvm1}&pvm2={pvm2}"
    t = _sivu(host, q)
    tulos = []
    for rivi in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        m = re.search(r'href="[^"]*_asil2?_tweb\.htm\?bid=(\d+)"[^>]*>([^<]+)', rivi)
        if not m:
            continue
        tds = re.findall(r"(?is)<td[^>]*>(.*?)</td>", rivi)
        tulos.append({"bid": m.group(1), "aika": _siisti(m.group(2)), "kokous": _siisti(tds[0]) if tds else "",
                      "url": f"https://{host}{P}{tyyppi}_asil_tweb.htm?bid={m.group(1)}"})
    return tulos


def pykalat(host, bid, tyyppi="pk"):
    t = _sivu(host, f"{tyyppi}_asil_tweb.htm?bid={bid}")
    otsikko = re.search(r"(?is)<caption[^>]*>(.*?)</caption>", t)
    kooste = re.search(r'Kooste \(PDF\)[^<]*<a href="([^"]+)"', t)
    rivit = []
    for rivi in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        m = re.search(r'href="[^"]*fileshow\?doctype=7&(?:amp;)?docid=(\d+)"[^>]*>([^<]+)', rivi)
        if not m:
            continue
        tds = re.findall(r"(?is)<td[^>]*>(.*?)</td>", rivi)
        liite = re.search(r'_attn_tweb\.htm\?id=(\d+)', rivi)
        rivit.append({"pykala": _siisti(tds[0]) if tds else "", "otsikko": _siisti(m.group(2)),
                      "url": f"https://{host}{P}fileshow?doctype=7&docid={m.group(1)}",
                      "pdf": f"https://{host}{P}fileshow?doctype=3&docid={m.group(1)}",
                      "liitteita": bool(liite), "id": m.group(1)})
    return {"kokous": _siisti(otsikko.group(1)) if otsikko else "",
            "kooste_pdf": f"https://{host}{html.unescape(kooste.group(1))}" if kooste else None,
            "pykalat": rivit}


def liitteet(host, asia_id, sivu="pk_attn_tweb.htm"):
    t = _sivu(host, f"{sivu}?id={asia_id}")
    return [(_siisti(n), f"https://{host}{html.unescape(u)}")
            for u, n in re.findall(r'href="(/ktwebscr/fileshow\?doctype=3[^"]+)"[^>]*>(.*?)</a>', t, re.S)]


def viranhaltijapaatokset(host, alku, loppu, maxrows="500"):
    t = _sivu(host, "vparlist_tweb.htm",
              {"text": "", "spvm1": alku, "spvm2": loppu, "vin": "", "orderby": "4 desc", "maxrows": maxrows})
    tulos = []
    for rivi in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        tds = _solut(rivi)
        m = re.search(r'fileshow\?doctype=7&(?:amp;)?docid=(\d+)"[^>]*>([^<]+)', rivi)
        if len(tds) < 2 or not m:
            continue
        nro_pvm = [s for s in re.split(r"(?i)<br\s*/?>", tds[0])]
        osat = [s for s in re.split(r"(?i)<br\s*/?>", tds[1])]
        tulos.append({"nro": _siisti(nro_pvm[0]), "pvm": _siisti(nro_pvm[-1]), "viranhaltija": _siisti(osat[0]),
                      "otsikko": _siisti(m.group(2)),
                      "url": f"https://{host}{P}fileshow?doctype=7&docid={m.group(1)}",
                      "pdf": f"https://{host}{P}fileshow?doctype=3&docid={m.group(1)}",
                      "liitteet": f"https://{host}{P}vparattn_tweb.htm?id={m.group(1)}" if "vparattn" in rivi and not re.search(r">\s*0 kpl", rivi) else None})
    return tulos


def teksti(url):
    """Pykälän tai päätöksen koko teksti. None, jos sivua ei saatu (myös palvelimen virhesivu).

    KTwebissä tämän toimielimen Päätös on sivun alussa. Kohdan "Päätöshistoria" jälkeen tulevat
    aiempien toimielinten käsittelyt; ne merkitään selvästi, ettei niiden päätöstä lueta tämän kokouksen päätökseksi.
    """
    t, ty = hae(url)
    if not t:
        return None
    s = pura(t, ty)
    if "utf-16" not in ty and t[:200].count(b"\x00") < 20 and "ei ole saatavilla" in s:
        return None  # "ISAPI File Transfer / Tiedosto ei ole saatavilla" (HTTP 200)
    s = re.sub(r"(?i)<h2>\s*Päätöshistoria\s*</h2>",
               "<h2>=== AIEMMAT KÄSITTELYT (Päätöshistoria): alla olevat päätökset EIVÄT ole tämän kokouksen päätöksiä ===</h2>", s)
    teksti = html_tekstiksi(s)
    return teksti if teksti.strip() else None


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    k = a[0]
    if k == "toimielimet":
        for v, n in toimielimet(a[1]):
            print(f"{v}\t{n}")
    elif k in ("kokoukset", "esityslistat"):
        for r in kokoukset(a[1], *(a[2:5]), tyyppi="pk" if k == "kokoukset" else "epj"):
            print(f"{r['bid']}\t{r['aika']}\t{r['kokous']}\t{r['url']}")
    elif k == "pykalat":
        p = pykalat(a[1], a[2], a[3] if len(a) > 3 else "pk")
        print(p["kokous"]); print(f"Kooste PDF: {p['kooste_pdf']}")
        for r in p["pykalat"]:
            print(f"§{r['pykala']}\t{r['otsikko']}\t{r['url']}\tliitteitä={r['liitteita']}")
    elif k == "liitteet":
        for n, u in liitteet(a[1], a[2], "vparattn_tweb.htm" if a[3:4] == ["vhp"] else "pk_attn_tweb.htm"):
            print(f"{n}\t{u}")
    elif k == "vhp":
        for r in viranhaltijapaatokset(a[1], a[2], a[3]):
            print(f"{r['pvm']}\t{r['nro']}\t{r['viranhaltija']}\t{r['otsikko']}\t{r['url']}")
    elif k == "teksti":
        t = teksti(a[1])
        sys.exit("Ei saatu luettua") if t is None else print(t)
    else:
        sys.exit(__doc__)
