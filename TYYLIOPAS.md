# Suomeksi sanottuna – tyyliopas

Tämä on sivuston sisällön ainoa ohje. Kirjoittaja ja faktantarkistaja noudattavat sitä. Jutut julkaistaan automaattisesti ilman ihmisen hyväksyntää, joten säännöt ovat tiukat. **Epävarmassa tilanteessa juttu jätetään julkaisematta.** (Ristiriitaiset asiakirjat: ks. kohta 4a.)

## 1. Periaate

Asukas on keskiössä. Palvelu tehdään asukkaalle, ei kunnalle, puolueille tai sivustolle itselleen.

## 2. Mistä kirjoitetaan

**Tavoite: jokainen tärkeä päätös löytyy sivustolta.** Kaikista kokouksista ei kirjoiteta. Puuttuva tärkeä juttu on kattavuusvirhe, ja se on yhtä vakava kuin faktavirhe.

- **Juttuja tehdään vain pöytäkirjoista ja viranhaltijapäätöksistä** eli jo tehdyistä päätöksistä. Esityslistat menevät vain kunnan *Tulossa päätettäväksi* -sivulle (`content/<kunta>/tulossa.json`).

**Päätös on tärkeä, jos se täyttää yhdenkin kriteerin:**

1. **Asukkaan rahat:** veroprosentit, maksut ja taksat (esim. päivähoito, vesi, jätehuolto, liikuntapaikat) sekä avustusten jakoperusteet.
2. **Palvelut:** koulu, päiväkoti, kirjasto, liikuntapaikka tai muu palvelu perustetaan, lakkautetaan tai siirretään, tai sen laajuus tai aukiolo muuttuu olennaisesti. Vaalien äänestyspaikoista ja ennakkoäänestyksen ajoista kirjoitetaan aina, kun kunta päättää niistä.
3. **Maankäyttö:** yleiskaava, asemakaava tai sen muutos (myös käynnistäminen ja nähtäville asettaminen), rakennusjärjestys, iso rakennus- tai tiehanke.
4. **Kunnan suunta ja talous:** talousarvio ja sen muutos, tilinpäätös, strategia, investointiohjelma, lainanotto, suuri hankinta tai kiinteistökauppa. Hankinta, investointi tai kauppa on aina tärkeä, jos sen arvo on vähintään 0,5 % kunnan talousarvion toimintamenoista (raja euroina on `kunnat.json`-tiedoston kentässä `isoraha` ja sen laskuperuste kentässä `isoraha_peruste`; rajat päivitetään, kun uuden vuoden talousarviot on hyväksytty). Pienemmät arvioidaan muiden kriteerien kautta.
5. **Asukkaan vaikutusmahdollisuus:** päätös avaa määräajan tai kuulemisen, esimerkiksi muistutuksen, mielipiteen, haun tai valituksen.
6. **Aloitteet:** valtuustoaloitteet ja kuntalaisaloitteet sekä niihin annetut vastaukset.
7. **Erimielisyys:** asiasta äänestettiin, se palautettiin valmisteluun, siitä jätettiin eriävä mielipide tai päätös poikkeaa esityksestä.
8. **Valtuusto:** valtuuston asioista kirjoitetaan oletuksena aina. Poikkeuksia ovat rutiinipykälät ja henkilövalinnat.

**Asian vaiheet:** jos asian käsittely jatkuu toisessa toimielimessä (esim. lautakunta → kunnanhallitus → valtuusto), juttu kirjoitetaan, kun lopullinen päättäjä on päättänyt. Sitä ennen asia näkyy Tulossa päätettäväksi -sivulla.

**Pöydälle pantu asia:** siitä ei kirjoiteta juttua. Asia pysyy Tulossa päätettäväksi -sivulla merkinnällä ”pantiin pöydälle”, ja juttu kirjoitetaan, kun asiasta päätetään.

- **Ei kirjoiteta** rutiinipykälistä (laillisuus, tarkastajat, työjärjestys, ilmoitusasiat, kokousajat), kunnan sisäisistä järjestelyistä ilman asukkaalle näkyvää vaikutusta, henkilöstöasioista eikä luottamushenkilöiden valinnoista.
- **Ei koskaan kirjoiteta yksityishenkilöistä:** ei rakennuslupien hakijoita, ei sosiaali- tai terveysasioita, ei yksittäisiä työntekijöitä, ei salassa pidettäviä asioita. Kiinteistöä tai tonttia koskevassa asiassa ei mainita omistajan nimeä.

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

## 4a. Ristiriitaiset asiakirjat

Kunnan asiakirjoissa voi olla keskenään ristiriitaisia tietoja, esimerkiksi eri luku päätöstekstissä ja liitteessä. Toimitus ei selvitä, kumpi on oikea, vaan kertoo ristiriidan lukijalle.

- **Kerrotaan molemmat tiedot ja mistä ne ovat**, esimerkiksi: ”Päätöstekstissä määrä on 251,37 henkilötyövuotta, liitteessä 243,35. Asiakirjoista ei selviä, kumpi on oikea.” Molemmat asiakirjat lisätään lähteisiin.
- **Ei arvata** syytä eikä sitä, kumpi tieto pitää paikkansa. Ristiriitaa ei nosteta otsikkoon eikä sitä kommentoida.
- **Ensin varmistetaan, että ristiriita on todellinen:** tiedot koskevat samaa asiaa, samaa ajankohtaa ja samaa rajausta. Faktantarkistaja tarkistaa tämän erikseen. Jos siitä ei voi olla varma, ristiriitaa ei väitetä.
- **Sivuseikka jätetään pois**, jos juttu on ymmärrettävä ilman sitä.
- **Jos epäselvää on se, mitä päätettiin, juttua ei julkaista.**
- Jos kunta korjaa asiakirjan, juttu päivitetään ja siihen lisätään korjausmerkintä.

## 4b. Tavallisimmat virheet

Faktantarkistuksissa ja jälkitarkastuksessa toistuneet virheet (kooste 25.12.2026). Käy lista läpi ennen kuin juttu lähetetään tarkistukseen.

- **Aloitteen vastaus:** valtuusto yleensä *merkitsee vastauksen tiedoksi* ja *toteaa aloitteen loppuun käsitellyksi*. Ei kirjoiteta ”hyväksyi vastauksen”, ellei päätöksessä sanota niin. Käsittelyn päättyminen kerrotaan.
- **”Ei kerrota” -virke:** väite, että aikataulua, hintaa tai muuta tietoa ei ole, tarkistetaan myös pykälän liitteistä (sopimus, selostus, tarjouspyyntö, taksa). Jos liitettä ei saa auki, kirjoitetaan ”päätöstekstissä ei kerrota”.
- **Perustelu ei ole tosiasia:** valmistelun arvio, perustelu ja aikataulu merkitään sanoilla ”valmistelun mukaan” tai ”kunnan mukaan”. Tavoitetta ei kirjoiteta lopputuloksena.
- **Koko päätös:** jos päätöksessä on monta kohtaa, juttu ei anna kuvaa, että niitä on vain yksi. Myös poistetut ja lisätyt kohdat, palautukset ja se, kuka päättää lopusta, mainitaan.
- **Rajaus ”koskee vain”:** ”Mitä tämä tarkoittaa sinulle?” -osiossa ei rajata vaikutusta suppeammaksi kuin lähde. Jos muutoksia on muitakin, sanotaan ”muun muassa”.
- **Suunta ja syy:** summan muutokselle annetaan vain lähteen syyt, ja usean vuoden kehitys tarkistetaan vuosi kerrallaan taulukosta (esim. laina pienenee ensin ja kasvaa sitten).
- **Rooli ja nimi:** henkilöä ei nimetä jäseneksi tai valtuutetuksi, ellei lähde sano niin. Toimielimen ja paikan nimi kopioidaan lähteestä.
- **Vero ja yksikkö:** maksusta kerrotaan, sisältyykö siihen arvonlisävero, jos lähde kertoo sen.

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
- Kun lopullisen päätöksen pöytäkirja julkaistaan, asia poistetaan listalta, ja jos se täyttää kohdan 2 kriteerit, siitä kirjoitetaan juttu.
- Pöydälle pantu asia jää listalle, ja sen kuvaukseen lisätään, että asia pantiin pöydälle ja milloin.
- **Keskeneräinen asia pysyy listalla.** Jos asukkaalle tärkeän asian käsittely jatkuu toisessa toimielimessä, asia palautettiin valmisteluun tai se pantiin pöydälle, se näkyy listalla myös silloin, kun seuraavan kokouksen päivä ei ole tiedossa. Sivulla lukee silloin ”Kokouspäivä ei vielä tiedossa” ja seuraavaksi päättävä toimielin. Kuvauksessa kerrotaan, kuka asiaa viimeksi käsitteli, milloin ja mitä se päätti tai esitti. Seuraava toimielin otetaan lähteestä; sitä ei päätellä. Kokouspäivää ei arvioida.
- Pelkkä lausunto toiselle toimielimelle ja vähäinen asia eivät kuulu listalle.
