# Toimitusprosessi (automaattinen)

Ajastettu tehtävä ajaa tämän prosessin kerran päivässä. Ihminen ei hyväksy juttuja etukäteen. Laatu varmistetaan tyylioppaalla (TYYLIOPAS.md), riippumattomalla faktantarkistuksella ja lukijapalautteella.

## Vaiheet

1. **Hae uudet asiat** jokaisesta kunnasta (`kunnat.json`):
   - kokouslista `…/cgi/DREQUEST.PHP?page=meeting_frames` (näkyy, onko kokouksesta julkaistu esityslista vai pöytäkirja)
   - kokouksen asiat `…?page=meeting&id=<id>` ja yksittäinen pykälä `…?page=meetingitem&id=<id>` (`tools/hae_pykala.py`)
   - viranhaltijapäätökset `…?page=official_frames`
   - Käsitellyt kokoukset kirjataan tiedostoon `tila/kasitellyt.json`, ettei samaa asiaa käsitellä kahdesti.
2. **Päivitä Tulossa päätettäväksi:** poista asiat, joiden kokouksesta on julkaistu pöytäkirja, ja lisää uusien esityslistojen asukkaalle tärkeät asiat.
3. **Valitse jutut** uusista pöytäkirjoista tyylioppaan kohdan 2 mukaan.
4. **Kirjoita** jutut tiedostoiksi `content/<kunta>/<pvm>-<lyhyt-nimi>.json`. Pvm on kokouksen päivä. Lisää kenttä `"julkaistu"` (julkaisupäivä, VVVV-KK-PP). Korjauksen yhteydessä lisätään `"muokattu"` samassa muodossa. Hakukoneet käyttävät näitä päivämääriä.
5. **Faktantarkistus:** jokaisesta jutusta käynnistetään erillinen agentti, joka ei ole nähnyt kirjoitusvaihetta. Se saa jutun JSON-tiedoston, lähdepykälän tekstin ja tyylioppaan. Agentti
   - listaa jokaisen jutun väitteen (luku, päivämäärä, nimi, paikka, päätöksen sisältö) ja merkitsee sen: *lähteessä* / *ei lähteessä* / *ristiriidassa*
   - tarkistaa tyylioppaan säännöt (ehdotus vs. päätös, yksityishenkilöt, puolueet, mielipiteet)
   - palauttaa tuloksen OK tai listan poikkeamista.
6. **Korjaa ja tarkista uudelleen** kerran. Jos poikkeamia on vielä, **juttua ei julkaista**. Se kirjataan tiedostoon `tila/hylatyt.md` syineen.
7. **Rakenna ja testaa:** `python3 build.py`, ja varmista, ettei sivuilla ole JavaScript-virheitä.
8. **Julkaise:** commit ja push main-haaraan. Commit-viestiin listataan uudet jutut ja Tulossa-muutokset.
9. **Raportti:** lyhyt yhteenveto siitä, mitä julkaistiin, mitä hylättiin ja miksi.

## Palaute ja korjaukset

Lukijan ilmoittamat virheet tarkistetaan lähteestä. Aiheellinen virhe korjataan, ja juttuun lisätään `"korjaus"`-merkintä (TYYLIOPAS.md kohta 7).

## Ensimmäinen ajo

`tila/kasitellyt.json` on tyhjä. Ensimmäisellä kerralla käsitellään kunkin kunnan viimeisen 30 päivän pöytäkirjat, ja nykyisten juttujen aiheita ei kirjoiteta uudelleen. Lisäksi jo julkaistut jutut ajetaan faktantarkistuksen läpi, ja virheet korjataan korjausmerkinnällä.
