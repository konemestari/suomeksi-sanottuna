# Suomeksi sanottuna – tyyliopas

Tämä on sivuston sisällön ainoa ohje. Kirjoittaja ja faktantarkistaja noudattavat sitä. Jutut julkaistaan automaattisesti ilman ihmisen hyväksyntää, joten säännöt ovat tiukat. **Epävarmassa tilanteessa juttu jätetään julkaisematta.**

## 1. Periaate

Asukas on keskiössä. Palvelu tehdään asukkaalle, ei kunnalle, puolueille tai sivustolle itselleen.

## 2. Mistä kirjoitetaan

- **Juttuja tehdään vain pöytäkirjoista ja viranhaltijapäätöksistä** eli jo tehdyistä päätöksistä. Esityslistat menevät vain kunnan *Tulossa päätettäväksi* -sivulle (`content/<kunta>/tulossa.json`).
- **Valintaperuste on vaikutus asukkaan arkeen:** koulut ja päivähoito, maksut ja verot, kaavat ja rakentaminen kotikulmilla, tiet ja liikenne, palvelujen muutokset, liikunta ja vapaa-aika, ympäristö.
- **Ei kirjoiteta** rutiinipykälistä (laillisuus, tarkastajat, työjärjestys, ilmoitusasiat), kunnan sisäisistä järjestelyistä ilman näkyvää vaikutusta eikä henkilöstöasioista.
- **Ei koskaan kirjoiteta yksityishenkilöistä:** ei rakennuslupien hakijoita, ei sosiaali- tai terveysasioita, ei yksittäisiä työntekijöitä, ei salassa pidettäviä asioita. Kiinteistöä tai tonttia koskevassa asiassa ei mainita omistajan nimeä.
- Yhdestä kokouksesta tehdään enintään 2–3 juttua. Kymmenen hyvää juttua on parempi kuin sata tasapaksua.

## 3. Miten kirjoitetaan

- **Sävy on ammattimainen, ymmärrettävä ja kansantajuinen.** Kirjoita kuin hyvä paikallislehden toimittaja: asiallisesti, selkeästi ja lukijaa kunnioittaen. Ei virkakieltä, mutta ei myöskään puhekieltä, sloganeita, huudahduksia, vitsejä tai ”meidän” korostamista. Sama koskee sivuston kiinteitä tekstejä, kuten alatunnistetta, lomakkeita ja Tietoa-sivua.

- **Otsikko kertoo, mikä muuttuu**, ei pelkästään sitä, mitä käsiteltiin. Ei klikkiotsikoita, ei kysymysotsikoita juttuihin (Tulossa-sivulla kysymysmuoto käy), ei tunnesanoja.
- **Hakusanat:** otsikossa ja ingressissä käytetään sanoja, joilla asukas hakisi asiaa: paikan, koulun, tien tai palvelun nimi ja arkikielinen ilmaus (”eskari”, ”kunnallisvero”, ”katutyöt”), ei hallinnon termejä (”vuosiluokan hallinnollinen siirto”). Otsikossa on aina vähintään yksi konkreettinen paikka tai asia. Kunnan nimi lisätään sivun otsikkoon automaattisesti, joten sitä ei tarvitse toistaa jutun otsikossa, ellei se ole luonteva.
- Otsikon pituus on enintään noin 90 merkkiä, jotta se näkyy hakutuloksissa kokonaan.
- **Ingressi**: 1–2 virkettä, joissa on olennaisin asia.
- **Leipäteksti**: lyhyitä kappaleita ja yleiskieltä. Termit selitetään, jos niitä on pakko käyttää (esim. ”asemakaava”, ”tarveselvitys”). Luvut lihavoidaan säästeliäästi.
- **Mitä tämä tarkoittaa sinulle?**: 1–3 virkettä siitä, kenen arkeen asia vaikuttaa ja miten. Jos vaikutusta ei ole, sanotaan se suoraan. Osio näkyy heti ingressin jälkeen ennen leipätekstiä, joten sen pitää olla ymmärrettävä pelkän otsikon ja ingressin perusteella. Se ei saa viitata leipätekstin asioihin, joita lukija ei vielä tiedä (esim. ”edellä mainittu”, ”listalla oleva”).
- Pituustavoite on 150–350 sanaa. Lyhyempi on sallittu, jos asiassa ei ole enempää kerrottavaa; täytettä ei lisätä. Lista on sallittu, kun asioita on monta.
- Päivämäärät kirjoitetaan muodossa 7.12.2026 ja rahasummat muodossa 561 357 euroa. Isot summat voi pyöristää (noin 10,5 miljoonaa euroa), jos tarkka luku on myös tekstissä tai lähteessä.

## 3b. Tärkeät päivämäärät

Juttuun lisätään kenttä `"paivamaarat"`, kun lähteessä on asukkaalle tärkeitä päivämääriä. Osio näkyy heti ”Mitä tämä tarkoittaa sinulle?” -osion jälkeen. Jos päivämääriä ei ole, kenttää ei lisätä.

- Mukaan otetaan vain päivät, joilla on merkitystä asukkaalle: muutoksen voimaantulo, nähtävilläolo ja mielipiteiden jättöaika (esim. kaava), asian seuraava käsittely toisessa toimielimessä sekä oikaisuvaatimuksen tai valituksen viimeinen päivä. Ei kokouksen omaa päivämäärää, joka näkyy jo jutussa.
- Muoto: `{"pvm": "VVVV-KK-PP", "mita": "Lyhyt lause siitä, mitä silloin tapahtuu.", "peruste": "vapaaehtoinen lyhyt selitys"}`.
- Jokaisen päivämäärän pitää löytyä lähteestä. **Poikkeus: määräajan saa laskea**, jos lähteessä kerrotaan kaikki laskun tekijät: pöytäkirjan nähtävilläolon alkupäivä, montako päivää siitä katsotaan, että asukas on saanut päätöksestä tiedon (yleensä 7), ja määräajan pituus (oikaisuvaatimus yleensä 14 päivää). Jos lähde lisäksi kertoo, että pyhäpäivälle tai lauantaille osuva viimeinen päivä siirtyy seuraavaan arkipäivään, siirto otetaan huomioon. Lasku tehdään aina skriptillä `tools/laske_maaraaika.py`, ja kenttään lisätään `"laskenta": {"alku": "VVVV-KK-PP", "tiedoksi": 7, "paivia": 14, "siirto": true}` sekä `"peruste"`, joka kertoo lukijalle laskun tekijät. Jos jokin tekijä puuttuu lähteestä tai skripti varoittaa, päivämäärää ei kirjoiteta, vaan kerrotaan pelkkä sääntö leipätekstissä.
- Jos päätöksestä ei saa hakea muutosta (muutoksenhakukielto), määräaikaa ei mainita.

## 4. Faktat

- **Jokainen luku, päivämäärä, nimi, paikka ja väite pitää löytyä lähteestä.** Ei omia päätelmiä, laskelmia, arvioita tai taustatietoja muistista.
- Ehdotus ja päätös erotetaan aina toisistaan. Jos kokous muutti ehdotusta, se kerrotaan.
- Asia, jonka käsittely jatkuu (esim. menee valtuustoon), kerrotaan sellaisena: ”Kunnanhallitus esittää valtuustolle…”, ei ”Kunta päätti…”.
- Ei suhteutettuja lukuja (€/asukas), ellei lähteessä ole sekä luku että asukasmäärä.
- Puolueiden nimet kirjoitetaan isolla, kun kyse on puolueesta (Keskustan valtuustoryhmä, Vihreiden valtuustoryhmä), jotta niitä ei sekoiteta yleissanoihin.

## 5. Puolueet ja äänestykset

- **Aloitteet:** kerrotaan aloitteen jättänyt valtuustoryhmä tai nimetyt valtuutetut sellaisina kuin asiakirja ne kertoo. Allekirjoittajia ei arvata käsialasta, eikä ”ym.”-lyhennettä käytetä.
- **Äänestykset:** äänestyksen tulos kerrotaan aina (esim. 20–3). Puolueittainen kooste tehdään **vain, jos puolueet käyvät ilmi pöytäkirjasta itsestään** (esim. äänestysluettelossa on puoluetunnukset). Silloin kerrotaan, miten kukin puolue äänesti, ja jos puolueen valtuutetut äänestivät eri tavoin, se kerrotaan (esim. ”Kokoomuksen valtuutetuista neljä äänesti esityksen puolesta ja yksi vastaan”). Jos pöytäkirjasta ei näe jokaisen äänestäjän puoluetta, kerrotaan vain tulos.
- Puoluetietoa ei haeta muista lähteistä, eikä luottamushenkilöiden nimistä tai puolueista koota luetteloita tai tiedostoja sivustolle, repoon tai toimituksen työtiedostoihin.
- Kaikkia puolueita kohdellaan samoin. Kenenkään kantaa ei arvioida.
- Yksittäisten luottamushenkilöiden äänestyksiä ei koota henkilökohtaisiksi äänestyshistorioiksi, profiileiksi tai haettaviksi tietokannoiksi. Äänestykset kerrotaan aina jutun asian yhteydessä.

## 6. Mitä ei tehdä

- Ei mielipiteitä, arvioita päätöksen hyvyydestä, spekulointia eikä ”kriitikot sanovat” -kehystystä.
- Ei lainauksia, jotka ovat yli 15 sanaa.
- Ei tekstiä, joka hyödyttää sivua enemmän kuin lukijaa.

## 7. Korjaukset

Virhe korjataan heti, kun se huomataan. Juttuun lisätään kenttä `"korjaus"`, jossa kerrotaan päivämäärä ja mitä korjattiin. Korjausta ei piiloteta.

## 8. Tulossa päätettäväksi

- Esityslistan asukkaalle tärkeät asiat, 1–3 virkettä per asia, otsikko arkikielellä.
- Puhutaan aina ehdotuksena (”Ehdotuksen mukaan…”, ”Lautakunta päättää…”).
- Kun pöytäkirja julkaistaan, asia poistetaan listalta, ja jos se täyttää kohdan 2 kriteerit, siitä kirjoitetaan juttu.
