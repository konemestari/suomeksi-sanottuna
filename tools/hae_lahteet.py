"""Hakee jutun kaikki lähteet kokonaisina: pykälien verkkosivut ja PDF:t (myös liitteet).
Tuetut järjestelmät: Dynasty (oncloudos.com), KTweb (fileshow) ja CloudNC (cloudnc.fi).

Käyttö: python3 tools/hae_lahteet.py content/<kunta>/<juttu>.json > lahteet.txt
Faktantarkistaja saa tämän tulosteen. Mitään ei katkaista.
"""
import sys, json, os, time
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hae_pykala import hae
import verkko, hae_ktweb, hae_cloudnc

def hae_lahteet(juttu):
    osat = []
    for i, l in enumerate(juttu["lahteet"]):
        if i:
            time.sleep(1)  # ei kuormiteta kuntien palvelimia
        url = l["url"]; u = urlparse(url); q = parse_qs(u.query)
        if "meetingitem" in url and "id" in q:  # Dynasty
            t = hae(u.hostname.split(".")[0], q["id"][0])
        elif "fileshow" in u.path and q.get("doctype") == ["7"]:  # KTweb, pykälä HTML
            t = hae_ktweb.teksti(url)
        elif "/content/" in u.path and u.hostname.endswith("cloudnc.fi"):  # CloudNC, pykälä
            t = hae_cloudnc.teksti(url)
        else:  # PDF: Dynasty .PDF, KTweb doctype=3, CloudNC /download/
            b, ty = verkko.hae(url, aikaraja=180)
            t = verkko.pdf_tekstiksi(b) if verkko.on_pdf(b, ty) else None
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
