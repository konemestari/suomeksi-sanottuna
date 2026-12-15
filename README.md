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
