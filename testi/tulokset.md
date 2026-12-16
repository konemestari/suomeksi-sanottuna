# Hakuskriptien testi 16.12.2026

Testattu commit `88b8e41` oikeilla kuntien sivuilla. Kunkin komennon tuloste ja virheet ovat tiedostoissa `testi/<nimi>.txt`. Kokonaisia pöytäkirjoja ei ole tallennettu. Komentojen välillä pidettiin vähintään sekunnin tauko. Skriptien sisäiset pyynnöt lähtivät kuitenkin ilman taukoa, koska `hae_lahteet`, `tarkista_luvut` ja CloudNC:n `teksti` tekevät useita pyyntöjä peräkkäin (ks. E1–E2). Pyyntöjä tehtiin yhteensä noin 45. Skripteihin ei ole tehty muutoksia. Rivimäärä tarkoittaa tulosteen rivejä ilman komento- ja poistumiskoodiriviä.

## Yhteenveto

| Kunta | Järjestelmä | Tulos |
|---|---|---|
| Riihimäki | KTweb | Toimii, paitsi `vhp`, joka palauttaa tyhjän listan (bugi, ks. V1) |
| Hyvinkää | KTweb | Toimii. `esityslistat` on tyhjä, koska sivustolla ei ole julkaistuja esityslistoja (ei bugi) |
| Järvenpää | CloudNC | Toimii. Tekstissä on nollalevyisiä välilyöntejä, jotka haittaavat lukutarkistusta (V4) |
| Mäntsälä | Dynasty (regressio) | Toimii. Molemmat lähteet luetaan, ja `tarkista_luvut` antaa tuloksen ok |

## Komennot

| Tiedosto | Komento | Toimi | Rivejä | Havainnot |
|---|---|---|---|---|
| riihimaki_toimielimet | `hae_ktweb.py toimielimet kunta2.riihimaki.fi` | kyllä | 28 | Jokainen toimielin tulee listaan kahdesti (V2). KH = 241 |
| riihimaki_kokoukset | `kokoukset … 241` | kyllä | 64 | Uusin pöytäkirja on 30.11.2026, bid 9725 |
| riihimaki_esityslistat | `esityslistat … 241` | kyllä | 1 | 14.12.2026, bid 9775. Käsin tarkistettu `pykalat … 9775 epj`, ja se toimii |
| riihimaki_pykalat | `pykalat … 9725` | kyllä | 23 | Rivillä on otsikko, kooste-PDF, 21 pykäläriviä ja liitelippu. Läsnäolijoiden ja ohjeiden rivit näkyvät tyhjällä §-numerolla |
| riihimaki_teksti | `teksti …doctype=7&docid=604358` (§ 304) | kyllä | 53 | Päätös-kohta on mukana ("Ehdotus hyväksyttiin."). Ääkköset ovat oikein (UTF-16), eikä korvausmerkkejä ole. Teksti jatkuu loppuun asti |
| riihimaki_liitteet | `liitteet … 604358` | kyllä | 1 | Liitteen nimi ja doctype=3-osoite tulevat oikein |
| riihimaki_vhp | `vhp … 01.12.2026 16.12.2026` | **ei** | 0 | **Lista on tyhjä**, vaikka sivulla on 53 päätöstä (V1) |
| hyvinkaa_toimielimet | `toimielimet asianhallintavhp.hyvinkaa.fi` | kyllä | 22 | Jokainen toimielin tulee listaan kahdesti (V2). KH = 6859 |
| hyvinkaa_kokoukset | `kokoukset … 6859` | kyllä | 136 | Uusin on 7.12.2026, bid 14327 |
| hyvinkaa_esityslistat | `esityslistat … 6859` | kyllä* | 0 | Lista on tyhjä. Raakasivulta tarkistettu, että taulukko "Haetut kokoukset" on oikeasti tyhjä ja `epj_tek`-sivulla on sama numero 6859. Kyse ei ole bugista |
| hyvinkaa_pykalat | `pykalat … 14327` | kyllä | 17 | Rivillä on 15 pykäläriviä, joista 13 numeroituja, ja kooste-PDF |
| hyvinkaa_teksti | `teksti …docid=1105348` (§ 339) | kyllä | 94 | Päätös-kohta on mukana ("Hyväksyttiin esityksen mukaan."). Päätöshistoriassa on kolme Päätös-kohtaa. Ääkköset ja € ovat oikein |
| hyvinkaa_teksti_virheellinen_id | `teksti …docid=1105343` (näppäilyvirhe) | ei | 2 | Komento palautti virhesivun "Tiedosto ei ole saatavilla" **koodilla 0** (V3) |
| hyvinkaa_liitteet | `liitteet … 1105348` | kyllä | 2 | Kaavakartta ja kaavaselostus |
| hyvinkaa_vhp | `vhp … 01.12.2026 16.12.2026` | kyllä | 39 | Päivämäärä, numero, viranhaltija, otsikko ja osoite tulevat oikein |
| jarvenpaa_toimielimet | `hae_cloudnc.py toimielimet jarvenpaa.cloudnc.fi` | kyllä | 19 | Slugeissa näkyy HTML-entiteettien jäänteitä (esim. `Jaumlrvenpaumlaumln_Veden_johtokunta`), mutta ne ovat sivuston omia osoitteita |
| jarvenpaa_kokoukset | `kokoukset … Kaupunginhallitus` | kyllä | 149 | Kaikki rivit ovat pöytäkirjoja, esityslistoja ei listata. Uusin on 14.12.2026 |
| jarvenpaa_pykalat | `pykalat …/Kokous_14122026` | kyllä | 18 | Tila "Pöytäkirja on tarkastettu", PDF-osoite ja 16 pykälää tulevat oikein |
| jarvenpaa_teksti | `teksti …/content/47309/16685` (§ 332) | kyllä | 44 | Päätös-kohta on mukana ("Tämä pykälä siirrettiin jatkokoukseen 21.12.2026."). Ääkköset ovat oikein. Liitteistä tulee neljä LIITE-riviä, ja salassa pidettävä liite puuttuu niistä oikein. Tekstissä on neljä U+200B-merkkiä (V4) |
| jarvenpaa_vhp | `vhp jarvenpaa.cloudnc.fi` | kyllä | 15 | Tulosteessa on vain otsikko ja osoite, ei päivämäärää eikä päättäjää (E3) |
| hae_lahteet | `hae_lahteet.py /tmp/testi.json` | kyllä | 5 lähdettä | Kaikki viisi lähdettä tunnistettiin ja luettiin, eikä yhtään jäänyt lukematta. Lähteet: Riihimäki HTML 53 riviä, Riihimäki PDF 174, Hyvinkää liite (kaavaselostus) 1 665, Järvenpää pykälä 40 ja Järvenpää pöytäkirja-PDF 5 111. PDF:ssä on 1 049 U+200B-merkkiä ja 4 korvausmerkkiä (V4, V5) |
| tarkista_luvut_testi | `tarkista_luvut.py /tmp/testi.json` | kyllä | 1 | Tulos on ok. Testijutussa ei ole lukuja, joten ajo testaa vain lähteiden luvun |
| mantsala_regressio | `tarkista_luvut.py content/mantsala/2026-11-16-veroprosentit-2027.json` | kyllä | 3 | Tulos on ok ja kaksi pyöristystä. Dynasty-HTML on 285 riviä ja PDF 157 riviä, ja kummassakin on Päätös-kohta |

## Virheet ja korjausehdotukset

**V1. Riihimäen `vhp` palauttaa tyhjän listan (vakava).** Riihimäen viranhaltijapäätöslistassa ensimmäinen solu jää sulkematta: `<td class="data" >110 /2026 <br>16.12.2026 <td class="data" >Rehtori…</td>`. Lauseke `<td[^>]*>(.*?)</td>` löytää siksi vain yhden solun, ja ehto `len(tds) < 2` hylkää kaikki rivit. Hyvinkään sivulla solut suljetaan, joten siellä komento toimii. *Korjaus:* `viranhaltijapaatokset()`-funktiossa solut kannattaa erottaa `<td`-alun perusteella, esim. `re.findall(r"(?is)<td[^>]*>(.*?)(?=<td|</tr>|$)", rivi)` tai `re.split(r"(?i)<td[^>]*>", rivi)[1:]`, ja lopusta pitää poistaa `</td>`. Sama kannattaa tehdä `kokoukset()`- ja `pykalat()`-funktioissa varmuuden vuoksi.

**V2. KTwebin toimielimet tulevat listaan kahdesti.** Sivulla on kaksi valintalistaa. *Korjaus:* rivit pitää poistaa toistamiseen järjestyksen säilyttäen, esim. `dict.fromkeys(...)`.

**V3. `hae_ktweb.teksti()` hyväksyy virhesivun.** Väärällä docid:llä KTweb palauttaa sivun "ISAPI File Transfer – Tiedosto ei ole saatavilla – File is not available". Skripti tulostaa sen koodilla 0, eikä `hae_lahteet`/`tarkista_luvut` merkitse lähdettä LUKEMATTA. Sama koskee `doctype=3`-osoitetta vain osittain, koska PDF-tarkistus `on_pdf()` hylkää virhesivun. *Korjaus:* funktion pitää palauttaa `None`, jos tekstissä on "Tiedosto ei ole saatavilla" tai "File is not available" tai jos teksti on hyvin lyhyt.

**V4. CloudNC:n nollalevyiset välilyönnit (U+200B) aiheuttavat lukutarkistukseen vääriä hälytyksiä.** CloudNC lisää U+200B:n yhdysmerkkien ja pilkkujen perään: `186-​401-​0011-​0146`, `2025-​2026` ja `YT-​menettelylle`. `normalisoi()` ei poista merkkiä, joten jos jutun ainoa lähde on pöytäkirja-PDF, merkkijonot "186-401-0011-0146" ja "2025-2026" eivät löydy lähteestä. Tämä on tarkistettu ajamalla `normalisoi` tallennetulle tekstille. Pykälän HTML-sivulla merkkejä on vähemmän, ja tässä testissä kiinteistötunnus löytyi sieltä. *Korjaus:* merkit `​`, `‌`, `‍`, `﻿` ja `­` pitää poistaa `verkko.html_tekstiksi()`- ja `verkko.pdf_tekstiksi()`-funktioissa tai `tarkista_luvut.normalisoi()`-funktiossa.

**V5. Järvenpään pöytäkirja-PDF:ssä on neljä korvausmerkkiä (U+FFFD).** Merkit ovat lainausten lopussa (`…on päätetty.�?`). pdftotext ei osaa purkaa PDF:n lainausmerkkiä. Tällä ei ole vaikutusta lukuihin. *Korjaus (valinnainen):* korvausmerkit kannattaa poistaa tai korvata merkillä ", tai PDF-lähde voi kokeilla ensin pypdf:ää.

**V6. KTwebin listasivut puretaan latin-1:nä, vaikka ne ovat windows-1252:ta (piilevä).** Sivujen otsakkeessa on `content-type: text/html` ilman merkistöä, ja sivulla on `<meta charset="windows-1252">`. `pura()` kokeilee UTF-8:aa ja käyttää sitten latin-1:tä, jolloin "–" muuttuu ohjausmerkiksi U+0096. Riihimäen viranhaltijapäätösten listassa on kolme tällaista otsikkoa (esim. "työ ja loma-ajat 1.6.2027 – 31.5.2028"). Ne tulevat näkyviin heti, kun V1 on korjattu. Pykälien tekstit ovat UTF-16:ta, joten virhe ei koske niitä. *Korjaus:* `verkko.pura()`-funktion varamerkistöksi pitää vaihtaa `cp1252` (`errors="replace"`), tai merkistö pitää lukea `<meta charset>`-tagista.

**V7. (Ennestään ollut, Dynasty) `hae_pykala.hae()` palauttaa epäonnistuessaan tyhjän merkkijonon eikä `None`-arvoa.** Siksi Dynasty-lähdettä ei koskaan merkitä LUKEMATTA. Lisäksi Mäntsälän sivun otsakkeessa on yhdeksän korvausmerkkiä ("M�nts�l�n kunta"), koska sivulla on sekaisin latin-1:tä ja UTF-8:aa. Varsinainen pykäläteksti on kunnossa. *Korjaus:* `hae_lahteet`-skriptin pitää käsitellä tyhjä tai hyvin lyhyt teksti `None`-arvona.

## Muut huomiot ja ehdotukset

- **E1.** `hae_cloudnc.py teksti` hakee saman sivun kahdesti, ensin `teksti()`- ja sitten `liitteet()`-funktiolla. HTML:n voisi välittää liitteiden jäsentäjälle, jolloin pyyntöjä tarvitaan puolet vähemmän.
- **E2.** `hae_lahteet` ei pidä taukoa pyyntöjen välillä. Riihimäen HTML- ja PDF-pyynnöt lähtivät peräkkäin samalle palvelimelle. Lähteiden väliin kannattaa lisätä `time.sleep(1)`. `tarkista_luvut` hakee lähteet aina uudelleen, joten välimuisti tai tallennettu `hae_lahteet`-tuloste vähentäisi kuormaa.
- **E3.** CloudNC:n `vhp` ei tulosta päätöksen päivämäärää eikä viranhaltijaa, vain otsikon ja osoitteen. KTwebin `vhp` tulostaa ne. Tietojen tulostus tekisi järjestelmien tulosteista yhtenäisiä.
- **E4.** CloudNC:n kokousosoite `Kokous_<p><k><vvvv>` on monitulkintainen: `Kokous_1112026` voi tarkoittaa 1.11. tai 11.1. Osoitteet kannattaa aina ottaa `kokoukset`-listasta eikä muodostaa käsin. Tämä kannattaa mainita README:ssä.
- **E5.** Tyhjät listat, kuten Hyvinkään esityslistat, tulostuvat ilman ilmoitusta. Viesti "ei tuloksia" stderriin auttaisi erottamaan, onko lista oikeasti tyhjä vai epäonnistuiko jäsennys (vrt. V1).
- **E6.** `liitteet <host> <asia-id>` toimii pykälän docid:llä, koska KTwebissä liitesivun id on sama kuin pykälän docid. Tämä kannattaa mainita ohjeessa.
- Järvenpään § 332 on siirretty jatkokokoukseen 21.12.2026, joten siitä ei vielä ole päätöstä. Tieto on toimitukselle, ei skripteille.
