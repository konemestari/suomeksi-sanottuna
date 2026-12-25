# Suomeksi sanottuna

**Kuntasi päätökset selkeästi.** Kuntien julkiset päätökset kerrottuna asukkaalle tavallisella kielellä – ensin se, mitä päätös tarkoittaa sinulle. Aloitetaan Mäntsälästä.

## Rakenne

- `kunnat.json` – mukana olevat kunnat ja niiden päätösjulkaisut. Kenttä `"vhp": false` merkitään kunnalle, joka ei julkaise viranhaltijapäätösten luetteloa verkossa; kunnan sivun alareunan aineistorivi muodostetaan siitä.
- `aiheet.json` – aiheet asukkaan arjen mukaan
- `sanasto.json` – termien selitykset. Termin ensimmäinen esiintymä jutussa merkitään napautettavaksi (kenttä `haku` on säännöllinen lauseke), ja koko sanasto näkyy Miten kunnassa päätetään? -sivulla. Selitykset ovat yleispäteviä, eivät kuntakohtaisia. Jokaisella termillä on lähde, ja muutokset tarkistetaan TOIMITUS.md:n Sanasto-kohdan mukaan.
- `content/<kunta>/<pvm>-<nimi>.json` – yksi juttu per tiedosto
- `tools/hae_docuware.py` – Pukkilan DocuWare-julkaisu: kokouslista, kokouksen asiakirjat ja pykälät koko kokouksen PDF:stä. Loviisan Dynasty on polussa `/fi/` (`kunnat.json`, kenttä `lahde`).
- `tools/vahti.py` – hakee kaikkien kuntien uudet pöytäkirjat, esityslistat ja viranhaltijapäätökset paikalliseen jonoon (`tila/jono.json`, ei commitoida). Toimitusprosessi ja aikataulu: TOIMITUS.md.
- `tila/valinnat.json` – jokaisen lajitellun pykälän tila (odottaa, julkaistu, hylätty, ohitettu) ja kriteeri tai syykoodi. Ei otsikoita eikä nimiä.
- `build.py` – rakentaa sivuston `docs/`-kansioon (ei riippuvuuksia)
- `tyyli.css`, `sivu.js` – ulkoasu ja pienet toiminnot (kunnan ja tekstin koon muistaminen, aihesuodatus, Näytä lisää, jakaminen, termiselitykset)

## Julkaisu

GitHub Pages: *Settings → Pages → Deploy from a branch*, haara `main`, kansio `/docs`.

Rakenna ennen committia: `python3 build.py`

## Periaatteet

- Asukas on keskiössä: jutuiksi valitaan päätökset, jotka vaikuttavat arkeen.
- Faktat pöytäkirjasta, ei mielipiteitä. Jokaisessa jutussa linkki alkuperäiseen.
- Reilu kaikille puolueille. Yksityishenkilöiden nimiä ei otsikoihin.

## Aineiston haku

Kunnan järjestelmä on `kunnat.json`-tiedoston kentässä `jarjestelma`. `tools/hae_lahteet.py` ja `tools/tarkista_luvut.py` tunnistavat kaikkien kolmen järjestelmän lähdeosoitteet.

**dynasty** (`<kunta>.oncloudos.com`):

- Uusimmat kokousasiat RSS:nä: `/cgi/DREQUEST.PHP?page=rss/meetingitems&show=50`
- Kokouslista (esityslista vai pöytäkirja): `/cgi/DREQUEST.PHP?page=meeting_frames`
- Yksittäinen pykälä: `/cgi/DREQUEST.PHP?page=meetingitem&id=<id>`, PDF: `/kokous/<id>.PDF`
- Viranhaltijapäätökset: `?page=official_frames`, päätös `?page=official_decision&id=<id>`, PDF `/vhp/<id>.PDF`
- `python3 tools/hae_pykala.py <host> <id>` tulostaa pykälän tekstin

**ktweb** (Riihimäki `kunta2.riihimaki.fi`, Hyvinkää `asianhallintavhp.hyvinkaa.fi`), `tools/hae_ktweb.py`:

- Toimielimet ja niiden numerot: `hae_ktweb.py toimielimet <host>`
- Pöytäkirjat: `/ktwebscr/pk_kokl_tweb.htm?oper=where&kirjaamo=<nro>` (tyhjä = kaikki toimielimet; valinnaisesti `&pvm1=pp.kk.vvvv&pvm2=pp.kk.vvvv`). Esityslistat vastaavasti `epj_kokl_tweb.htm`.
- Kokouksen pykälät: `/ktwebscr/pk_asil_tweb.htm?bid=<kokous>`
- Pykälä: verkkosivu `/ktwebscr/fileshow?doctype=7&docid=<id>` (UTF-16), PDF `…doctype=3&docid=<id>`, liitteet `/ktwebscr/pk_attn_tweb.htm?id=<id>` (id = pykälän docid)
- Viranhaltijapäätökset: `hae_ktweb.py vhp <host> <alku> <loppu>` (lomake `vparlist_tweb.htm`)

**cloudnc** (Järvenpää `jarvenpaa.cloudnc.fi`), `tools/hae_cloudnc.py`:

- Toimielimet: `/fi-FI/Toimielimet`, toimielimen kokoukset `/fi-FI/Toimielimet/<slug>`
- Kokous: `/fi-FI/Toimielimet/<slug>/Kokous_<p><k><vvvv>` (päivä ilman etunollia, joten osoite on monitulkintainen: ota se aina `kokoukset`- tai `uudet`-listasta, älä muodosta käsin; pöytäkirjan PDF Lataa-napissa)
- Pykälä: `/fi-FI/content/<asia-id>/<kokous-id>`; PDF:t ja liitteet `/download/noname/{<guid>}/<nro>` (curl tarvitsee `-g`)
- Viranhaltijapäätökset: `/fi-FI/Viranhaltijat`
- CloudNC lisää tekstiin nollalevyisiä välilyöntejä (U+200B); työkalut poistavat ne.

Juttuja tehdään vain pöytäkirjoista eli jo tehdyistä päätöksistä, ei esityslistoista.

## Tulossa päätettäväksi

`content/<kunta>/tulossa.json` – esityslistojen asukkaalle tärkeät asiat. Sivu näyttää tilan päivämäärän mukaan ja piilottaa yli kolme viikkoa vanhat. Keskeneräisellä asialla on kentän `pvm` sijasta `kasitelty`; se näkyy tekstillä ”Kokouspäivä ei vielä tiedossa”, eikä sitä piiloteta. Kun pöytäkirja julkaistaan, asia poistetaan listalta ja siitä kirjoitetaan juttu.

## Ennen julkista julkaisua

- Oma verkkotunnus (päivitä `BASE_URL`)
- Kävijälaskuri: aseta `GOATCOUNTER`-tunnus `build.py`:ssä

## Palaute

Lomake lähettää viestin Workerille (`src/index.js`, polku `/api/palaute`), joka tallentaa sen yksityiseen repoon `konemestari/suomeksi-sanottuna-palaute` issueksi. Worker tarvitsee Cloudflaressa salaisuuden `GITHUB_TOKEN` (fine-grained token, vain palaute-repo, oikeus Issues: Read and write).
