"""Vahti: kerää kaikkien mukana olevien kuntien uudet pöytäkirjat, esityslistat ja
viranhaltijapäätökset jonoon. Ei tekoälyä, ei kirjoita juttuja eikä muuta sivustoa.

  python3 tools/vahti.py            pöytäkirjat ja esityslistat
  python3 tools/vahti.py --vhp      lisäksi viranhaltijapäätökset (perjantain viikkoajo)
  python3 tools/vahti.py --kunta mantsala   vain yksi kunta (testaus)

Tulos: tila/jono.json (paikallinen työtiedosto, ei commitoida, koska otsikoissa voi olla
yksityishenkilöiden nimiä) ja lyhyt yhteenveto tulosteeseen.

"Uusi" tarkoittaa:
- pöytäkirja, jonka kokous ei ole tila/kasitellyt.json-tiedostossa
- esityslista, jonka kokous ei ole kasitellyt.json:n listassa "esityslistat"
- viranhaltijapäätös, jota ei ole kasitellyt.json:n listassa "vhp" (vain 21 viime päivää)

Jokaiselle pöytäkirjan pykälälle vahti merkitsee:
- rutiini: otsikko on rutiinilistalla (TYYLIOPAS kohta 2) -> ohitetaan, kirjataan silti
- liput: päätösosassa "äänest", "palautet", "pöydälle" tai "eriävä" (merkki erimielisyydestä)
- seurattu: asia on kunnan Tulossa päätettäväksi -listalla (seuranta, TOIMITUS.md)
Jos kunnan haku epäonnistuu tai sen kokouslista on kokonaan tyhjä, se kerrotaan virheenä. Tyhjää tulosta ei tulkita "ei uusia".
EI SAATAVILLA: kunta ei julkaise viranhaltijapäätösten luetteloa (ei hakuvirhe, mutta ei myöskään "ei uusia").
KIRJAAMATTA: käsitellyksi merkityssä kokouksessa on pykäliä, joita ei ole tila/valinnat.json-tiedostossa.
Päivittäin tarkistetaan 3 viime päivän aikana käsitellyt kokoukset, --vhp-ajossa 8 viime päivän aikana käsitellyt.
"""
import sys, os, re, json, html, datetime, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verkko import hae, pura, html_tekstiksi
import hae_ktweb, hae_cloudnc, hae_docuware

JUURI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TANAAN = datetime.date.today()
KIRJAUS_ALKAA = "2026-11-20"  # tätä vanhemmista kokouksista on kirjattu vain tärkeät asiat

RUTIINI = re.compile(
    r"laillisuu|päätösvaltaisuu|pöytäkirjan tarkast|tarkastajien valinta|pöytäkirjantarkast|"
    r"työjärjestys|työjärjestyksen|esityslistan hyväksy|kokouksen avaus|kokouksen avaaminen|kokouksen järjestäytyminen|"
    r"ilmoitusasiat|ilmoitettavat asiat|tiedoksi merkittävät|tiedoksiannot|tiedoksi saatetut|tiedonannot|"
    r"viranhaltijapäätökset|viranhaltijoiden päätökset|otto-oikeu|ottomenettely|kuntalain 92|päätösten seuraaminen|"
    r"päätösten täytäntöönpano|kokouksen päättäminen|valitusosoitus|muutoksenhakuohjaus|^läsnäolijat$|"
    r"esittely- ja keskusteluasiat|kehitys- ja keskusteluasiat|sidonnaisuu|kyselytunti|^uudet valtuustoaloitteet$|"
    r"kokoukset (ja pöytäkirjojen nähtävänä pito )?(vuodelle |keväällä |syksyllä )?\d{4}|kokousajat|"
    r"pöytäkirjojen nähtävänä pito|muutoksenhakukielto|oikaisuvaatimusohje|^kunnallisvalitus(ohje)?$|"
    r"käsiteltävät asiat ja käsittelyjärjestys|saapuneet kirjelmät|saapuneista|toimielinten pöytäkirjat|"
    r"pöytäkirjojen valvonta|päätösten valvonta|^lautakuntien pöytäkirjat$|ajankohtais|kokousaikataulu|"
    r"laskujen hyväksyjät|ilmoitusasio|^tiedoksi$|esteellisyy|sihteerin valinta|julkipano|kokouspäiv|lautakuntien ja jaostojen päätökset|kuukausiraportti|talousseuranta|talouden seuranta|talouden raportointi", re.I)
LIPUT = {"äänestys": r"äänest", "palautus": r"palautet|palautti", "pöydälle": r"pöydälle",
         "eriävä": r"eriävä"}


def lue(polku, oletus):
    p = os.path.join(JUURI, polku)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else oletus


def on_rutiini(otsikko):
    o = re.sub(r"^§\s*\d+\s*", "", (otsikko or "").strip())
    return bool(RUTIINI.search(o.split(" ⁄ ")[0].strip()))


def norm(s):
    s = unicodedata.normalize("NFC", s or "").lower()
    return re.sub(r"[^a-zåäö0-9]+", " ", s).strip()


def pvm_iso(s):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else ""


def paatososa(teksti, jarjestelma):
    if jarjestelma == "docuware":  # Pukkila: "PÄÄTÖS:" isoin kirjaimin
        i = teksti.rfind("PÄÄTÖS")
        return teksti[i:] if i >= 0 else teksti[-3000:]
    """Karkea päätösosa lippuja varten. KTweb: alku ennen aiempia käsittelyjä. Muut: viimeisestä Päätös-sanasta loppuun."""
    if not teksti:
        return ""
    if jarjestelma == "ktweb":
        return teksti.split("=== AIEMMAT")[0][:4000]
    i = max(teksti.rfind("\nPäätös"), teksti.rfind("Päätös\n"), teksti.rfind("Päätös:"))
    return teksti[i:] if i >= 0 else teksti[-3000:]


def liput(teksti):
    t = teksti.lower()
    return [k for k, r in LIPUT.items() if re.search(r, t)]


# Porvoo julkaisee useimmat kokoukset myös ruotsiksi omina asiakirjoinaan. Ruotsinkielinen versio ohitetaan
# vain, kun saman päivän suomenkielinen kokous löytyy. Svenskspråkiga utbildningssektionen ei ole listalla,
# koska sen pöytäkirjoja ei julkaista suomeksi. Tuntematon toimielin tulee aina jonoon.
RINNAKKAISET = {"porvoo": {
    "Stadsfullmäktige": "Kaupunginvaltuusto",
    "Stadsstyrelsen": "Kaupunginhallitus",
    "Stadsstyrelsens koncernsektion": "Kaupunginhallituksen konsernijaosto",
    "Stadsutvecklingsnämnden": "Kaupunkikehityslautakunta",
    "Livskraftsnämnden": "Elinvoimalautakunta",
    "Nämnden för växande och lärande": "Kasvun ja oppimisen lautakunta",
    "Nämnden för sysselsättningsområdet": "Työllisyysalueen lautakunta",
    "Tillstånds- och tillsynsnämnden": "Lupa- ja valvontalautakunta",
    "Miljöhälsosektionen": "Ympäristöterveysjaosto",
    "Revisionsnämnden": "Tarkastuslautakunta",
    "Affärsverket Borgå vattens direktion": "Liikelaitos Porvoon veden johtokunta",
    "Affärsverket Borgå kost- och städtjänsters direktion": "Liikelaitos Porvoon ateria- ja puhtauspalveluiden johtokunta",
}}


def ilman_rinnakkaisia(slug, lista, kasitellyt):
    """Poistaa ruotsinkieliset versiot kokouksista, joiden suomenkielinen versio on listalla tai jo käsitelty."""
    parit = RINNAKKAISET.get(slug, {})
    suomeksi = {(k["pvm"], k["toimielin"]) for k in lista}
    suomeksi |= {(k["pvm"], k["toimielin"]) for osa in ("kokoukset", "esityslistat")
                 for k in kasitellyt.get(osa, []) if k["kunta"] == slug}
    return [k for k in lista if not (k["pvm"] and (k["pvm"], parit.get(k["toimielin"])) in suomeksi)]


# ---------- Dynasty ----------
def _dyn(host, polku):
    t, ty = hae(f"https://{host}/cgi/DREQUEST.PHP?{polku}")
    if not t:
        raise RuntimeError(f"Haku epäonnistui: {host} {polku}")
    return pura(t, ty)


def dynasty_kokoukset(host):
    # Osassa kunnista linkin tekstin edessä on kuvake (<img>), joka estäisi linkin tunnistamisen.
    t = re.sub(r"(?is)<img\b[^>]*>", "", _dyn(host, "page=meeting_frames"))
    tulos, toimielin = [], ""
    for rivi in re.split(r"(?i)<tr\b", t):
        m = re.search(r"page=meetings&id=\d+'>([^<]+)</a>", rivi)
        if m:
            toimielin = html.unescape(m.group(1)).strip()
        k = re.search(r"page=meeting&id=(\w+)'>([^<]+)</a>", rivi)
        p = re.search(r">(\d{2}\.\d{2}\.\d{4})<", rivi)
        if k and toimielin:
            laji = html.unescape(k.group(2))
            tulos.append({"id": k.group(1), "toimielin": toimielin, "pvm": pvm_iso(p.group(1) if p else ""),
                          "tyyppi": "pk" if "Pöytäkirja" in laji else "epj"})
    return tulos


def dynasty_pykalat(host, kokous_id):
    t = _dyn(host, f"page=meeting&id={kokous_id}")
    tulos = []
    for rivi in re.split(r"(?i)<tr\b", t):
        m = re.search(r"href='[^']*page=meetingitem&id=([\w-]+)'>([^<]+)</a>", rivi)
        if not m:
            continue
        nro = re.search(r">\s*(\d+)\s*</td>", rivi)
        tulos.append({"nro": nro.group(1) if nro else "", "otsikko": html.unescape(m.group(2)).strip(),
                      "url": f"https://{host}/cgi/DREQUEST.PHP?page=meetingitem&id={m.group(1)}"})
    return tulos


def dynasty_teksti(url):
    t, ty = hae(url)
    return html_tekstiksi(pura(t, ty)) if t else None


class EiSaatavilla(Exception):
    """Kunta ei julkaise tietoa järjestelmässään."""


def dynasty_vhp(host):
    t = _dyn(host, "page=official_frames")
    if re.match(r"\s*\d{3} /var/www/", t):  # palvelimen virheteksti: luettelotiedostoa ei ole
        raise EiSaatavilla("viranhaltijapäätösten luetteloa ei ole julkaistu")
    tulos = []
    for vh in dict.fromkeys(re.findall(r"page=official_decisions&id=(\w+)", t)):
        s = _dyn(host, f"page=official_decisions&id={vh}")
        nimi = re.search(rf"page=official_decisions&id={vh}'>([^<]+)<", t)
        for blk in re.split(r"<!--TIETUE:", s)[1:]:
            m = re.match(r"(\w+)-->\s*<!--(\d{4}-\d{2}-\d{2})-->\s*<!--[^>]*-->\s*<!--([^>]*)-->", blk)
            if m:
                tulos.append({"id": m.group(1), "pvm": m.group(2), "otsikko": html.unescape(m.group(3)).strip(),
                              "viranhaltija": html.unescape(nimi.group(1)).strip() if nimi else vh,
                              "url": f"https://{host}/vhp/{m.group(1)}.PDF"})
        # Uusin päätös on taulukon ensimmäisellä rivillä ilman TIETUE-kommenttia.
        for pdf, label in re.findall(r"href='\.\./vhp/(\w+)\.PDF' aria-label='([^']*)'", s):
            if not any(x["id"] == pdf for x in tulos):
                rivi = s[s.find(f"vhp/{pdf}.PDF") - 400:s.find(f"vhp/{pdf}.PDF")]
                p = re.findall(r">(\d{2}\.\d{2}\.\d{4})<", rivi)
                otsikko = re.sub(r"^Viranhaltijapäätös \S+\s*|\s*pdf [\d.]+ kb.*$", "", html.unescape(label))
                tulos.append({"id": pdf, "pvm": pvm_iso(p[-1]) if p else "", "otsikko": otsikko.strip(),
                              "viranhaltija": html.unescape(nimi.group(1)).strip() if nimi else vh,
                              "url": f"https://{host}/vhp/{pdf}.PDF"})
    return tulos


# ---------- kuntakohtainen haku ----------
def host_of(url):
    return re.match(r"https?://([^/]+)", url).group(1)


def hae_kunta(kunta, kasitellyt, vhp_mukaan):
    jar, host = kunta["jarjestelma"], host_of(kunta["lahde"])
    if jar == "dynasty":  # mukana mahdollinen polku, esim. loviisa.oncloudos.com/fi
        host = re.sub(r"^https?://", "", kunta["lahde"]).rstrip("/")
    slug = kunta["slug"]
    pk_tehty = {k["id"] for k in kasitellyt.get("kokoukset", []) if k["kunta"] == slug}
    epj_tehty = {k["id"] for k in kasitellyt.get("esityslistat", []) if k["kunta"] == slug}
    kokoukset = []  # {"id","toimielin","pvm","tyyppi","pykalat":[...]}
    alku = TANAAN - datetime.timedelta(days=30)
    listalla = 0  # kunnan kokouslistan koko ennen käsiteltyjen karsimista

    if jar == "dynasty":
        lista = dynasty_kokoukset(host)
        listalla = len(lista)
        for k in ilman_rinnakkaisia(slug, lista, kasitellyt):
            if (k["tyyppi"] == "pk" and k["id"] in pk_tehty) or (k["tyyppi"] == "epj" and k["id"] in epj_tehty):
                continue
            if k["pvm"] and k["pvm"] < alku.isoformat():
                continue  # etusivulla voi näkyä harvoin kokoontuvan toimielimen vanha kokous
            k["pykalat"] = dynasty_pykalat(host, k["id"])
            kokoukset.append(k)
    elif jar == "ktweb":
        a, b = alku.strftime("%d.%m.%Y"), TANAAN.strftime("%d.%m.%Y")
        for tyyppi in ("pk", "epj"):
            tehty = pk_tehty if tyyppi == "pk" else epj_tehty
            lista = hae_ktweb.kokoukset(host, "", a, b, tyyppi=tyyppi)
            listalla += len(lista)
            for k in lista:
                if k["bid"] in tehty:
                    continue
                p = hae_ktweb.pykalat(host, k["bid"], tyyppi)
                kokoukset.append({"id": k["bid"], "toimielin": re.sub(r"\s*\d{1,2}\.\d{1,2}\.\d{4}.*$", "", k["kokous"]).strip() or k["kokous"],
                                  "pvm": pvm_iso(k["aika"]) or pvm_iso(k["kokous"]), "tyyppi": tyyppi,
                                  "pykalat": [{"nro": r["pykala"], "otsikko": r["otsikko"], "url": r["url"]} for r in p["pykalat"]]})
    elif jar == "cloudnc":
        lista = hae_cloudnc.uudet(host)
        listalla = len(lista)
        for k in lista:
            kid = k["url"].split("/fi-FI/Toimielimet/", 1)[1]
            tyyppi = "pk" if k["tyyppi"] == "pöytäkirja" else "epj"
            if (tyyppi == "pk" and kid in pk_tehty) or (tyyppi == "epj" and kid in epj_tehty):
                continue
            m = re.search(r"Kokous_(\d+)$", kid)
            p = hae_cloudnc.pykalat(k["url"])
            kokoukset.append({"id": kid, "toimielin": kid.split("/")[0].replace("_", " "),
                              "pvm": pvm_iso(k["nimi"]), "tyyppi": tyyppi,
                              "pykalat": [{"nro": "", "otsikko": r["otsikko"], "url": r["url"]} for r in p["pykalat"]]})
    elif jar == "docuware":
        lista = hae_docuware.kokoukset(kunta["lahde"])
        listalla = len(lista)
        for k in lista:
            if k["pvm"] and k["pvm"] < alku.isoformat():
                continue
            if k["id"] in pk_tehty:
                continue
            p = hae_docuware.pykalat(k["url"])
            tyyppi = p["tyyppi"]
            if tyyppi == "epj" and k["id"] in epj_tehty:
                continue
            kokoukset.append({"id": k["id"], "toimielin": k["toimielin"], "pvm": k["pvm"], "tyyppi": tyyppi,
                              "pykalat": [{"nro": r["nro"], "otsikko": r["otsikko"], "url": r["url"]} for r in p["pykalat"]]})
    else:
        raise RuntimeError(f"Tuntematon järjestelmä {jar}")

    # Pöytäkirjojen pykälille rutiini- ja lippumerkinnät
    for k in kokoukset:
        for p in k["pykalat"]:
            p["rutiini"] = on_rutiini(p["otsikko"])
            if k["tyyppi"] != "pk" or p["rutiini"]:
                continue
            if jar == "dynasty":
                t = dynasty_teksti(p["url"])
            elif jar == "ktweb":
                t = hae_ktweb.teksti(p["url"])
            elif jar == "docuware":
                t = hae_docuware.teksti(p["url"])
            else:
                t = hae_cloudnc.teksti(p["url"])
            p["liput"] = liput(paatososa(t, jar)) if t else ["LUKEMATTA"]

    vhp, huom = [], None
    if vhp_mukaan:
        nahty = set(kasitellyt.get("vhp", {}).get(slug, []))
        raja = (TANAAN - datetime.timedelta(days=21)).isoformat()
        if jar == "docuware":
            lista, huom = [], "viranhaltijapäätöksiä ei julkaista luettelona"  # Pukkila, DocuWare
        elif jar == "dynasty":
            try:
                lista = dynasty_vhp(host)
            except EiSaatavilla as e:
                lista, huom = [], str(e)
        elif jar == "ktweb":
            lista = [{"id": re.search(r"docid=(\d+)", r["url"]).group(1), "pvm": pvm_iso(r["pvm"]), "otsikko": r["otsikko"],
                      "viranhaltija": r["viranhaltija"], "url": r["url"]}
                     for r in hae_ktweb.viranhaltijapaatokset(host, (TANAAN - datetime.timedelta(days=21)).strftime("%d.%m.%Y"), TANAAN.strftime("%d.%m.%Y"))]
        else:
            lista = [{"id": r["url"].split("/content/", 1)[1], "pvm": pvm_iso(r["pvm"]), "otsikko": r["otsikko"],
                      "viranhaltija": r["viranhaltija"], "url": r["url"]} for r in hae_cloudnc.viranhaltijapaatokset(host)]
        vhp = [v for v in lista if v["id"] not in nahty and (not v["pvm"] or v["pvm"] >= raja)]
    return kokoukset, vhp, huom, listalla


def kirjaamatta(kunta, kasitellyt, valinnat, kaikki):
    """Käsitellyksi merkityt kokoukset, joiden pykäliä puuttuu valinnat.json-tiedostosta."""
    jar, host = kunta["jarjestelma"], host_of(kunta["lahde"])
    if jar == "dynasty":
        host = re.sub(r"^https?://", "", kunta["lahde"]).rstrip("/")
    paivia = 8 if kaikki else 3
    raja = (TANAAN - datetime.timedelta(days=paivia)).isoformat()
    docu, tulos = None, []
    for k in kasitellyt.get("kokoukset", []):
        if k["kunta"] != kunta["slug"] or (k.get("kasitelty") or "") < raja \
                or (k.get("pvm") or "") < KIRJAUS_ALKAA:
            continue
        if jar == "dynasty":
            p = dynasty_pykalat(host, k["id"])
        elif jar == "ktweb":
            p = hae_ktweb.pykalat(host, k["id"], "pk")["pykalat"]
        elif jar == "cloudnc":
            p = hae_cloudnc.pykalat(f"https://{host}/fi-FI/Toimielimet/{k['id']}")["pykalat"]
        else:
            docu = docu or {d["id"]: d["url"] for d in hae_docuware.kokoukset(kunta["lahde"])}
            p = hae_docuware.pykalat(docu[k["id"]])["pykalat"] if k["id"] in docu else []
        puuttuu = [r["url"] for r in p if r["url"] not in valinnat]
        if puuttuu:
            tulos.append({"id": k["id"], "pvm": k["pvm"], "toimielin": k["toimielin"], "pykalat": puuttuu})
    return tulos


def merkitse_seuranta(slug, kokoukset):
    """Tulossa-listan asia = seurattava. Täsmäys ensin osoitteella, sitten toimielin + alkuperäinen otsikko."""
    tulossa = lue(f"content/{slug}/tulossa.json", [])
    urlit = {t.get("url") for t in tulossa}
    otsikot = {(norm(t.get("toimielin")), norm(t.get("lahde_otsikko"))) for t in tulossa if t.get("lahde_otsikko")}
    for k in kokoukset:
        if k["tyyppi"] != "pk":
            continue
        for p in k["pykalat"]:
            p["seurattu"] = p["url"] in urlit or (norm(k["toimielin"]), norm(p["otsikko"])) in otsikot


def main():
    a = sys.argv[1:]
    vhp_mukaan = "--vhp" in a
    vain = a[a.index("--kunta") + 1] if "--kunta" in a else None
    kunnat = [k for k in lue("kunnat.json", []) if k.get("tila") == "mukana" and (not vain or k["slug"] == vain)]
    kasitellyt = lue("tila/kasitellyt.json", {})
    jono = {"haettu": datetime.datetime.now().isoformat(timespec="minutes"), "kunnat": {}, "virheet": [],
            "ei_saatavilla": [], "kirjaamatta": {}}
    valinnat = lue("tila/valinnat.json", {})
    for k in kunnat:
        try:
            kok, vhp, huom, listalla = hae_kunta(k, kasitellyt, vhp_mukaan)
            if not listalla:
                jono["virheet"].append(f"{k['slug']}: kokouslista on tyhjä. Sivun rakenne on voinut muuttua, tarkista lista käsin.")
            if huom:
                jono["ei_saatavilla"].append(f"{k['slug']}: {huom}")
            merkitse_seuranta(k["slug"], kok)
            jono["kunnat"][k["slug"]] = {"kokoukset": kok, "vhp": vhp}
        except Exception as e:
            jono["virheet"].append(f"{k['slug']}: {e}")
        try:
            puuttuvat = kirjaamatta(k, kasitellyt, valinnat, vhp_mukaan)
            if puuttuvat:
                jono["kirjaamatta"][k["slug"]] = puuttuvat
        except Exception as e:
            jono["virheet"].append(f"{k['slug']}: kirjausten tarkistus: {e}")
    os.makedirs(os.path.join(JUURI, "tila"), exist_ok=True)
    json.dump(jono, open(os.path.join(JUURI, "tila/jono.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # Yhteenveto
    yht = {"pk": 0, "epj": 0, "pyk": 0, "rut": 0, "lip": 0, "seur": 0, "vhp": 0}
    for slug, d in jono["kunnat"].items():
        pk = [k for k in d["kokoukset"] if k["tyyppi"] == "pk"]
        epj = [k for k in d["kokoukset"] if k["tyyppi"] == "epj"]
        pyk = [p for k in pk for p in k["pykalat"]]
        r = sum(p["rutiini"] for p in pyk)
        l = sum(bool(p.get("liput")) for p in pyk)
        s = sum(bool(p.get("seurattu")) for p in pyk)
        yht["pk"] += len(pk); yht["epj"] += len(epj); yht["pyk"] += len(pyk); yht["rut"] += r
        yht["lip"] += l; yht["seur"] += s; yht["vhp"] += len(d["vhp"])
        if pk or epj or d["vhp"]:
            print(f"{slug}: {len(pk)} pöytäkirjaa ({len(pyk)} pykälää, {r} rutiinia, {l} lipulla, {s} seurattua), "
                  f"{len(epj)} esityslistaa, {len(d['vhp'])} vhp")
    print(f"YHTEENSÄ: {yht['pk']} pöytäkirjaa, {yht['pyk']} pykälää, joista {yht['pyk'] - yht['rut']} lajiteltavaa; "
          f"{yht['epj']} esityslistaa; {yht['vhp']} viranhaltijapäätöstä")
    for v in jono["virheet"]:
        print("VIRHE:", v)
    for h in jono["ei_saatavilla"]:
        print("EI SAATAVILLA:", h)
    for slug, lista in jono["kirjaamatta"].items():
        for m in lista:
            print(f"KIRJAAMATTA: {slug} {m['pvm']} {m['toimielin']}: {len(m['pykalat'])} pykälää")
    if not jono["virheet"] and not jono["kirjaamatta"] and yht["pk"] == yht["epj"] == yht["vhp"] == 0:
        print("JONO TYHJÄ")


if __name__ == "__main__":
    main()
