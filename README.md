# Taxi TCO

## Inhoud aanpassen

Alle 24 pagina's hebben een eigen JSON-bestand in `content/paginas/`. Open bijvoorbeeld:

- `taxi-oldenzaal.json` voor de homepage.
- `taxi-losser.json` voor Taxi Losser.
- `taxi-dusseldorf-airport.json` voor Düsseldorf Airport.
- `zakelijk-vervoer.json` voor zakelijk vervoer.

In elk bestand staan alle pagina-inhoud en instellingen bij elkaar:

| Veld | Waar staat het op de pagina? |
| --- | --- |
| `h1`, `h1_subtitle`, `hero_text` | Grote kop en tekst in de eerste blauwe sectie |
| `dienstkaarten` | Koppen, teksten, afbeeldingen en knoppen van de vier diensten (plaatspagina's) |
| `headline`, `intro`, `image` | Introductiekop, tekst en foto onder de diensten of de eerste sectie |
| `checklists` | Twee blokken met ritinformatie |
| `body`, `extra` | Inhoud van de tekstblokken en uitklapbare secties |
| `faq` | Veelgestelde vragen en antwoorden |
| `ride_cta`, `contact` | Koppen en teksten van de oproepen om een rit aan te vragen |
| `seo_title`, `seo_description` | SEO-titel en metabeschrijving |
| `alt_tekst` | Alternatieve teksten voor afbeeldingen |
| `kortingen` | Kortingsgrenzen en percentages voor deze pagina |

Pas de gewenste tekst tussen de dubbele aanhalingstekens aan. Laat de JSON-structuur, komma's en veldnamen staan. Afbeeldingen horen in `assets/`. Verwijs naar de bestandsnaam in `image` of de betreffende dienstkaart. De velden `slug`, `kind` en `volgorde` bepalen de URL, het paginatype en de menuvolgorde.

De gedeelde navigatie, footer en vormgeving komen uit `build.py` en `assets/site.css`. De algemene boekingsmodule staat in `assets/booking.js` en `assets/booking-config.js`. De reviews worden rechtstreeks vanuit Google geladen.

## Bewerken op GitHub

1. Open je repository en ga naar **Code → content → paginas**.
2. Open het JSON-bestand van de pagina die je wilt aanpassen en klik op het potlood.
3. Pas de tekst of instellingen aan en klik op **Commit changes**. De website wordt automatisch opnieuw gebouwd en gepubliceerd. Volg de status op **Actions**.

Voor een nieuwe installatie moeten `build.py`, `content`, `assets` en `.github/workflows/website.yml` in de hoofdmap van de repository staan. Selecteer in **Settings → Pages** bij **Source** de optie **GitHub Actions**. Ga naar **Actions → Website publiceren → Run workflow** voor de eerste publicatie.

Bij `kortingen` is `vanaf_km` de afstandsgrens en `korting_pct` het percentage. Vanaf die afstand kan de korting worden toegepast. Als meerdere regels passen, gebruikt het formulier het hoogste passende percentage. Gebruik `"kortingen": []` voor een pagina zonder korting. Wijzigingen gelden per pagina.

## Lokaal bouwen en uploaden naar Hostinger

Draai `python3 build.py`. Plaats de inhoud van `dist/` op static hosting. Het buildscript gebruikt taxitco.nl voor canonieke URLs en de sitemap. Gebruik zo nodig `python3 build.py --origin https://voorbeeld.nl` voor een ander hoofddomein. Canonieke URLs van de uiteindelijke site moeten overeenkomen met de gekozen URL-structuur. Voor een overstap vanaf WordPress zijn redirects voor gewijzigde URLs nodig.

## Boekingen

Het bestaande formulier is omgezet van een WordPress-shortcode naar browsercode. Het ondersteunt enkele reizen, retouren, tussenstops, voertuigselectie, contactgegevens, samenvatting, WhatsApp, delen en e-mail via de eigen mailapp.

Voor Google Maps-adressuggesties, routekaart en geautomatiseerde prijsindicatie vult u een openbare browsersleutel in bij `mapsKey` in `assets/booking-config.js`. Sta het betreffende domein toe in Google Cloud en activeer de Maps JavaScript, Places en Directions-diensten voor de gebruikte code. De sleutel uit de bijlage is niet overgenomen. Zonder Maps blijft het formulier bruikbaar en staat de prijs op aanvraag. Controleer vóór ingebruikname de kilometertarieven en kortingen. De kortingen zijn overgenomen uit de tariefconfiguratie in de bijlage.


## Google-reviews

De Place ID van Taxi TCO Oldenzaal staat bij `google_place_id` in `content/reviews-instellingen.json`. De homepage toont Google-reviews rechtstreeks via Maps JavaScript API en Places API (New). Deze API levert een selectie van reviews en het totale aantal recensies. Het Google Maps-logo opent de volledige reviewlijst.

Ga in GitHub naar **Settings → Secrets and variables → Actions → New repository secret** en voeg `GOOGLE_MAPS_BROWSER_KEY` toe met de waarde van de Google Maps-browsersleutel. Sta Maps JavaScript API, Places API (New) en de andere API's voor het boekingsformulier toe bij de sleutelbeperkingen. Beperk de sleutel tot de website-adressen waar het formulier en de reviews verschijnen. Start daarna **Actions → Website publiceren → Run workflow**. De sleutel staat in de gebouwde website en is zichtbaar voor de browser. Voor lokaal bouwen of Hostinger kan dezelfde omgevingsvariabele worden meegegeven aan `python3 build.py`, of kan de bestaande instelling `mapsKey` in `assets/booking-config.js` worden gebruikt.

Bij een ontbrekende sleutel of als de browser de reviews niet kan ophalen, toont de homepage de eerder opgeslagen reviews met de knop naar Google Maps.

Zolang `GOOGLE_MAPS_BROWSER_KEY` in GitHub niet is ingesteld, probeert de workflow de opgeslagen set te verversen via de openbare Google-widget op de bestaande site.
