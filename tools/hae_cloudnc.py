"""CloudNC-julkaisun haku (Järvenpää). Host = esim. jarvenpaa.cloudnc.fi.

Komennot:
  python3 tools/hae_cloudnc.py toimielimet <host>
  python3 tools/hae_cloudnc.py kokoukset <host> <toimielin-slug>     esim. Kaupunginhallitus
  python3 tools/hae_cloudnc.py pykalat <kokous-url>                  esim. https://<host>/fi-FI/Toimielimet/Kaupunginhallitus/Kokous_14122026
  python3 tools/hae_cloudnc.py vhp <host>                            tuoreimmat viranhaltijapäätökset
  python3 tools/hae_cloudnc.py teksti <pykälä-url>                   pykälän koko teksti ja liitteiden osoitteet

Pykälän verkkosivu: https://<host>/fi-FI/content/<asia-id>/<kokous-id>
PDF ja liitteet:    https://<host>/download/noname/{<guid>}/<nro>  (curl tarvitsee -g)
Kokouksen osoitteessa on vain päivä (Kokous_<p><k><vvvv> ilman etunollia).
"""
import sys, re, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verkko import hae, pura, html_tekstiksi


def _sivu(url):
    t, ty = hae(url)
    return pura(t, ty)


def _siisti(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _abs(host, u):
    u = html.unescape(u)
    return u if u.startswith("http") else f"https://{host}{u}"


def toimielimet(host):
    t = _sivu(f"https://{host}/fi-FI/Toimielimet")
    nahty, tulos = set(), []
    # Toimielinvalikko: <li id="Content_hrNavigation_..._nodeitem"><a href="…/<slug>">Nimi</a>
    for u, n in re.findall(r'_nodeitem"[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', t, re.S):
        slug = u.rstrip("/").rsplit("/", 1)[-1]
        if slug and "Kokous_" not in slug and slug not in nahty:
            nahty.add(slug); tulos.append((slug, _siisti(n)))
    return tulos


def kokoukset(host, toimielin):
    t = _sivu(f"https://{host}/fi-FI/Toimielimet/{toimielin}")
    tulos = []
    for u, n in re.findall(r'href="(/fi-FI/Toimielimet/[^"]+/Kokous_\d+)"[^>]*>(.*?)</a>', t, re.S):
        n = _siisti(n)
        tulos.append({"url": _abs(host, u), "nimi": n,
                      "tyyppi": "pöytäkirja" if "Pöytäkirja" in n else ("esityslista" if "Esityslista" in n else "")})
    return tulos


def pykalat(kokous_url):
    host = re.match(r"https?://([^/]+)", kokous_url).group(1)
    t = _sivu(kokous_url)
    pk = re.search(r'id="Content_Content_hlMeetingAttachment"[^>]*href="([^"]+)"', t) or \
        re.search(r'href="(/download/[^"]+)"[^>]*>\s*Lataa', t)
    tila = re.search(r'class="meetingmemo(?:not)?approved_meeting"[^>]*>(.*?)</div>', t, re.S)
    return {"tila": _siisti(tila.group(1)) if tila else "",
            "pdf": _abs(host, pk.group(1)) if pk else None,
            "pykalat": [{"url": _abs(host, u), "otsikko": _siisti(n)}
                        for u, n in re.findall(r'href="(/fi-FI/content/\d+/\d+)"[^>]*>(.*?)</a>', t, re.S)]}


def viranhaltijapaatokset(host):
    t = _sivu(f"https://{host}/fi-FI/Viranhaltijat")
    return [(_abs(host, u), _siisti(n)) for u, n in re.findall(r'href="(/fi-FI/content/\d+/\d+)"[^>]*>(.*?)</a>', t, re.S)]


def liitteet(pykala_url):
    host = re.match(r"https?://([^/]+)", pykala_url).group(1)
    t = _sivu(pykala_url)
    return [(_siisti(n), _abs(host, u)) for u, n in re.findall(r'href="(/download/[^"]+)"[^>]*>(.*?)</a>', t, re.S)]


def teksti(url):
    t, ty = hae(url)
    if not t:
        return None
    s = pura(t, ty)
    # Varsinainen sisältö (role="main"); sivupalkit ja valikot jätetään pois.
    a = s.find('id="ContentStart"')
    if a < 0:
        return html_tekstiksi(s)
    loput = [i for i in (s.find('<div class="span', a + 20), s.find("<footer", a)) if i > 0]
    return html_tekstiksi(s[s.rfind("<", 0, a):min(loput) if loput else len(s)])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    k = a[0]
    if k == "toimielimet":
        for s, n in toimielimet(a[1]):
            print(f"{s}\t{n}")
    elif k == "kokoukset":
        for r in kokoukset(a[1], a[2]):
            print(f"{r['tyyppi']}\t{r['nimi']}\t{r['url']}")
    elif k == "pykalat":
        p = pykalat(a[1])
        print(f"Tila: {p['tila']}\nPöytäkirja PDF: {p['pdf']}")
        for r in p["pykalat"]:
            print(f"{r['otsikko']}\t{r['url']}")
    elif k == "vhp":
        for u, n in viranhaltijapaatokset(a[1]):
            print(f"{n}\t{u}")
    elif k == "teksti":
        t = teksti(a[1])
        if t is None:
            sys.exit("Ei saatu luettua")
        print(t)
        for n, u in liitteet(a[1]):
            print(f"LIITE: {n}\t{u}")
    else:
        sys.exit(__doc__)
