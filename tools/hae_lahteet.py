"""Hakee jutun kaikki lähteet kokonaisina: pykälien verkkosivut ja PDF:t (myös liitteet).

Käyttö: python3 tools/hae_lahteet.py content/<kunta>/<juttu>.json > lahteet.txt
Faktantarkistaja saa tämän tulosteen. Mitään ei katkaista.
"""
import sys, json, subprocess, tempfile, os
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hae_pykala import hae

def pdf_teksti(url):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "l.pdf")
        subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", "--max-time", "180", "-o", p, url], check=False)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            return None
        r = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.decode("utf-8", errors="replace")
        try:
            from pypdf import PdfReader
            return "\n".join(pg.extract_text() or "" for pg in PdfReader(p).pages)
        except Exception:
            return None

def hae_lahteet(juttu):
    osat = []
    for l in juttu["lahteet"]:
        url = l["url"]; u = urlparse(url); q = parse_qs(u.query)
        if "meetingitem" in url and "id" in q:
            t = hae(u.hostname.split(".")[0], q["id"][0])
        elif url.upper().endswith(".PDF"):
            t = pdf_teksti(url)
        else:
            t = None
        osat.append((l["nimi"], url, t))
    return osat

if __name__ == "__main__":
    juttu = json.load(open(sys.argv[1]))
    puuttuu = 0
    for nimi, url, t in hae_lahteet(juttu):
        print(f"===== LÄHDE: {nimi}\n===== {url}")
        if t is None:
            puuttuu += 1
            print("!!! LÄHDETTÄ EI SAATU LUETTUA !!!")
        else:
            print(t)
        print()
    if puuttuu:
        sys.exit(f"{puuttuu} lähdettä jäi lukematta")
