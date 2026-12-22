# Taxi TCO • website met 54 pagina’s

Deze versie is gebaseerd op juniorplmr/juniorplmr.github.io, commit fa7287b. De homepage blijft Taxi Oldenzaal op /. De oude route Oldenzaal naar Schiphol blijft op /taxi-oldenzaal-schiphol/. De andere bestaande URL’s blijven ook behouden.

## Bewerken via GitHub

Pak de GitHub-zip uit en plaats de inhoud aan de basis van de repository. Behoud de bestaande map .github met website.yml. De meegeleverde workflow is dezelfde. Maak voor publicatie een back-up. Upload geen Hostinger-bestanden in dezelfde repository. Oude JSON-bestanden in content/paginas worden niet meer ingelezen. Bewaar de drie bestanden voor reviews in content.

Open in paginas het HTML-bestand van de pagina, bijvoorbeeld taxi-oldenzaal.html of taxi-losser-schiphol.html. Bovenaan staan title, description, canonical en og-tags. Werk voor sociale media ook og:title, og:description en og:image bij. Zoek naar paginatitel voor de H1 en naar class="lead" voor de inleiding. De verwijzing in img src en de alt-tekst staan bij de afbeelding. Nieuwe foto's komen in assets. Wijzig bij een route data-pickup en data-dropoff alleen als de route verandert. Laat bestandsnamen staan voor behoud van URL’s. Menu en footer staan in elk bestand. Een aanpassing voor de hele website vereist daar zoeken en vervangen over meerdere pagina’s.

De GitHub-workflow bouwt de website met python build.py en publiceert dist vanaf de standaardbranch. De dynamische Google-reviews blijven centraal. De canonical-URL’s en sitemap gaan uit van https://taxitco.nl. Voor een ander domein gebruik je python build.py --origin https://voorbeeld.nl en pas je de workflow daarop aan.

## Hostinger

Pak de afzonderlijke Hostinger-zip uit in de webroot van het domein. Controleer eerst of daar een andere website staat en maak een back-up. index.html, assets en sitemap.xml staan direct in public_html. Iedere subpagina staat in de eigen map als index.html. Als je voortaan via GitHub bouwt, wijzig de bron in paginas en gebruik de nieuwe inhoud van dist voor de volgende upload. Losse edits op Hostinger worden bij een nieuwe upload overschreven.

## Boeking

Tarieven, kortingsgrenzen, voertuigfoto’s en formulierteksten staan in assets/booking-config.js. De korting is 15% vanaf 20 km, 25% vanaf 40 km, 35% vanaf 70 km en 50% vanaf 100 km. De bestaande berekening verdubbelt de basisprijs voor een retour. De formulierlogica staat in assets/booking.js.

Voor automatische adresaanvulling, afstanden, reistijden en bedragen is een werkende Google Maps-browsersleutel nodig. De GitHub-workflow gebruikt het bestaande geheim GOOGLE_MAPS_BROWSER_KEY indien ingesteld. Vul op Hostinger de instelling mapsKey in assets/booking-config.js in of bouw met de omgevingsvariabele. Beperk de browsersleutel tot de gebruikte domeinen en API’s. Zonder sleutel is een aanvraag mogelijk met de prijs op aanvraag. Verifieer na het instellen een echte route en controleer de reviewweergave. Een verzonden aanvraag vereist bevestiging van Taxi TCO.

## Controle

Alle 54 pagina’s hebben een eigen H1, titel, beschrijving, canonical en sitemapvermelding. De interne bestandslinks en ankers zijn gecontroleerd. De browsercontrole omvat de breedtes 320, 375, 768, 1024 en 1440 pixels, het mobiele menu en alle 22 routes tot het boekingsoverzicht met acht passagiers. De prijsformule is met 36 rekenvoorbeelden getest. Er zijn geen berichten verzonden. Externe diensten en live publicatie zijn niet getest.
