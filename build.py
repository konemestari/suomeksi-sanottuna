#!/usr/bin/env python3
"""Rakentaa Suomeksi sanottuna -sivuston.

Lukee kunnat.json-, aiheet.json- ja content/<kunta>/*.json-tiedostot ja
kirjoittaa valmiin staattisen sivuston docs/-kansioon, josta GitHub Pages
julkaisee sen.

Käyttö:  python3 build.py
Ei ulkoisia riippuvuuksia.
"""
from itertools import groupby
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE_NAME = "Suomeksi sanottuna"
TAGLINE = "Kuntasi päätökset selkeästi"
# Julkaisija ja vastaava toimittaja (sananvapauslaki 4 §)
JULKAISIJA = "Olavi Sorvari"
# GoatCounter-kävijälaskurin tunnus (esim. "suomeksisanottuna"). Tyhjä = ei laskuria.
GOATCOUNTER = ""
# Sivuston juuriosoite. Vaihdetaan omaan verkkotunnukseen, kun se on hankittu.
BASE_URL = "https://suomeksisanottuna.fi"

KUUKAUDET = ["tammikuuta", "helmikuuta", "maaliskuuta", "huhtikuuta", "toukokuuta",
             "kesäkuuta", "heinäkuuta", "elokuuta", "syyskuuta", "lokakuuta",
             "marraskuuta", "joulukuuta"]


def esc(s):
    return html.escape(s, quote=True)


def pvm_teksti(iso):
    d = date.fromisoformat(iso)
    return f"{d.day}. {KUUKAUDET[d.month - 1]} {d.year}"


def pvm_lyhyt(iso):
    d = date.fromisoformat(iso)
    return f"{d.day}.{d.month}.{d.year}"


def inline(s):
    s = esc(s)
    # Lukujen välilyönnit sitoviksi, ettei "130 000" katkea riviltä toiselle.
    s = re.sub(r"(?<=\d) (?=\d{3}\b)", " ", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


SANASTO = json.loads((ROOT / "sanasto.json").read_text(encoding="utf-8"))
for _t in SANASTO:
    # Sääntö (TOIMITUS.md): termiä ei julkaista ilman lähdettä.
    if not _t.get("lahteet"):
        raise SystemExit(f"sanasto.json: termillä {_t['slug']} ei ole lähdettä")
    _t["re"] = re.compile(_t["haku"], re.IGNORECASE)


def merkitse_termit(html_teksti, kaytetyt, juuri):
    """Merkitsee sanaston termin ensimmäisen esiintymän jutussa selitettäväksi.
    Käsittelee vain tagien välistä tekstiä, ei tageja eikä linkkien sisältöä."""
    osat = re.split(r"(<[^>]+>)", html_teksti)
    linkissa = False
    for i, osa in enumerate(osat):
        if osa.startswith("<"):
            if re.match(r"<a[\s>]", osa):
                linkissa = True
            elif osa == "</a>":
                linkissa = False
            continue
        if linkissa or not osa:
            continue
        for t in SANASTO:
            if t["slug"] in kaytetyt:
                continue
            m = t["re"].search(osa)
            if not m:
                continue
            kaytetyt.add(t["slug"])
            linkki = (f'<a class="termi" href="{juuri}paatoksenteko.html#sanasto-{t["slug"]}" '
                      f'data-termi="{t["slug"]}" aria-expanded="false">{m.group(0)}</a>')
            # Muut termit haetaan linkin edeltä ja jäljestä, ei linkin sisältä.
            alku = merkitse_termit(osa[:m.start()], kaytetyt, juuri)
            osa = alku + linkki + merkitse_termit(osa[m.end():], kaytetyt, juuri)
            break
        osat[i] = osa
    return "".join(osat)


def sanasto_data(kaytetyt):
    """Jutussa käytettyjen termien selitykset sivu.js:n luettavaksi."""
    if not kaytetyt:
        return ""
    d = {t["slug"]: {"termi": t["termi"], "selitys": t["selitys"], "lahteet": t["lahteet"]}
         for t in SANASTO if t["slug"] in kaytetyt}
    return f'<script type="application/json" id="sanasto">{json.dumps(d, ensure_ascii=False).replace("</", "<\\/")}</script>'


def sanasto_osio():
    def lahteet(t):
        return "".join(f' <span class="lahde">Lähde: <a href="{esc(l["url"])}">{esc(l["nimi"])}</a></span>'
                       for l in t["lahteet"])
    rivit = "".join(f'<dt id="sanasto-{t["slug"]}">{esc(t["termi"])}</dt><dd>{esc(t["selitys"])}{lahteet(t)}</dd>'
                    for t in sorted(SANASTO, key=lambda t: t["termi"]))
    return (f'\n<h2 id="sanasto">Sanasto</h2>\n<p>Juttujen termit selitettyinä. Jutuissa termin voi avata napauttamalla sitä.</p>\n'
            f'<dl class="sanasto">{rivit}</dl>\n')


def paivamaarat_osio(lista):
    """Tärkeät päivämäärät -osio. Näytetään vain, jos jutussa on päivämääriä."""
    if not lista:
        return ""
    rivit = "".join(
        f'<li{" class=\"mennyt\"" if p["pvm"] < date.today().isoformat() else ""}>'
        f'<strong>{pvm_lyhyt(p["pvm"])}{" (mennyt)" if p["pvm"] < date.today().isoformat() else ""}</strong> {inline(p["mita"])}'
        + (f'<span class="peruste">{inline(p["peruste"])}</span>' if p.get("peruste") else "")
        + "</li>"
        for p in sorted(lista, key=lambda p: p["pvm"]))
    return f'<section class="paivamaarat"><h2>Tärkeät päivämäärät</h2><ul>{rivit}</ul></section>'


def kappaleet(lohkot):
    """Muuntaa tekstilohkot HTML:ksi. Peräkkäiset '- '-alkuiset rivit ovat lista, myös johdantorivin perässä."""
    out = []
    for lohko in lohkot:
        for on_lista, ryhma in groupby(lohko.split("\n"), key=lambda r: r.startswith("- ")):
            rivit = list(ryhma)
            if on_lista:
                out.append("<ul>" + "".join(f"<li>{inline(r[2:])}</li>" for r in rivit) + "</ul>")
            elif any(r.strip() for r in rivit):
                out.append(f"<p>{inline(chr(10).join(rivit))}</p>")
    return "\n".join(out)


KUNNAT = []  # täytetään main()-funktiossa


def kuntapalkki(juuri, aktiivinen):
    """Kuntavalinta jokaisen sivun yläreunaan: yksi painike, josta aukeaa kuntalista.
    aktiivinen: kunnan slug, '' = kaikki, None = ei valintaa."""
    valittu = next((k["nimi"] for k in KUNNAT if k["slug"] == aktiivinen), "Kaikki kunnat")
    napit = [f'<a class="kuntanappi kaikki{' valittu' if aktiivinen == '' else ''}" data-kunta="" href="{juuri}index.html?kaikki">Kaikki kunnat</a>']
    for k in sorted(KUNNAT, key=lambda k: k["nimi"]):
        luokka = " valittu" if aktiivinen == k["slug"] else ""
        nyky = ' aria-current="page"' if aktiivinen == k["slug"] else ""
        napit.append(f'<a class="kuntanappi{luokka}" data-kunta="{k["slug"]}" href="{juuri}{k["slug"]}/index.html"{nyky}>{esc(k["nimi"])}</a>')
    return f"""<details class="kuntavalinta">
  <summary><span class="kv-otsake">Kunta:</span> <span class="kv-nimi">{esc(valittu)}</span><span class="kv-nuoli" aria-hidden="true"></span></summary>
  <nav class="kv-paneeli" aria-label="Valitse kunta">{"".join(napit)}</nav>
</details>"""


def palautelomake(url, otsikko="", oletus="virhe"):
    valinta = lambda t: " selected" if t == oletus else ""
    return f"""<details class="palaute"{' open' if oletus == 'muu' else ''}>
  <summary>{'Huomasitko virheen? Kerro meille' if oletus == 'virhe' else 'Lähetä palautetta'}</summary>
  <form class="palautelomake" data-sivu="{esc(url)}" data-otsikko="{esc(otsikko)}">
    <label>Aihe
      <select name="tyyppi"><option value="virhe"{valinta('virhe')}>Virhe jutussa</option><option value="muu"{valinta('muu')}>Muu palaute</option></select>
    </label>
    <label>Viesti
      <textarea name="viesti" rows="4" maxlength="3000" required placeholder="Mikä kohta on väärin, ja mitä alkuperäisessä asiakirjassa lukee?"></textarea>
    </label>
    <label>Yhteystieto (vapaaehtoinen)
      <input name="yhteys" maxlength="200" placeholder="Sähköposti, jos haluat vastauksen">
    </label>
    <input class="piilo" name="kotisivu" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button class="nappi" type="submit">Lähetä</button>
    <p class="palaute-tila" role="status"></p>
    <p class="pieni">Palaute tallennetaan yksityiseen arkistoon ja käytetään vain sivuston korjaamiseen ja kehittämiseen. <a href="{BASE_URL}/tietoa.html#tietosuoja">Tietosuoja</a></p>
  </form>
</details>"""


def laskuri():
    if not GOATCOUNTER:
        return ""
    return (f'\n<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" '
            'async src="//gc.zgo.at/count.js"></script>')


def luettelo(sanat):
    """[a, b, c] -> "a, b ja c"."""
    return sanat[0] if len(sanat) == 1 else ", ".join(sanat[:-1]) + " ja " + sanat[-1]


def lue_tulossa(slug):
    f = ROOT / "content" / slug / "tulossa.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def aineisto_rivi(k):
    """Mihin kunnan jutut perustuvat. Kentta vhp: false = viranhaltijapaatosten luetteloa ei loydy verkosta."""
    if k.get("vhp") is False:
        paikka = "kaupungin" if k.get("muoto") == "kaupunki" else "kunnan"
        return (f"{k['genetiivi']} jutut perustuvat toimielinten pöytäkirjoihin. "
                f"Viranhaltijapäätöksiä emme ole löytäneet {paikka} verkkopalvelusta.")
    return f"{k['genetiivi']} jutut perustuvat toimielinten pöytäkirjoihin ja viranhaltijapäätöksiin."


def tulossa_tyhja(k):
    muoto = "kaupunki" if k.get("muoto") == "kaupunki" else "kunta"
    return f"Uusia asioita ei ole nyt tiedossa. Ne lisätään tänne, kun {muoto} julkaisee seuraavien kokousten esityslistat."


def tulossa_osio(asiat, kunnat, nayta_kunta, tyhja):
    """Asialla on joko "pvm" (kokouspäivä tiedossa) tai "kasitelty" (keskeneräinen, seuraava kokouspäivä ei tiedossa)."""
    if not asiat:
        return ""
    rivit = []
    for t in asiat:
        if bool(t.get("pvm")) == bool(t.get("kasitelty")):
            raise SystemExit(f"Tulossa-asialla pitää olla joko pvm tai kasitelty: {t['kunta']}: {t['otsikko']}")
    # Ensin asiat, joiden kokouspäivä tiedetään, sitten keskeneräiset viimeksi käsitellystä alkaen.
    paivatyt = sorted((t for t in asiat if t.get("pvm")), key=lambda t: t["pvm"])
    kesken = sorted((t for t in asiat if not t.get("pvm")), key=lambda t: t["kasitelty"], reverse=True)
    for t in paivatyt + kesken:
        tila = pvm_lyhyt(t["pvm"]) if t.get("pvm") else "Kokouspäivä ei vielä tiedossa"
        seuraavaksi = "" if t.get("pvm") else "Seuraavaksi: "
        kunta = f'<span class="kunta">{esc(kunnat[t["kunta"]]["nimi"])}</span> · ' if nayta_kunta else ""
        rivit.append(f"""<article class="rivi tulossa-rivi" data-kunta="{t['kunta']}" data-aiheet="{' '.join(t.get('aiheet', []))}" data-pvm="{t.get('pvm', '')}">
  <p class="meta">{kunta}{seuraavaksi}{esc(t['toimielin'])} · <span class="tila">{tila}</span></p>
  <h3><a href="{esc(t['url'])}">{esc(t['otsikko'])}</a></h3>
  <p>{inline(t['kuvaus'])}</p>
</article>""")
    return f"""<p class="huomio">Nämä ovat ehdotuksia kokousten esityslistoilta ja asioita, joiden käsittely on kesken. Lopullista päätöstä ei ole vielä tehty, ja ehdotukset voivat muuttua.</p>
<div class="tulossa-lista">{''.join(rivit)}</div>
<p class="tyhja-tulossa" hidden>{esc(tyhja)}</p>"""


SIVUKARTTA = []  # (url, lastmod)


def sivu(otsikko, sisalto, juuri, kuvaus=TAGLINE, url=BASE_URL + "/", og_tyyppi="website", aktiivinen=None,
         palkki=True, kuva="jako.png", jsonld=None, lastmod=None):
    SIVUKARTTA.append((url, lastmod))
    ld = f'\n<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(otsikko)}</title>
<meta name="description" content="{esc(kuvaus)}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(otsikko)}">
<meta property="og:description" content="{esc(kuvaus)}">
<meta property="og:type" content="{og_tyyppi}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:locale" content="fi_FI">
<meta property="og:image" content="{BASE_URL}/kuvat/{kuva}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{esc(url)}">{ld}
<script>try{{var k=localStorage.getItem("ss-koko");if(k)document.documentElement.dataset.koko=k}}catch(e){{}}</script>
<link rel="stylesheet" href="{juuri}tyyli.css">
</head>
<body>
<header class="ylapalkki">
  <a class="logo" href="{juuri}index.html">Suomeksi <span>sanottuna</span></a>
  <details class="tekstikoko"><summary aria-label="Tekstin koko">Aa</summary>
    <div class="tk-paneeli" role="group" aria-label="Tekstin koko"><button type="button" data-koko="pieni">Pieni</button><button type="button" data-koko="">Normaali</button><button type="button" data-koko="suuri">Suuri</button></div>
  </details>
  <p class="tagline">{TAGLINE}</p>
  {kuntapalkki(juuri, aktiivinen) if palkki else ""}
</header>
<main>
{sisalto}
</main>
<footer>
  <p>Tekstit perustuvat kuntien julkisiin pöytäkirjoihin, ja jokaisessa jutussa on linkki alkuperäiseen asiakirjaan. Sivusto ei ole kuntien virallinen palvelu.</p>
  <p><a href="{juuri}paatoksenteko.html">Miten kunnassa päätetään?</a> · <a href="{juuri}tietoa.html">Tietoa sivustosta</a></p>
</footer>
<script src="{juuri}sivu.js"></script>{laskuri()}
</body>
</html>
"""


def rivi(n, kunnat, aiheet, juuri):
    """Yksi juttu listassa: meta, otsikko ja ingressi."""
    k = kunnat[n["kunta"]]
    href = f"{juuri}{n['kunta']}/{n['id']}.html"
    aihedata = " ".join(n.get("aiheet", []))
    return f"""<article class="rivi" data-kunta="{n['kunta']}" data-aiheet="{aihedata}">
  <p class="meta"><span class="kunta">{esc(k['nimi'])}</span> · {esc(lyhyt_toimielin(n['toimielin']))} · {pvm_lyhyt(n['pvm'])}</p>
  <h2><a href="{href}">{esc(n['otsikko'])}</a></h2>
  <p>{inline(n['ingressi'])}</p>
</article>"""


def lyhyt_toimielin(t):
    return "Viranhaltija" if "viranhaltija" in t.lower() else t


def lisaa_kunnasta(n, omat, k):
    muut = [m for m in omat if m["id"] != n["id"]][:3]
    if not muut:
        return ""
    lista = "".join(f'<li><a href="{m["id"]}.html">{esc(m["otsikko"])}</a> <span>{pvm_lyhyt(m["pvm"])}</span></li>' for m in muut)
    return f'''<section class="lue-lisaa"><h2 class="osio">Lisää päätöksiä: {esc(k["nimi"])}</h2><ul>{lista}</ul>
<p><a href="index.html">Kaikki jutut</a> · <a href="tulossa.html">Tulossa päätettäväksi</a></p></section>'''


def aihenapit(aiheet_lista):
    napit = ['<button class="aihe valittu" data-aihe="">Kaikki</button>']
    napit += [f'<button class="aihe" data-aihe="{a["slug"]}">{esc(a["nimi"])}</button>' for a in aiheet_lista]
    return f'<nav class="aiheet" aria-label="Aiheet">{"".join(napit)}</nav>'


def lue_nostot():
    nostot = []
    for f in sorted((ROOT / "content").glob("*/*.json")):
        if f.name == "tulossa.json":
            continue
        n = json.loads(f.read_text(encoding="utf-8"))
        n["id"] = f.stem
        nostot.append(n)
    nostot.sort(key=lambda n: n["pvm"], reverse=True)
    return nostot


def main():
    kunnat_lista = json.loads((ROOT / "kunnat.json").read_text(encoding="utf-8"))
    kunnat = {k["slug"]: k for k in kunnat_lista}
    KUNNAT[:] = [k for k in kunnat_lista if k["tila"] == "mukana"]
    aiheet_lista = json.loads((ROOT / "aiheet.json").read_text(encoding="utf-8"))
    aiheet = {a["slug"]: a for a in aiheet_lista}
    nostot = lue_nostot()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for f in ("tyyli.css", "sivu.js"):
        shutil.copy(ROOT / f, OUT / f)
    (OUT / ".nojekyll").write_text("")
    shutil.copytree(ROOT / "kuvat", OUT / "kuvat")

    kaikki_tulossa = []
    for k in kunnat_lista:
        for t in lue_tulossa(k["slug"]):
            t["kunta"] = k["slug"]
            kaikki_tulossa.append(t)

    # Etusivu: rajauslause mukana olevista kunnista ja maakunnista (kunnat.json)
    ELATIIVI = {"Uusimaa": "Uudeltamaalta", "Päijät-Häme": "Päijät-Hämeestä", "Kanta-Häme": "Kanta-Hämeestä",
                "Kymenlaakso": "Kymenlaaksosta", "Pirkanmaa": "Pirkanmaalta"}
    maakunnat = list(dict.fromkeys(k.get("maakunta", "") for k in KUNNAT if k.get("maakunta")))
    mk = [ELATIIVI.get(m, m) for m in maakunnat]
    mk_teksti = (", ".join(mk[:-1]) + " ja " + mk[-1]) if len(mk) > 1 else (mk[0] if mk else "")
    rajaus = f"Mukana on {len(KUNNAT)} kuntaa" + (f" {mk_teksti}" if mk_teksti else "") + ". Uusia kuntia lisätään."
    etusivu = f"""<section class="alku">
  <h1>Mitä kunnassasi päätettiin?</h1>
  <div class="esittely"><p>Kuntien päätökset ovat julkisia, mutta pöytäkirjoja on vaikea lukea. Täällä kerrotaan selkeästi, mitä päätettiin ja mitä se tarkoittaa sinulle.</p></div>
  {kuntapalkki("", "")}
  <p class="rajaus">{rajaus}</p>
  <a class="tulossa-laatikko oma-kunta" hidden href="#"><strong>Tulossa päätettäväksi</strong><span>Mistä <b></b> päättää seuraavaksi →</span></a>
</section>
<section>
  <h2 class="osio">Uusimmat</h2>
  {aihenapit(aiheet_lista)}
  <div class="lista">{''.join(rivi(n, kunnat, aiheet, '') for n in nostot)}</div>
  <button class="nappi lisaa" hidden>Näytä lisää</button>
  <p class="tyhja" hidden>Tästä aiheesta ei ole vielä juttuja.</p>
</section>
<section class="tulossa-linkit">
  <h2 class="osio">Tulossa päätettäväksi</h2>
  <p>Mistä kunnassasi päätetään seuraavaksi? Tulevat asiat on koottu kunnittain.</p>
  <nav class="kuntalista">{''.join(f'<a class="kuntanappi" href="{k["slug"]}/tulossa.html">{esc(k["nimi"])}</a>' for k in KUNNAT)}</nav>
</section>"""
    (OUT / "index.html").write_text(sivu(f"{SITE_NAME} – {TAGLINE}", etusivu, "", aktiivinen="", palkki=False,
         kuvaus=f"{luettelo([k['genetiivi'] for k in KUNNAT])} kuntien päätökset selkeästi: mitä päätettiin ja mitä se tarkoittaa asukkaalle.",
         jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
                 "url": BASE_URL + "/", "inLanguage": "fi", "description": TAGLINE}), encoding="utf-8")

    # Kuntasivut ja juttusivut
    for k in kunnat_lista:
        if k["tila"] != "mukana":
            continue
        kansio = OUT / k["slug"]
        kansio.mkdir()
        omat = [n for n in nostot if n["kunta"] == k["slug"]]
        otsikko = f"{k['nimi']} suomeksi sanottuna"
        kuntasivu = f"""<div data-tallenna-kunta="{k['slug']}" data-kunta-nimi="{esc(k['nimi'])}"></div>
<h1>{esc(otsikko)}</h1>
<p class="ingressi">{esc(k['genetiivi'])} päätökset selkeästi. Alkuperäiset asiakirjat löytyvät {esc(k['genetiivi'])} <a href="{esc(k['lahde'])}">päätösjulkaisusta</a>.</p>
<a class="tulossa-laatikko" href="tulossa.html"><strong>Tulossa päätettäväksi</strong><span>Mistä {esc(k['nimi'])} päättää seuraavaksi →</span></a>
<h2 class="osio">Päätetyt</h2>
{aihenapit(aiheet_lista)}
<div class="lista">{''.join(rivi(n, kunnat, aiheet, '../') for n in omat)}</div>
<p class="tyhja" hidden>Tästä aiheesta ei ole vielä juttuja.</p>
<p class="pieni">{esc(aineisto_rivi(k))}</p>"""
        (kansio / "index.html").write_text(
            sivu(f"{k['genetiivi']} {'kaupungin' if k.get('muoto') == 'kaupunki' else 'kunnan'} päätökset selkeästi – {SITE_NAME}", kuntasivu, "../",
                 f"Mitä {k['genetiivi']} kunnassa päätettiin? {k['genetiivi']} valtuuston, hallituksen ja lautakuntien päätökset selkeästi.",
                 f"{BASE_URL}/{k['slug']}/", aktiivinen=k["slug"], kuva=f"jako-{k['slug']}.png",
                 lastmod=omat[0]["pvm"] if omat else None), encoding="utf-8")

        tsivu = f"""<div data-tallenna-kunta="{k['slug']}" data-kunta-nimi="{esc(k['nimi'])}"></div>
<p class="meta"><a class="kunta" href="index.html">{esc(otsikko)}</a></p>
<h1>Tulossa päätettäväksi: {esc(k['nimi'])}</h1>
{tulossa_osio([t for t in kaikki_tulossa if t["kunta"] == k["slug"]], kunnat, False, tulossa_tyhja(k)) or f"<p>{esc(tulossa_tyhja(k))}</p>"}"""
        (kansio / "tulossa.html").write_text(
            sivu(f"Tulossa päätettäväksi: {k['nimi']} – {SITE_NAME}", tsivu, "../",
                 f"Mistä {k['nimi']} päättää seuraavaksi", f"{BASE_URL}/{k['slug']}/tulossa.html",
                 aktiivinen=k["slug"], kuva=f"jako-{k['slug']}.png"), encoding="utf-8")

        for n in omat:
            lahteet = "".join(f'<li><a href="{esc(l["url"])}">{esc(l["nimi"])}</a></li>' for l in n["lahteet"])
            aihelinkit = " ".join(f'<span class="aihemerkki">{esc(aiheet[a]["nimi"])}</span>'
                                  for a in n.get("aiheet", []) if a in aiheet)
            url = f"{BASE_URL}/{k['slug']}/{n['id']}.html"
            kaytetyt = set()
            t_ingressi = merkitse_termit(inline(n['ingressi']), kaytetyt, "../")
            t_merkitys = merkitse_termit(inline(n['merkitys']), kaytetyt, "../")
            t_teksti = merkitse_termit(kappaleet(n['teksti']), kaytetyt, "../")
            juttu = f"""<div data-tallenna-kunta="{k['slug']}" data-kunta-nimi="{esc(k['nimi'])}"></div>
<article class="juttu">
  <p class="meta"><a class="kunta" href="index.html">{esc(k['nimi'])}</a> · {esc(n['toimielin'])} {esc(n['pykala'])} · {pvm_teksti(n['pvm'])}</p>
  <h1>{esc(n['otsikko'])}</h1>
  <p class="ingressi">{t_ingressi}</p>
  <aside class="merkitys"><h2>Mitä tämä tarkoittaa sinulle?</h2><p>{t_merkitys}</p></aside>
  {paivamaarat_osio(n.get('paivamaarat'))}
  {t_teksti}
  {f'<p class="korjaus"><strong>Korjaus:</strong> {inline(n["korjaus"])}</p>' if n.get("korjaus") else ""}
  <p class="aihemerkit">{aihelinkit}</p>
  <div class="toiminnot">
    <a class="nappi" href="{esc(n['lahteet'][0]['url'])}">Alkuperäinen pöytäkirja</a>
    <button class="nappi" data-jaa data-url="{esc(url)}" data-otsikko="{esc(n['otsikko'])}">Jaa</button>
  </div>
  <section class="lahteet"><h2>Lähteet</h2><ul>{lahteet}</ul></section>
  {palautelomake(url, n['otsikko'])}
</article>
{lisaa_kunnasta(n, omat, k)}
{sanasto_data(kaytetyt)}"""
            (kansio / f"{n['id']}.html").write_text(
                sivu(f"{k['nimi']}: {n['otsikko']}", juttu, "../", n["ingressi"], url, "article", aktiivinen=k["slug"],
                     kuva=f"jako-{k['slug']}.png", lastmod=n.get("muokattu", n["pvm"]),
                     jsonld={"@context": "https://schema.org", "@type": "NewsArticle",
                             "headline": n["otsikko"][:110], "description": n["ingressi"],
                             "datePublished": n.get("julkaistu", n["pvm"]),
                             "dateModified": n.get("muokattu", n.get("julkaistu", n["pvm"])),
                             "inLanguage": "fi", "mainEntityOfPage": url,
                             "image": [f"{BASE_URL}/kuvat/jako-{k['slug']}.png"],
                             "contentLocation": {"@type": "Place", "name": f"{k['nimi']}, Suomi"},
                             "author": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL + "/"},
                             "publisher": {"@type": "Organization", "name": SITE_NAME, "url": BASE_URL + "/"}}),
                encoding="utf-8")

    # Tietoa-sivu
    tietoa = """<h1>Tietoa sivustosta</h1>
<p>Suomeksi sanottuna kertoo kuntien päätöksistä tavallisella kielellä. Sivu on tehty asukkaalle: jutuiksi valitaan päätökset, jotka vaikuttavat asukkaiden arkeen, ja jokainen juttu kertoo ensin, mitä päätös tarkoittaa sinulle.</p>
<h2>Mistä tieto tulee?</h2>
<p>Kaikki perustuu kuntien omiin, julkisiin päätösasiakirjoihin. Jokaisessa jutussa on linkki alkuperäiseen asiakirjaan.</p>
<p>Aineisto vaihtelee kunnittain. Kaikista kunnista käytämme toimielinten pöytäkirjoja. Viranhaltijapäätöksiä käytämme niistä kunnista, jotka julkaisevat niistä luettelon verkossa. Kunnan sivun alareunassa kerrotaan, mihin sen jutut perustuvat.</p>
<h2>Miten tekstit tehdään?</h2>
<p>Tekoäly kirjoittaa tekstit, ja erillinen tekoälytarkistaja vertaa jokaisen luvun, päivämäärän, nimen ja väitteen alkuperäiseen asiakirjaan ennen julkaisua. Juttua ei julkaista, jos tarkistuksessa jää epäselvyyksiä. Jos kunnan asiakirjat ovat keskenään ristiriidassa, kerromme sen jutussa. Tekoäly voi silti erehtyä, ja myös pöytäkirjoissa on joskus virheitä. Virallinen tieto on aina alkuperäisessä asiakirjassa.</p>
<h2>Korjaukset ja oikaisut</h2>
<p>Virheet korjataan heti, kun ne huomataan, ja korjaus merkitään näkyvästi juttuun. Jos huomaat virheen, käytä jutun alla olevaa lomaketta tai alla olevaa palautelomaketta. Kerro, mikä kohta on väärin. Oikaisupyynnöt käsitellään sananvapauslain mukaisesti.</p>
<h2>Puolueettomuus</h2>
<p>Sivusto ei ota kantaa päätöksiin eikä suosi ketään. Valtuustoaloitteiden yhteydessä kerrotaan aloitteen tehneet puolueet, koska se on julkista tietoa ja auttaa ymmärtämään, kuka asiaa on vienyt eteenpäin. Yksityishenkilöiden nimiä ei nosteta otsikoihin.</p>
<h2>Mitä sivulla ei ole?</h2>
<p>Toistaiseksi mukana ovat vain kuntien omat päätökset. Hyvinvointialueen, kuntayhtymien ja kunnan yhtiöiden päätöksiä ei vielä käsitellä.</p>
<h2 id="tietosuoja">Tietosuoja</h2>
<p>Kun lähetät palautetta, viesti, valitsemasi aihe, sivu, jolta lähetit sen, ja antamasi yhteystieto tallennetaan yksityiseen arkistoon. Tietoja käytetään vain palautteen käsittelyyn, virheiden korjaamiseen ja tarvittaessa sinulle vastaamiseen. Yhteystieto on vapaaehtoinen. Tietoja ei luovuteta eteenpäin. Palaute käsitellään osin tekoälyn avulla. Rekisterinpitäjä on sivuston julkaisija (ks. Ylläpito). Voit pyytää omien tietojesi poistamista palautelomakkeella.</p>
<h2>Muistaako sivu minut?</h2>
<p>Sivu muistaa vain viimeksi katsomasi kunnan, jotta näet sen uutiset ensin. Tieto on tallessa vain omassa selaimessasi, eikä sitä lähetetä minnekään. Sivulla ei ole mainoksia.</p>
<h2>Kävijämäärät</h2>
<p>Sivusto laskee kävijämääriä Cloudflare Web Analytics -palvelulla. Se ei käytä evästeitä eikä tunnista yksittäisiä kävijöitä. Tilastoista näkyy vain, montako kertaa sivuja on avattu ja mistä kävijät ovat tulleet.</p>
""" + f"""<h2>Ylläpito</h2>
<p>Suomeksi sanottuna on yksityishenkilön ylläpitämä palvelu. Se ei ole minkään kunnan virallinen palvelu. Julkaisija ja vastaava toimittaja: {JULKAISIJA}.</p>"""
    paatos = (ROOT / "sivut" / "paatoksenteko.html").read_text(encoding="utf-8") + sanasto_osio()
    (OUT / "paatoksenteko.html").write_text(
        sivu(f"Miten kunnassa päätetään? – {SITE_NAME}", paatos, "",
             "Kuka kunnassa päättää mistäkin, ja miten asukas voi vaikuttaa.",
             f"{BASE_URL}/paatoksenteko.html"), encoding="utf-8")
    (OUT / "404.html").write_text(
        sivu(f"Sivua ei löytynyt – {SITE_NAME}", (ROOT / "sivut" / "404.html").read_text(encoding="utf-8"),
             BASE_URL + "/", url=f"{BASE_URL}/404.html"), encoding="utf-8")
    SIVUKARTTA.pop()
    tietoa += "<h2>Palaute</h2>" + palautelomake(f"{BASE_URL}/tietoa.html", "Tietoa-sivu", "muu")
    (OUT / "tietoa.html").write_text(sivu(f"Tietoa – {SITE_NAME}", tietoa, "", "Kuka sivua tekee, miten tekstit laaditaan ja tarkistetaan.", f"{BASE_URL}/tietoa.html"), encoding="utf-8")

    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in SIVUKARTTA:
        xml.append(f"  <url><loc>{esc(u)}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    xml.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")

    print(f"Valmis: {len(nostot)} juttua, {sum(1 for k in kunnat_lista if k['tila'] == 'mukana')} kuntaa -> {OUT}")


if __name__ == "__main__":
    main()
