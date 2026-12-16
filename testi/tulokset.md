# Uusien kuntien aineiston haku – testi 16.12.2026

Tämä korvaa aiemman saman päivän ajon (commit 52a4a0e), jossa proxy esti kaikki yhteydet. Nyt yhteydet toimivat.

Testattu curlilla (`-A "Mozilla/5.0" -sS -m 30 -L`), noin 1 s tauko pyyntöjen välillä, yhteensä 29 pyyntöä. Juttuja ei kirjoitettu, mainiin ei koskettu.

## Yhteenveto

| Kunta | Järjestelmä | Aukeaako | Merkistö | Hakutapa |
|---|---|---|---|---|
| Mäntsälä (vertailu) | Dynasty | 200, 16 950 t | ISO-8859-1 | ennallaan |
| Kärkölä | Dynasty 7.00.030 | 200, 15 885 t | ISO-8859-1 | täsmälleen kuten Mäntsälä, `tools/hae_pykala.py karkola <id>` toimii sellaisenaan |
| Riihimäki | KTweb (Triplan) | 200, 12 051 t | listat ISO-8859-1, **pykälä-HTML UTF-16 (BOM)** | GET-osoitteet + yksi POST kokouslistaan (tai RSS) |
| Hyvinkää | KTweb (Triplan) | 200, 12 224 t | listat ISO-8859-1, **pykälä-HTML UTF-16LE ilman BOMia** | sama kuin Riihimäki |
| Järvenpää | CloudNC (ASP.NET) | 200, 45 038 t | UTF-8 | palvelimella renderöityä HTML:ää, ei JS-sovellusta; selkeät GET-osoitteet |

Proxy ei estänyt yhtään pyyntöä (ei 403/CONNECT-virheitä).

---

## Kärkölä – `karkola.oncloudos.com` (Dynasty)

Kaikki pyynnöt HTTP 200.

- Kokouslista: `/cgi/DREQUEST.PHP?page=meeting_frames` – toimielimen viimeisin kokous, tyyppi (Pöytäkirja / Muistio / Esityslista) ja päivä.
  - Toimielimen kaikki kokoukset: `?page=meetings&id=<toimielin>` (kunnanhallitus 1, valtuusto 16, tekninen ltk 31, sivistys- ja hyvinvointiltk 155, ympäristöltk 154, tarkastusltk 444)
- Kokous: `?page=meeting&id=2026701` (kunnanhallitus 14.12.2026, pöytäkirja) – pykälät listana.
- Pykälä: `?page=meetingitem&id=2026701-5` = § 231 *Leirikoulun järjestämisen kustannusten väliaikainen rahoitus*.
  **Huom:** id:n loppuosa on järjestysnumero, ei §-numero.
- `python3 tools/hae_pykala.py karkola 2026701-5` toimi: teksti, päätösehdotus ja päätös mukana (näyte `naytteet/karkola_pykala_2026701-5.txt`).
- Koko pöytäkirjan PDF: `/kokous/2026701.PDF` → 200, application/pdf, 341 654 t (`%PDF-1.7`). Ei tallennettu (yli 200 kt).
- Pykälän PDF: `/kokous/2026701-5.PDF`, muutoksenhakuohje `/kokous/2026701-5-0.PDF`.
- RSS: `?page=rss/meetingitems&show=30` (sivun oma RSS-linkki; kokous-RSS:n linkki on sivulla rikki: `...show=30?page=rss/meetings&show=30`).
- **Viranhaltijapäätökset löytyvät**: `?page=official_frames` → 200, 15 785 t. Päätös: `?page=official_decision&id=202641729`, RSS `?page=rss/official_decisions&show=30`. Julkaisevia viranhaltijoita vähän (esim. kasvatus- ja opetusjohtaja, rakennustarkastaja, tekninen johtaja).

**Ehdotus:** lisätään `kunnat.json`iin samalla rakenteella kuin Mäntsälä, ei koodimuutoksia.

---

## Riihimäki – `kunta2.riihimaki.fi` (KTweb)

Kaikki pyynnöt HTTP 200.

- Pöytäkirjojen haku: `/ktwebscr/pk_tek_tweb.htm` (esityslistat erikseen: `/ktwebscr/epj_tek_tweb.htm`, joten pöytäkirjat ja esityslistat eivät sekoitu).
- Toimielinten koodit (`kirjaamo`): kaupunginhallitus 241, valtuusto 250, tekninen ltk 257, elinvoimaltk 4843, sivistyksen ja hyvinvoinnin ltk 6177, sosiaali- ja terveysltk 271, tarkastusltk 299, vesihuoltoliikelaitos 292, vanhusneuvosto 6253, vammaisneuvosto 6261.
- Toimielimen kokouslista: **POST** `/ktwebscr/pk_kokl_tweb.htm` data `oper=where&kirjaamo=241&pvm1=&pvm2=` (tyhjä `kirjaamo` = kaikki, 200 riviä).
  - Helpompi: **RSS** `GET /ktwebscr/pk_rssfeed.htm?toimielin=241` (ISO-8859-1 XML; content-type tosin text/html) – otsikko "Kaupunginhallitus: 20/2026 30.11.2026 17:05" ja linkki kokoukseen.
- Kokouksen pykälälista: `/ktwebscr/pk_asil_tweb.htm?bid=9725` (KH 30.11.2026, viimeisin julkaistu KH-pöytäkirja).
- Koko pöytäkirja PDF: `/ktwebscr/fileshow?doctype=3&docid=605279`
- Pykälä HTML: `/ktwebscr/fileshow?doctype=7&docid=604362` (§ 306 *Aiesopimus liikuntahallin toteutuksesta*) → `text/html; charset=utf-16`
- Pykälä PDF: `/ktwebscr/fileshow?doctype=3&docid=604362` → 200, 76 855 t (näyte tallennettu).
- Liitteet: `/ktwebscr/pk_attn_tweb.htm?id=604360` → linkit `fileshow?doctype=3&docid=<liite>&version=1`. Ei-julkiset liitteet merkitty "(ei verkkojulkinen)".
- Pykälän rakenne: Päätös ja Käsittely ovat **heti alussa**, ennen päätösehdotusta ja asiaselostusta.
- Viranhaltijapäätökset: haku `/ktwebscr/vparhaku_tweb.htm`, lista **POST** `/ktwebscr/vparlist_tweb.htm` data `text=&spvm1=01.12.2026&spvm2=16.12.2026&vin=&orderby=4+desc&maxrows=50` → päätös `fileshow?doctype=7&docid=<id>` (HTML) / `doctype=3` (PDF), liitteet `vparattn_tweb.htm?id=<id>`. RSS: `/ktwebscr/vpar_rssfeed.htm?text=&vin=...`. Paljon henkilöstöpäätöksiä (nimiä) – suodatettava.
- `ktwebbin/dbisa.dll`-polkuja ei käytetty; kaikki toimii `/ktwebscr/*.htm`- ja `fileshow`-osoitteilla.

---

## Hyvinkää – `asianhallintavhp.hyvinkaa.fi` (KTweb)

Kaikki pyynnöt HTTP 200. Sama KTweb kuin Riihimäellä, samat polut.

- Toimielinkoodit: kaupunginhallitus 6859, valtuusto 6866, tekninen ltk 6873, ympäristöltk 6880, Hyvinkään Veden johtokunta 6887, opetusltk 6901, tarkastusltk 6908, kulttuuri- ja hyvinvointiltk 6927, keskusvaaliltk 7931.
- Kokouslista: POST `/ktwebscr/pk_kokl_tweb.htm` `oper=where&kirjaamo=&pvm1=&pvm2=` → kaikki toimielimet uusin ensin (esim. valtuusto 14.12.2026 bid=14294, KH 7.12.2026 bid=14327). RSS-polku todennäköisesti sama (`pk_rssfeed.htm?toimielin=<koodi>`), ei testattu.
- Kokous: `/ktwebscr/pk_asil_tweb.htm?bid=14327` (KH 7.12.2026, 27/2026); koko pöytäkirja PDF `fileshow?doctype=3&docid=1105740`.
- Pykälä HTML: `/ktwebscr/fileshow?doctype=7&docid=1105356` (§ 343 *Eduskuntavaalien 2027 äänestyspaikat*) → `charset=utf-16`, **ilman BOMia** → purettava `utf-16-le`.
- Pykälä PDF: `fileshow?doctype=3&docid=1105356` → 200, 77 184 t.
- Liitteet: `pk_attn_tweb.htm?id=<docid>`.
- Pykälän rakenne: valmisteluteksti → ehdotus → **Päätös** lopussa ("Hyväksyttiin esityksen mukaan.").
- Viranhaltijapäätökset: `/ktwebscr/vparhaku_tweb.htm` (200) → POST `vparlist_tweb.htm` kuten Riihimäellä (ei testattu listausta).

**Ehdotus KTwebille (Riihimäki + Hyvinkää):** uusi apuskripti, esim. `tools/hae_ktweb.py <host> <docid>`, joka hakee `fileshow?doctype=7&docid=` ja purkaa merkistön Content-Typen mukaan (utf-16 → BOM:n mukaan, muuten utf-16-le; muut latin-1). Kokouksia seurataan RSS:llä (`pk_rssfeed.htm?toimielin=`) tai POST-kokoushaulla; pykälät ja docid:t poimitaan `pk_asil_tweb.htm?bid=`-sivulta (rivillä `doctype=7` = HTML, `doctype=3` = PDF). Pykälänumero löytyy pykälän tekstistä ("306 §" / "§ 343").

---

## Järvenpää – `jarvenpaa.cloudnc.fi` (CloudNC)

Kaikki pyynnöt HTTP 200, UTF-8. **Sisältö on tavallista palvelinpuolen HTML:ää** (ASP.NET WebForms); JS:ssä ainoa API on `/api/v1/sitesearchautocomplete/` (sivuhaku). Erillistä JSON-rajapintaa ei tarvita.

- Etusivu `/` listaa "Tulevat kokoukset" (esityslistat) ja "Uudet pöytäkirjat" sekä viimeisimmät viranhaltijapäätökset.
- Toimielimet: `/fi-FI/Toimielimet`; toimielin: `/fi-FI/Toimielimet/Kaupunginhallitus` (kaikki kokoukset, merkintä "Pöytäkirja"/"Esityslista"). Ääkköset slugeissa muodossa `Jaumlrvenpaumlaumln_Veden_johtokunta`.
- Kokous: `/fi-FI/Toimielimet/Kaupunginhallitus/Kokous_14122026` (päivä ilman etunollia: `Kokous_9122026`, `Kokous_2992026`). Sivulla teksti "Pöytäkirja on tarkastettu", §-lista ja osallistujat.
- Koko pöytäkirja PDF: `/download/noname/{e48376c2-c578-4bd1-a173-d630c4aac820}/81257` (linkki "Lataa" kokoussivulla; ei ladattu).
- Pykälä: `/fi-FI/content/<asia-id>/<kokous-id>`, esim. `/fi-FI/content/47311/16685` = KH 14.12.2026 § 342 (kokous-id 16685, pykälät 47298–47313 = § 329–344). Teksti, ehdotus, päätös ja "Oheismateriaali"-liitteet (`/download/noname/{guid}/<nro>`) samalla sivulla. Ei-julkiset liitteet merkitty "Ei vielä julkinen, Ei julkaista verkossa".
  - Huom: esimerkkipykälän päätös oli "Siirrettiin jatkokokoukseen 21.12.2026" – pöytäkirjassa voi olla siirrettyjä asioita.
- Esimerkki-PDF `/download/noname/{48d04844-030c-4fdb-87e0-043e4f4c4f0d}/76117` (KH 9.2.2026) → **latautuu**: 200, application/pdf, 2 532 978 t (ei tallennettu).
- Viranhaltijapäätökset: `/fi-FI/Viranhaltijat` → `/fi-FI/Viranhaltijat/Kaupunginjohtaja` → päätös `/fi-FI/content/47271/11508` (§ 29, viranhaltijan id 11508).
- RSS-syötettä ei löytynyt.

**Ehdotus:** skripti `tools/hae_cloudnc.py`, joka lukee toimielinsivun kokouslinkit (`Kokous_<pvm>` + tyyppi Pöytäkirja), kokoussivun `/fi-FI/content/<id>/<kokous>`-linkit ja pykäläsivun tekstin (UTF-8, rajaus otsikosta "Oheismateriaali"-osioon asti).

---

## Ongelmat ja huomiot

- KTwebin pykälä-HTML on UTF-16 – nykyinen `hae_pykala.py`-logiikka (utf-8/latin-1) tuottaisi roskaa.
- KTwebin kokouslista vaatii POSTin; RSS-syöte toimii GETillä.
- Kärkölän pykälä-id:n järjestysnumero ≠ §-numero (sama kuin muissa Dynasty-kunnissa).
- Viranhaltijapäätöksissä paljon henkilöstöasioita nimineen – ei kerätä niitä.

## Näytteet (`naytteet/`, 13 tiedostoa, kaikki < 80 kt)

Dynasty: `karkola_meeting_frames.html`, `karkola_kh_2026701.html`, `karkola_pykala_2026701-5.txt`, `karkola_official_frames.html`
KTweb: `riihimaki_kh_kokoukset.html` (POST-tulos), `riihimaki_rss_241.xml`, `riihimaki_kh_9725.html`, `riihimaki_pykala_604362.txt` (UTF-8:ksi purettu), `riihimaki_pykala_604362.pdf`, `hyvinkaa_kh_14327.html`, `hyvinkaa_pykala_1105356.txt` (UTF-8:ksi purettu)
CloudNC: `jarvenpaa_kh_14122026.html`, `jarvenpaa_pykala_47311.txt`
