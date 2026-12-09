# Taxi TCO

## Inhoud aanpassen

- Plaatsen en homepage staan in `content/plaatsen.txt`.
- Luchthavens staan in `content/airports.txt`.
- Diensten staan in `content/diensten.txt`.
- Extra lokale en dienstteksten staan in de bestanden die beginnen met `verdieping`.
- In de tekstbestanden staat één pagina per regel. Het teken `|` scheidt de velden.
- Open `content/pagina-instellingen.json` voor de SEO-titel, metabeschrijving, alt-teksten en kortingen per pagina. Boven iedere set instellingen staat de URL-slug. Voor de homepage is dat `home`.
- Plaats nieuwe afbeeldingen in `assets/` en verwijs naar de bestandsnaam in `image`.
- Websiteopmaak staat in `assets/site.css`. Het ritformulier staat in `assets/booking.js` en de bijbehorende instellingen in `assets/booking-config.js`.

Bijvoorbeeld:

```json
{
  "taxi-losser": {
    "seo_title": "Taxi Losser | Rit aanvragen",
    "seo_description": "Plan uw taxi van en naar Losser. Vraag vervoer naar uw afspraak, station of luchthaven aan.",
    "image": "taxi.webp",
    "alt_tekst": {"paginafoto": "Taxibord op het dak van een taxi"},
    "kortingen": [{"vanaf_km": 30, "korting_pct": 20}],
    "hero_text": "Vraag uw rit vanuit Losser aan.",
    "body": [
      {"heading": "Taxi in Losser", "paragraphs": ["Uw eigen tekst."]}
    ]
  }
}
```

## Bewerken op GitHub

1. Leg de bestanden uit de ZIP in de hoofdmap van je repository. In die map moeten `build.py`, `content`, `assets` en `.github/workflows/website.yml` staan. De map `.github` kan in je bestandsbeheer verborgen zijn.
2. Open op GitHub **Settings → Pages** en selecteer bij **Source** de optie **GitHub Actions**. Ga vervolgens naar **Actions → Website publiceren → Run workflow** voor de eerste publicatie.
3. Open **Code → content → pagina-instellingen.json** en klik op het potlood. Zoek de pagina, bijvoorbeeld `taxi-losser`. Pas de waarden aan en klik op **Commit changes**. Vanuit de standaardbranch bouwt en publiceert de workflow de pagina’s opnieuw. Volg de status op **Actions**.

`seo_title` is de SEO-titel en `seo_description` de metabeschrijving. Bij `alt_tekst` staat per afbeelding de alternatieve tekst. Staat een afbeelding alleen ter versiering op de pagina, dan mag de waarde leeg zijn.

Bij `kortingen` is `vanaf_km` de afstandsgrens en `korting_pct` het percentage. Vanaf die afstand kan de korting worden toegepast. Als meerdere regels passen, gebruikt het formulier het hoogste passende percentage. Gebruik `"kortingen": []` voor een pagina zonder korting. De startwaarden zijn overgenomen van de bestaande site. Wijzigingen gelden per pagina.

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
