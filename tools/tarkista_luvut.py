"""Mekaaninen lukutarkistus ennen faktantarkistusagenttia.

Jokaisen jutun luvun (otsikko, ingressi, merkitys, teksti) pitää löytyä jostain
jutun lähteestä, liitteet mukaan lukien.

- "ok": kaikki luvut löytyivät sellaisenaan.
- "pyöristys": luku on pyöristetty lähteen tarkasta luvusta (561 356,52 -> 561 357,
  10 485 000 -> 10,5 milj., 9 612 tuhatta euroa -> 9,6 milj.). Tarkistaja varmistaa,
  että pyöristetty luku on oikea (oikea sarake, oikea vuosi, oikea asia).
- "EI LÄHTEISSÄ": lukua ei löydy. Tarkistajan on selvitettävä jokainen.
  Kirjoittajan oma laskelma on aina poikkeama.
- "LÄHDE LUKEMATTA": lähdettä ei saatu luettua. Juttua ei julkaista ennen kuin se on luettu.

Käyttö: python3 tools/tarkista_luvut.py content/<kunta>/<juttu>.json [...]
Palauttaa koodin 1, jos jokin luku puuttuu lähteistä tai lähdettä ei saatu luettua.
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hae_lahteet import hae_lahteet
from laske_maaraaika import laske
from datetime import date

VALI = "[   ]"


def normalisoi(s):
    return re.sub(r"[\s  .\u200b\u200c\u200d\ufeff\u00ad]", "", s)


def numeroksi(s):
    return float(re.sub(VALI, "", s).replace(",", "."))


def lahteen_luvut(raaka):
    """Lähteen luvut numeroarvoina (tuhaterottimet välilyönteinä, desimaalipilkku)."""
    arvot = set()
    for m in re.findall(r"\d{1,3}(?:" + VALI + r"\d{3})+(?:,\d+)?|\d+(?:,\d+)?", raaka):
        try:
            arvot.add(numeroksi(m))
        except ValueError:
            pass
    return arvot


def pyoristys_lahteesta(luku, jalkeen, arvot):
    try:
        v = numeroksi(luku)
    except ValueError:
        return None
    des = len(luku.split(",")[1]) if "," in luku else 0
    kertoimet = [1e6, 1e3] if re.match(r"\s*milj", jalkeen) else [1]
    osumat = [(abs(a / k - v), a) for a in arvot if a != v for k in kertoimet
              if abs(round(a / k, des) - v) < 1e-9]
    return min(osumat)[1] if osumat else None  # lähin tarkka luku


def tarkista(polku):
    j = json.load(open(polku))
    pvmt = j.get("paivamaarat", [])
    teksti = " ".join([j["otsikko"], j["ingressi"], j.get("merkitys", "")] + j["teksti"]
                      + [p.get("mita", "") + " " + p.get("peruste", "") for p in pvmt])
    lahteet = hae_lahteet(j)
    lukematta = [n for n, _, t in lahteet if t is None]
    raaka = "\n".join(t for _, _, t in lahteet if t)
    lahde = normalisoi(raaka)
    arvot = lahteen_luvut(raaka)

    luvut = {}
    for m in re.finditer(r"\d[\d   ]*(?:,\d+)?", teksti):
        luvut.setdefault(m.group().strip(), teksti[m.end():m.end() + 8])

    puuttuvat, pyoristykset = [], []
    for l, jalkeen in sorted(luvut.items()):
        n = normalisoi(l)
        if len(re.sub(r"\D", "", n)) < 2:
            continue  # yksinumeroiset luvut ovat liian yleisiä tarkistettaviksi näin
        variantit = {n, n.replace(",", ".")}
        if any(v in lahde for v in variantit):
            continue
        a = pyoristys_lahteesta(l, jalkeen, arvot)
        if a is not None:
            pyoristykset.append((l, a))
        else:
            puuttuvat.append(l)
    # Tärkeät päivämäärät: laskettu päivä tarkistetaan laskemalla, muut lähteestä.
    for p in pvmt:
        d = date.fromisoformat(p["pvm"])
        if p.get("laskenta"):
            l = p["laskenta"]
            oikea, varoitus = laske(l["alku"], l["tiedoksi"], l["paivia"], l.get("siirto", False))
            if varoitus:
                puuttuvat.append(f"päivämäärä {p['pvm']}: {varoitus}")
            elif oikea != d:
                puuttuvat.append(f"päivämäärä {p['pvm']}: LASKU VÄÄRIN, oikea on {oikea.isoformat()}")
            a = date.fromisoformat(l["alku"])
            if not any(normalisoi(f) in lahde for f in (f"{a.day}.{a.month}.{a.year}", f"{a.day:02d}.{a.month:02d}.{a.year}")):
                puuttuvat.append(f"päivämäärä {p['pvm']}: laskennan alkupäivää {l['alku']} ei löydy lähteistä")
        elif not any(normalisoi(f) in lahde for f in (f"{d.day}.{d.month}.{d.year}", f"{d.day:02d}.{d.month:02d}.{d.year}")):
            puuttuvat.append(f"päivämäärä {p['pvm']} ei löydy lähteistä")
    return lukematta, puuttuvat, pyoristykset


if __name__ == "__main__":
    virhe = False
    for p in sys.argv[1:]:
        lukematta, puuttuvat, pyoristykset = tarkista(p)
        print(f"{p}: {'ok' if not (lukematta or puuttuvat) else 'POIKKEAMIA'}")
        for n in lukematta:
            print(f"  LÄHDE LUKEMATTA: {n}")
        for l in puuttuvat:
            print(f"  EI LÄHTEISSÄ: {l}")
        for l, a in pyoristykset:
            tarkka = f"{a:,.2f}".replace(",", " ").replace(".", ",").removesuffix(",00")
            print(f"  pyöristys: {l} <- lähteen luku {tarkka}")
        if lukematta or puuttuvat:
            virhe = True
    sys.exit(1 if virhe else 0)
