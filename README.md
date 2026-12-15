# Suomeksi sanottuna

**Kuntasi päätökset selkokielellä.** Kuntien julkiset päätökset kerrottuna asukkaalle tavallisella kielellä – ensin se, mitä päätös tarkoittaa sinulle. Aloitetaan Mäntsälästä.

## Rakenne

- `kunnat.json` – mukana olevat kunnat ja niiden päätösjulkaisut
- `aiheet.json` – aiheet asukkaan arjen mukaan
- `content/<kunta>/<pvm>-<nimi>.json` – yksi juttu per tiedosto
- `build.py` – rakentaa sivuston `docs/`-kansioon (ei riippuvuuksia)
- `tyyli.css`, `sivu.js` – ulkoasu ja pienet toiminnot (kunnan muistaminen, aihesuodatus, jakaminen)

## Julkaisu

GitHub Pages: *Settings → Pages → Deploy from a branch*, haara `main`, kansio `/docs`.

Rakenna ennen committia: `python3 build.py`

## Periaatteet

- Asukas on keskiössä: jutuiksi valitaan päätökset, jotka vaikuttavat arkeen.
- Faktat pöytäkirjasta, ei mielipiteitä. Jokaisessa jutussa linkki alkuperäiseen.
- Reilu kaikille puolueille. Yksityishenkilöiden nimiä ei otsikoihin.

## Aineiston haku

Kaikki mukana olevat kunnat (`kunnat.json`) käyttävät Dynasty-julkaisua (`<kunta>.oncloudos.com`):

- Uusimmat kokousasiat RSS:nä: `/cgi/DREQUEST.PHP?page=rss/meetingitems&show=50`
- Kokouslista (esityslista vai pöytäkirja): `/cgi/DREQUEST.PHP?page=meeting_frames`
- Yksittäinen pykälä: `/cgi/DREQUEST.PHP?page=meetingitem&id=<id>`, PDF: `/kokous/<id>.PDF`
- `python3 tools/hae_pykala.py <host> <id>` tulostaa pykälän tekstin

Juttuja tehdään vain pöytäkirjoista eli jo tehdyistä päätöksistä, ei esityslistoista.

## Tulossa päätettäväksi

`content/<kunta>/tulossa.json` – esityslistojen asukkaalle tärkeät asiat. Sivu näyttää tilan päivämäärän mukaan ja piilottaa yli kolme viikkoa vanhat. Kun pöytäkirja julkaistaan, asia poistetaan listalta ja siitä kirjoitetaan juttu.

## Ennen julkista julkaisua

- Oma verkkotunnus (päivitä `BASE_URL`)
- Kävijälaskuri: aseta `GOATCOUNTER`-tunnus `build.py`:ssä

## Palaute

Lomake lähettää viestin Workerille (`src/index.js`, polku `/api/palaute`), joka tallentaa sen yksityiseen repoon `konemestari/suomeksi-sanottuna-palaute` issueksi. Worker tarvitsee Cloudflaressa salaisuuden `GITHUB_TOKEN` (fine-grained token, vain palaute-repo, oikeus Issues: Read and write).
