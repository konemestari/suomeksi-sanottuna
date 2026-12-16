# Uusien kuntien aineistohaun testi – 16.12.2026

Ajettu ajastettuna tehtävänä pilviympäristössä (haara `testi/uudet-kunnat`).

## Tulos lyhyesti

**Yksikään palvelin ei auennut.** Ympäristön verkkoproxy hylkäsi kaikki yhteydet (CONNECT 403), myös vertailukohtana käytetyn Mäntsälän Dynasty-palvelimen. Kyse on tämän ajoympäristön verkkoasetuksista (sallittujen verkkotunnusten lista), ei kuntien palvelimista. Siksi hakutapoja (vaihe 3) ei voitu selvittää, eikä näytteitä tallennettu. Kiertoteitä ei kokeiltu ohjeen mukaisesti.

Pyyntöjä tehtiin yhteensä 5 (1 s tauot välissä).

## Yhteystesti

Komento: `curl -A "Mozilla/5.0" -sS -m 30 -L -o <tiedosto> -w "HTTP %{http_code} koko %{size_download}" <url>`

| Kunta | URL | HTTP | Koko | Virhe |
|---|---|---|---|---|
| Vertailu (Mäntsälä) | https://mantsalad10.oncloudos.com/cgi/DREQUEST.PHP?page=meeting_frames | 000 | 0 | curl: (56) CONNECT tunnel failed, response 403 |
| Kärkölä | https://karkola.oncloudos.com/cgi/DREQUEST.PHP?page=meeting_frames | 000 | 0 | curl: (56) CONNECT tunnel failed, response 403 |
| Riihimäki | https://kunta2.riihimaki.fi/ktwebscr/pk_tek_tweb.htm | 000 | 0 | curl: (56) CONNECT tunnel failed, response 403 |
| Hyvinkää | https://asianhallintavhp.hyvinkaa.fi/ktwebscr/pk_tek_tweb.htm | 000 | 0 | curl: (56) CONNECT tunnel failed, response 403 |
| Järvenpää | https://jarvenpaa.cloudnc.fi/ | 000 | 0 | curl: (56) CONNECT tunnel failed, response 403 |

Proxyn ilmoitus sellaisenaan:

```
[agent-proxy] While this command ran, 5 connections through the agent proxy failed:
- jarvenpaa.cloudnc.fi:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
- asianhallintavhp.hyvinkaa.fi:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
- kunta2.riihimaki.fi:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
- karkola.oncloudos.com:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
- mantsalad10.oncloudos.com:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
Allowed domains are set on claude.ai in a web browser: on a paid individual plan by the person, under Settings > Capabilities; on a Team or Enterprise plan by their admin, under Organization settings > Capabilities. On the Free plan, only package managers can be allowed.
```

## Kunnittain

### Kärkölä (Dynasty, karkola.oncloudos.com)
- Aukeaa: ei (proxy 403). Kokouslistaa, `?page=meeting&id=`, `tools/hae_pykala.py`-hakua, `/kokous/<id>.PDF`-latausta eikä `?page=official_frames`-sivua voitu testata.
- Ehdotus: oletettavasti sama kuin muissa Dynasty-kunnissa (README:n URL-mallit) – vahvistettava, kun yhteys sallitaan.

### Riihimäki (KTweb, kunta2.riihimaki.fi)
- Aukeaa: ei (proxy 403). Toimielin-/kokous-/pykälälistoja, PDF:iä, viranhaltijapäätöksiä ja merkistöä ei voitu selvittää.

### Hyvinkää (KTweb, asianhallintavhp.hyvinkaa.fi)
- Aukeaa: ei (proxy 403). Kuten Riihimäki.

### Järvenpää (CloudNC, jarvenpaa.cloudnc.fi)
- Aukeaa: ei (proxy 403). Etusivun rakennetta (HTML vai JS-sovellus), JSON-rajapintaa eikä esimerkki-PDF:n latautumista voitu testata.

## Jatko

Lisää ajoympäristön sallittuihin verkkotunnuksiin (claude.ai → Settings → Capabilities):
`*.oncloudos.com` (tai `karkola.oncloudos.com` ja `mantsalad10.oncloudos.com`), `kunta2.riihimaki.fi`, `asianhallintavhp.hyvinkaa.fi`, `jarvenpaa.cloudnc.fi` – ja aja testi uudelleen.

Huom: myös nykyisen Mäntsälän haun palvelin oli estetty tässä ajossa, joten sama asetus koskee todennäköisesti muitakin pilvessä ajettavia hakuja.
