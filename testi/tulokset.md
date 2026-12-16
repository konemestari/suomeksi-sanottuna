# Testi 2: uusien kuntien aineiston haku

Ajettu 16.12.2026 (ajastettu tehtävä). Pyyntöjä yhteensä 35, 1 s tauko välissä, curl `-A "Mozilla/5.0" -sS -m 30 -L`.
Verkkoasetusten muutos toimi: **kaikki viisi palvelinta vastasivat, ei yhtään proxy-estoa (403 / CONNECT tunnel failed).**

## Yhteystesti

| Kohde | URL | HTTP | Koko | Content-Type |
|---|---|---|---|---|
| vertailu (Mäntsälä) | mantsalad10.oncloudos.com/cgi/DREQUEST.PHP?page=meeting_frames | 200 | 16 950 | text/html; charset=iso-8859-1 |
| Kärkölä | karkola.oncloudos.com/cgi/DREQUEST.PHP?page=meeting_frames | 200 | 15 885 | text/html; charset=iso-8859-1 |
| Riihimäki | kunta2.riihimaki.fi/ktwebscr/pk_tek_tweb.htm | 200 | 12 051 | text/html (ISO-8859-1) |
| Hyvinkää | asianhallintavhp.hyvinkaa.fi/ktwebscr/pk_tek_tweb.htm | 200 | 12 224 | text/html (ISO-8859-1) |
| Järvenpää | jarvenpaa.cloudnc.fi/ | 200 | 45 038 | text/html; charset=utf-8 |

---

## Kärkölä (Dynasty, sama kuin nykyiset kunnat)

**Aukeaa: kyllä.** Kaikki toimii kuten README:n Dynasty-ohjeessa; `tools/hae_pykala.py` toimii sellaisenaan.

- Kokouslista: `https://karkola.oncloudos.com/cgi/DREQUEST.PHP?page=meeting_frames` (200, 15 885 t). Rivit merkitty `Pöytäkirja`/`Esityslista` (`aria-label='Pöytäkirja 14.12.2026'`).
- Toimielimen kokoukset: `?page=meetings&id=<toimielin>` (esim. `id=1` = Kunnanhallitus).
- Kokous: `?page=meeting&id=2026701` (Kunnanhallitus, pöytäkirja 14.12.2026; 200, 20 197 t).
- Pykälät: `?page=meetingitem&id=2026701-1 … 2026701-10` (huom. id muotoa `<kokous>-<järjestysnro>`, ei pykälänumero).
- Pykälä tekstinä: `python3 tools/hae_pykala.py karkola 2026701-3` → "Kunnanhallitus 14.12.2026 § 229 Kunnanvaltuuston kokouksen 7.12.2026 päätösten täytäntöönpano", päätösosa mukana (2 094 merkkiä).
- Koko pöytäkirja PDF: `https://karkola.oncloudos.com/kokous/2026701.PDF` → 200, 341 654 t, application/pdf, alkaa `%PDF-`.
- RSS: `?page=rss/meetingitems&show=30` (sivun oma linkki; samoin kuin muissa).
- **Viranhaltijapäätökset: `?page=official_frames` löytyy** (200, 15 785 t). Mallit:
  - viranhaltijan päätöslista `?page=official_decisions&id=<koodi>` (KOJ, RAKTARK, TJ, YTP …)
  - yksittäinen päätös `?page=official_decision&id=<id>` (esim. 202641729)
  - PDF `https://karkola.oncloudos.com/vhp/<id>.PDF` (esim. 202641910 = kasvatus- ja opetusjohtaja 154/2026, 9.12.2026)
  - RSS `?page=rss/official_decisions&show=30`
- Merkistö: ISO-8859-1 (hae_pykala.py käsittelee).
- Ongelmat: ei havaittu.
- **Ehdotus:** lisää `kunnat.json`:iin host `karkola`, käytä samaa putkea kuin muilla.

---

## Riihimäki (KTweb, Triplan)

**Aukeaa: kyllä.** Kaikki sivut ovat tavallista palvelinpuolen HTML:ää.

- Merkistö: listasivut ISO-8859-1 (ei charset-otsaketta) → dekoodaa `latin-1`. **Pykälän HTML (`doctype=7`) on UTF-16** (`Content-Type: text/html; charset=utf-16`) → dekoodaa `utf-16`.
- Toimielimet (`kirjaamo`-koodit, pk_tek_tweb.htm:n alasvetovalikosta): Kaupunginhallitus 241, Kaupunginvaltuusto 250, Elinvoimalautakunta 4843, Sivistyksen ja hyvinvoinnin lautakunta 6177, Tekninen lautakunta 257, Sosiaali- ja terveyslautakunta 271, Tarkastuslautakunta 299, Keskusvaalilautakunta 738, Hyvinvointijaosto 6196, Alueellinen työllisyysjaosto 7546, Alueellinen ympäristöterveysjaosto 6102, Vammaisneuvosto 6261, Vanhusneuvosto 6253.
- **Pöytäkirjat** (pk_ = pöytäkirja; vain tarkastetut pöytäkirjat):
  - Kokouslista: `https://kunta2.riihimaki.fi/ktwebscr/pk_kokl_tweb.htm?oper=where&kirjaamo=241` – **GET toimii**, tulos identtinen POST-lomakkeen kanssa (200, 17 660 t). Valinnaisesti `&pvm1=pp.kk.vvvv&pvm2=pp.kk.vvvv`. Tyhjä `kirjaamo` = kaikki toimielimet (200 riviä).
  - Toimielimen RSS: `/ktwebscr/pk_rssfeed.htm?toimielin=241` (linkki sivulla, ei testattu).
  - Pykälälista: `/ktwebscr/pk_asil_tweb.htm?bid=<kokous>`; esim. `bid=9725` = Kaupunginhallitus 20/2026, 30.11.2026 (200, 12 431 t).
  - Pykälä HTML: `/ktwebscr/fileshow?doctype=7&docid=<asia>`; esim. `docid=604352` = § 301 Talousarvion toteuma, tammi–lokakuu 2026 (200, 18 236 t, UTF-16). Sisältää päätöksen, päätösehdotuksen, asiaselostuksen ja muutoksenhaun.
  - Pykälä PDF: `/ktwebscr/fileshow?doctype=3&docid=604352` (200, 105 532 t, application/pdf).
  - Liitelista: `/ktwebscr/pk_attn_tweb.htm?id=<asia>` (esim. 604352 → 1 liite) ja liite `/ktwebscr/fileshow?doctype=3&docid=603778&version=1`.
- **Esityslistat** erikseen: `/ktwebscr/epj_tek_tweb.htm` → lomake `epj_kokl_tweb.htm` (oper=where, kirjaamo, pvm1, pvm2), asiahaku `epj_asil2_tweb.htm`. Todennäköisesti sama GET-malli; ei testattu pidemmälle.
- **Viranhaltijapäätökset:** haku `/ktwebscr/vparhaku_tweb.htm` → lista `POST /ktwebscr/vparlist_tweb.htm` kentillä `text, spvm1, spvm2, vin, orderby ("4 desc" = uusin ensin), maxrows (50/500/9999)`. Testi `spvm1=01.12.2026&spvm2=16.12.2026` → 200, 27 717 t; esim. Kaupunginjohtaja 38/2026 (10.12.2026). Päätös PDF:nä `fileshow?doctype=3&docid=<id>` (esim. 604831).
- Ongelmat: ei. Huomio: `dbisa.dll`-polkuja ei tässä versiossa käytetä.
- **Ehdotus:** uusi pieni hakutyökalu KTwebille: kokouslista GET:llä → `pk_asil_tweb.htm?bid=` → pykälät `fileshow?doctype=7&docid=` (UTF-16) ja linkki alkuperäiseen `doctype=3`-PDF:ään.

---

## Hyvinkää (KTweb, Triplan)

**Aukeaa: kyllä.** Täsmälleen sama KTweb-rakenne kuin Riihimäellä (sama työkalu kelpaa, vain host vaihtuu).

- Merkistö: listat ISO-8859-1, pykälä-HTML UTF-16 (kuten Riihimäellä).
- Toimielimet (`kirjaamo`): Kaupunginhallitus 6859, Kaupunginvaltuusto 6866, Tekninen lautakunta 6873, Ympäristölautakunta 6880, Hyvinkään Veden johtokunta 6887, Opetuslautakunta 6901, Tarkastuslautakunta 6908, Kulttuuri- ja hyvinvointilautakunta 6927, Keskusvaalilautakunta 7931 (lakkautetut: Henkilöstöjaosto 6852, Kehittämisjaosto 6894).
- Kokouslista: `https://asianhallintavhp.hyvinkaa.fi/ktwebscr/pk_kokl_tweb.htm?oper=where&kirjaamo=6859` (GET, 200, 32 094 t).
- Pykälälista: `pk_asil_tweb.htm?bid=14327` = Kaupunginhallitus 27/2026, 7.12.2026 (200, 11 565 t), §§ 333–…; sivulla myös "Kooste (PDF)".
- Pykälä HTML: `fileshow?doctype=7&docid=1105342` = § 336 Talouden toteutuminen ajalla 1.1.–31.10.2026 (200, 30 744 t, UTF-16).
- Pykälä PDF: `fileshow?doctype=3&docid=1105342` (200, 108 113 t, application/pdf).
- Liitteet: `pk_attn_tweb.htm?id=1105342` → 3 liitettä, `fileshow?doctype=3&docid=1103601&version=1` jne.
- Viranhaltijapäätökset: `POST vparlist_tweb.htm` (samat kentät) → 200, 21 409 t; esim. Tekninen johtaja 352/2026 (15.12.2026), päätös `fileshow?doctype=7&docid=1107347` ja PDF `doctype=3`.
- Ongelmat: ei.
- **Ehdotus:** sama KTweb-työkalu kuin Riihimäelle.

---

## Järvenpää (CloudNC / Innofactor Dynasty-julkaisu ASP.NET)

**Aukeaa: kyllä.** Sisältö on **palvelimella renderöityä HTML:ää** (ASP.NET WebForms), ei JavaScript-sovellus → erillistä JSON-rajapintaa ei tarvita. Sivulla näkyi vain `api/v1/sitesearchautocomplete/` (hakukentän automaattitäydennys), jota ei testattu.

- Merkistö: UTF-8.
- Etusivu `https://jarvenpaa.cloudnc.fi/` listaa tuoreimmat kokoukset (esityslista/pöytäkirja tekstissä).
- Toimielimet: `/fi-FI/Toimielimet`, toimielin esim. `/fi-FI/Toimielimet/Kaupunginhallitus` (200, 104 607 t) – listaa 150 kokousta vuodesta 2021 alkaen, teksti "Kokous 14.12.2026 Pöytäkirja"/"Esityslista". Muut slugit sivun valikosta (esim. `Kaupunginvaltuusto`, `Kaupunkikehityslautakunta`, `Hyvinvointilautakunta`, `Opetus_ja_kasvatuslautakunta`, `Jaumlrvenpaumlaumln_Veden_johtokunta` – ääkköset muodossa `auml`/`ouml`).
- Kokous: `/fi-FI/Toimielimet/Kaupunginhallitus/Kokous_14122026` (pvm ilman etunollia, `d m yyyy` yhteen) (200, 54 128 t). Sisältää tilan "Pöytäkirja on tarkastettu", pykälälistan §§ 329–344 ja koko pöytäkirjan PDF:n `Lataa`-napissa: `/download/noname/{e48376c2-c578-4bd1-a173-d630c4aac820}/81257`.
- Pykälä: `/fi-FI/content/<asia-id>/<kokous-id>`, esim. `/fi-FI/content/47309/16685` = § 332 Kiinteistön 186-401-0011-0146 määräalan luovutuspäätös (Soolokuja) (200, 68 145 t). Teksti HTML:ssä (Valmistelija, Perustelut, Päätösehdotus, Päätös), liitteet linkkeinä.
- Liite: esim. `/download/noname/{82d5d911-e409-4b08-8439-09edbed96f9f}/81261` "sijaintikartta määräala 186-401-11-146.pdf" (200, 836 608 t, PDF).
- **Annettu esimerkki-PDF** `/download/noname/{48d04844-030c-4fdb-87e0-043e4f4c4f0d}/76117` (KH 9.2.2026): **latautuu**, 200, 2 532 978 t, application/pdf, alkaa `%PDF-`.
- Koko pöytäkirja 14.12.2026 (81257): 200, 3 680 420 t, PDF.
- Viranhaltijapäätökset: `/fi-FI/Viranhaltijat` (200, 92 786 t) – 87 viranhaltijasivua `/fi-FI/Viranhaltijat/<slug>` ja tuoreimmat päätökset `/fi-FI/content/<id>/23`; esim. `/fi-FI/content/47271/23` = Kaupunginjohtaja § 29, 14.12.2026 (200, 79 006 t), teksti HTML:ssä.
- Ongelmat: **curlissa `{}`-aaltosulkeet download-osoitteissa vaativat `-g` (globoff)** tai URL-koodauksen `%7B…%7D`, muuten curl tulkitsee ne globiksi. Kokouksen URL:ssa vain päivämäärä → jos samalla toimielimellä kaksi kokousta samana päivänä, mallia pitää tarkistaa.
- **Ehdotus:** HTML-raapija: toimielinsivu → `Kokous_<dmyyyy>` → `/fi-FI/content/<asia>/<kokous>` -pykälät; linkki alkuperäiseen pykäläsivuun ja PDF:ään.

---

## Yhteenveto

| Kunta | Järjestelmä | Aukeaa | Pykälä tekstinä | PDF | Viranhaltijapäätökset | Merkistö |
|---|---|---|---|---|---|---|
| Kärkölä | Dynasty (oncloudos) | ✅ | `hae_pykala.py karkola <id>` | `/kokous/<id>.PDF` ✅ | `official_frames` ✅ | ISO-8859-1 |
| Riihimäki | KTweb | ✅ | `fileshow?doctype=7` | `fileshow?doctype=3` ✅ | `vparlist_tweb.htm` (POST) ✅ | ISO-8859-1 / pykälä UTF-16 |
| Hyvinkää | KTweb | ✅ | `fileshow?doctype=7` | `fileshow?doctype=3` ✅ | `vparlist_tweb.htm` (POST) ✅ | ISO-8859-1 / pykälä UTF-16 |
| Järvenpää | CloudNC (ASP.NET) | ✅ | `/fi-FI/content/<a>/<k>` | `/download/noname/{guid}/<n>` ✅ | `/fi-FI/Viranhaltijat` ✅ | UTF-8 |

Näytteet tässä kansiossa (14 kpl, kukin < 110 kt): raakasivut alkuperäisessä merkistössä, pykälätekstit (`*_pykala_*.txt`) dekoodattuina UTF-8:ksi.
