"""Laskee muutoksenhaun (oikaisuvaatimus, valitus) määräajan viimeisen päivän.

Laskun tekijät otetaan aina lähteestä (pöytäkirjan nähtävilläolo ja muutoksenhakuohje):
- alku: päivä, josta alkaen pöytäkirja on nähtävänä yleisessä tietoverkossa (VVVV-KK-PP)
- tiedoksi: montako päivää nähtävilläolon alusta katsotaan, että asukas on saanut päätöksestä tiedon (yleensä 7)
- paivia: määräajan pituus päivinä tiedoksisaannista (oikaisuvaatimus yleensä 14, kunnallisvalitus 30).
  Tiedoksisaantipäivää ei lueta määräaikaan.
- siirto: true, jos lähteessä (muutoksenhakuohjeessa) sanotaan, että jos määräajan viimeinen
  päivä on pyhäpäivä, itsenäisyyspäivä, vapunpäivä, joulu- tai juhannusaatto tai arkilauantai,
  asian saa hoitaa ensimmäisenä arkipäivänä sen jälkeen. Jos lähde ei sitä sano, siirto on false,
  ja jos viimeinen päivä osuu tällaiselle päivälle, skripti varoittaa: silloin juttuun ei kirjoiteta
  päivämäärää vaan pelkkä sääntö.

Käyttö komentoriviltä:  python3 tools/laske_maaraaika.py 2026-12-10 7 14 [--siirto]
Jutun JSON-tiedostossa: "paivamaarat": [{"pvm": "...", "mita": "...", "peruste": "...",
  "laskenta": {"alku": "2026-12-10", "tiedoksi": 7, "paivia": 14, "siirto": true}}]
"""
import sys
from datetime import date, timedelta


def paasiainen(v):
    a = v % 19; b = v // 100; c = v % 100; d = b // 4; e = b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    kk = (h + l - 7 * m + 114) // 31; pv = (h + l - 7 * m + 114) % 31 + 1
    return date(v, kk, pv)


def ensimmainen_viikonpaiva(alku, viikonpaiva):
    """Ensimmäinen annettu viikonpäivä (ma=0) alkaen päivästä alku."""
    return alku + timedelta(days=(viikonpaiva - alku.weekday()) % 7)


def erityispaivat(v):
    """Pyhäpäivät, itsenäisyyspäivä, vapunpäivä sekä joulu- ja juhannusaatto (laki säädettyjen
    määräaikain laskemisesta 5 §; pyhäpäivät kirkkolain mukaan)."""
    p = paasiainen(v)
    juhannuspaiva = ensimmainen_viikonpaiva(date(v, 6, 20), 5)
    return {
        date(v, 1, 1), date(v, 1, 6),
        p - timedelta(days=2), p, p + timedelta(days=1), p + timedelta(days=39), p + timedelta(days=49),
        date(v, 5, 1), juhannuspaiva - timedelta(days=1), juhannuspaiva,
        ensimmainen_viikonpaiva(date(v, 10, 31), 5),
        date(v, 12, 6), date(v, 12, 24), date(v, 12, 25), date(v, 12, 26),
    }


def ei_arkipaiva(d):
    return d.weekday() >= 5 or d in erityispaivat(d.year)


def laske(alku, tiedoksi, paivia, siirto):
    """Palauttaa (viimeinen päivä, varoitus tai None)."""
    a = date.fromisoformat(alku) if isinstance(alku, str) else alku
    viimeinen = a + timedelta(days=tiedoksi) + timedelta(days=paivia)
    if not ei_arkipaiva(viimeinen):
        return viimeinen, None
    if not siirto:
        return viimeinen, (f"{viimeinen.isoformat()} ei ole arkipäivä, eikä lähde kerro siirtosääntöä: "
                           "älä kirjoita päivämäärää, kerro vain sääntö.")
    while ei_arkipaiva(viimeinen):
        viimeinen += timedelta(days=1)
    return viimeinen, None


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    pv, varoitus = laske(args[0], int(args[1]), int(args[2]), "--siirto" in sys.argv)
    print(f"{pv.day}.{pv.month}.{pv.year} ({pv.isoformat()})")
    if varoitus:
        print("VAROITUS:", varoitus)
        sys.exit(1)
