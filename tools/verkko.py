"""Yhteiset apufunktiot kuntien julkaisujen hakuun (Dynasty, KTweb, CloudNC).

- hae(url, data=None): lataa sivun curlilla. Palauttaa (tavut, content-type).
  -g estää curlia tulkitsemasta CloudNC-osoitteiden {}-sulkeita globeiksi.
- pura(tavut, content_type): tunnistaa merkistön (UTF-16, UTF-8 tai windows-1252/ISO-8859-1).
- html_tekstiksi(html): HTML pelkäksi tekstiksi. Mitään ei katkaista.
"""
import re, html, subprocess, tempfile, os

# Nollalevyiset merkit ja tavutusvihje (CloudNC lisää U+200B:n yhdysmerkkien ja pilkkujen perään).
NAKYMATTOMAT = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff\u00ad"))


def poista_nakymattomat(t):
    return t.translate(NAKYMATTOMAT) if t else t


def hae(url, data=None, aikaraja=60):
    with tempfile.TemporaryDirectory() as d:
        otsakkeet = os.path.join(d, "h")
        runko = os.path.join(d, "b")
        komento = ["curl", "-sS", "-g", "-L", "-A", "Mozilla/5.0", "--max-time", str(aikaraja),
                   "-D", otsakkeet, "-o", runko, "-w", "%{http_code}", url]
        for k, v in (data or {}).items():
            komento += ["--data-urlencode", f"{k}={v}"]
        r = subprocess.run(komento, capture_output=True)
        tyyppi = ""
        if os.path.exists(otsakkeet):
            for rivi in open(otsakkeet, encoding="latin-1"):
                if rivi.lower().startswith("content-type:"):
                    tyyppi = rivi.split(":", 1)[1].strip().lower()  # viimeinen (uudelleenohjausten jälkeen)
        koodi = r.stdout.decode("ascii", "replace").strip()
        # Epäonnistunut haku (curl-virhe, aikakatkaisu, katkennut yhteys tai HTTP-virhe) palauttaa
        # tyhjän, jotta kutsuja ilmoittaa lähteen lukemattomaksi eikä käytä vajaata tai virhesivua.
        if r.returncode != 0 or not koodi.startswith("2") or not os.path.exists(runko):
            return b"", tyyppi
        return open(runko, "rb").read(), tyyppi


def pura(tavut, tyyppi=""):
    m = re.search(r"charset=([\w-]+)", tyyppi or "")
    merkisto = m.group(1) if m else ""
    if not merkisto:  # KTweb kertoo merkistön vain <meta charset>-tagissa
        m = re.search(rb'<meta[^>]+charset=["\']?([\w-]+)', tavut[:3000], re.I)
        merkisto = m.group(1).decode("ascii", "ignore").lower() if m else ""
    if tavut[:2] in (b"\xff\xfe", b"\xfe\xff") or merkisto.startswith("utf-16"):
        return tavut.decode("utf-16", errors="replace")
    if tavut[:200].count(b"\x00") > 20:  # UTF-16 ilman otsaketta
        return tavut.decode("utf-16-le", errors="replace")
    if merkisto == "utf-8":
        return tavut.decode("utf-8", errors="replace")
    if merkisto in ("windows-1252", "iso-8859-1", "latin-1", "latin1"):
        return tavut.decode("cp1252", errors="replace")
    try:
        return tavut.decode("utf-8")
    except UnicodeDecodeError:
        return tavut.decode("cp1252", errors="replace")  # latin-1:n laajennus (– ja €)


def html_tekstiksi(t):
    t = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</div>|</li>|</h\d>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return poista_nakymattomat(t).strip()


def on_pdf(tavut, tyyppi=""):
    return tavut[:5] == b"%PDF-" or "application/pdf" in (tyyppi or "")


def pdf_tekstiksi(tavut):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "l.pdf")
        open(p, "wb").write(tavut)
        r = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True)
        if r.returncode == 0 and r.stdout.strip():
            return poista_nakymattomat(r.stdout.decode("utf-8", errors="replace"))
        try:
            from pypdf import PdfReader
            t = "\n".join(pg.extract_text() or "" for pg in PdfReader(p).pages)
        except Exception:
            return None
        return poista_nakymattomat(t) if t.strip() else None  # skannattu PDF ilman tekstiä = lukematta
