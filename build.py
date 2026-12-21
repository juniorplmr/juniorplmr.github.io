"""Build static HTML from the editable Dutch content files."""
from html import escape
from pathlib import Path
import argparse
import json
import os
import re
import shutil
from xml.sax.saxutils import escape as xml_escape

root = Path(__file__).resolve().parent
output = root / 'dist'
parser = argparse.ArgumentParser()
parser.add_argument('--origin', default='https://taxitco.nl', help='Canonical production origin')
args = parser.parse_args()
origin = args.origin.rstrip('/')
phone = '06 450 450 25'
email = 'info@taxitco.nl'
wa = 'https://wa.me/31645045025'
tel = 'tel:+31645045025'

def load(name):
    return [line.split('|') for line in (root / 'content' / (name + '.txt')).read_text().splitlines() if line.strip()]

towns = []
for slug, name, headline, intro, square, station, sight, one, two, three, nearby in load('plaatsen'):
    towns.append(dict(slug=slug, name=name, h1='Taxi ' + name, headline=headline,
        intro=intro, image='oldenzaal.webp' if not slug else 'taxi.webp', kind='place',
        square=square, station=station, sight=sight, local=[one,two,three], nearby=nearby.split(',')))

airports = []
for slug, name, code, city, terminal, intro, local, nearby in load('airports'):
    airports.append(dict(slug=slug, name=name, h1='Taxi ' + name, headline='Uw luchthavenrit naar ' + code,
        intro=intro, image='airport.webp', kind='airport', code=code, city=city,
        terminal=terminal, local=local, nearby=nearby.split(',')))

services = []
for slug, name, headline, intro, image, h1, p1, h2, p2, h3, p3 in load('diensten'):
    services.append(dict(slug=slug,name=name,h1=name,headline=headline,intro=intro,
        image=image,kind='service',local=[(h1,p1),(h2,p2),(h3,p3)],nearby=['Oldenzaal','De Lutte','Hengelo']))

extra_sections = {slug: (heading, paragraph) for slug, heading, paragraph in load('verdieping')}
service_sections = {}
for slug, heading, paragraph in load('verdieping-diensten'):
    service_sections.setdefault(slug, []).append((heading, paragraph))
pages = towns + airports + services
lookup = {p['name']:p for p in pages}
overrides = {}
overrides_path = root / 'content' / 'pagina-instellingen.json'
if overrides_path.exists():
    overrides = json.loads(overrides_path.read_text())
for p in pages:
    key = p['slug'] or 'home'
    p.update(overrides.get(key, {}))
    for rule in p.get('kortingen', []):
        km, percentage = rule['vanaf_km'], rule['korting_pct']
        if (type(km) not in (int, float) or not 0 <= km < 1_000_000
                or type(percentage) not in (int, float) or not 0 <= percentage <= 100):
            raise ValueError(f'Ongeldige korting voor {key}. Controleer vanaf_km en korting_pct.')

def path(page):
    return '/' + (page['slug'] + '/' if page['slug'] else '')

def link(page, current=None):
    active = ' aria-current="page"' if page is current else ''
    return f'<a href="{path(page)}"{active}>{escape(page["name"])}</a>'

def menu(label, options, current):
    return f'<details><summary>{label}</summary><div class="nav-menu">{"".join(link(p,current) for p in options)}</div></details>'

def section(title, *paragraphs):
    return '<section class="info-card"><h3>' + escape(title) + '</h3>' + ''.join('<p>' + escape(p) + '</p>' for p in paragraphs) + '</section>'

def checklist(title, items):
    rows = ''.join(
        f'<li><strong>{escape(label)}</strong><span>{escape(value)}</span></li>'
        for label, value in items
    )
    return f'<section class="ride-checklist"><h3>{escape(title)}</h3><ul>{rows}</ul></section>'

def ride_guide(page):
    name = page['name']
    local = page['local']
    kind = page['kind']
    if kind == 'airport':
        code = page['code']
        first = ('Heen naar ' + code, [
            ('Ophaaladres', 'Straat, huisnummer en eventuele tussenstops'),
            ('Vertrekhal', f'{name} · {code}'),
            ('Timing', 'Gewenste aankomsttijd bij de vertrekhal'),
        ])
        second = ('Terug vanaf ' + code, [
            ('Vlucht', 'Vluchtnummer en geplande landingstijd'),
            ('Ophaalpunt', 'Spreek na het ophalen van uw bagage een uitgang af'),
            ('Naar huis', 'Geef het afleveradres en eventuele extra stops door'),
        ])
        advice = [('Samen naar de luchthaven', 'Reist u op verschillende vluchten? Plan de heenrit rond de vroegste benodigde aankomsttijd.'),
                  ('Extra bagage', 'Meld grote koffers, sportbagage of een kinderwagen vooraf, zodat we de ruimte kunnen afstemmen.'),
                  (f'Ophalen bij {code}', local)]
    elif kind == 'place':
        first = ('Waar wilt u naartoe?', [
            ('Centrum', page['square']), ('Trein', page['station']), ('Uitstapje', page['sight']),
        ])
        second = (f'Taxi aanvragen in {name}', [
            ('Adressen', 'Geef het ophaal- en afleveradres door'),
            ('Planning', 'Kies datum, tijd en eventueel een retour'),
            ('Gezelschap', 'Vermeld het aantal reizigers en extra bagage'),
        ])
        advice = list(zip(('Ophaalpunt in ' + name, 'Op pad in de omgeving', 'Uw rit verder plannen'), local))
    else:
        first = ('Uw rit voorbereiden', [
            ('Vertrek', 'Ophaaladres en gewenste vertrektijd'),
            ('Aankomst', 'Bestemming en zo nodig de juiste ingang'),
            ('Reizigers', 'Aantal personen en ruimte voor bagage of hulpmiddelen'),
        ])
        second = ('Ook vervoer terug?', [
            ('Enkele rit', 'Kies één traject met een eigen ophaaltijd'),
            ('Retour', 'Geef beide datums en tijden op'),
            ('Wijzigingen', 'Neem contact op zodra uw planning verandert'),
        ])
        advice = local

    if page.get('body'):
        tips = ''.join(section(row['heading'], *row['paragraphs']) for row in page['body'])
    else:
        tips = ''.join(section(heading, paragraph) for heading, paragraph in advice)
    more = ([extra_sections[page['slug']]] if page['slug'] in extra_sections else [])
    more += service_sections.get(page['slug'], [])
    extra = ''.join(
        f'<details><summary>{escape(heading)}</summary><p>{escape(paragraph)}</p></details>'
        for heading, paragraph in more
    )
    notes = f'<div class="guide-notes">{extra}</div>' if extra else ''
    return f'''<div class="ride-guide">{checklist(*first)}{checklist(*second)}</div>
<section class="guide-tips"><h2>Handig voor uw rit</h2><div class="info-grid">{tips}</div>{notes}</section>
<div class="ride-cta"><div><h3>Enkele rit of retour?</h3><p>Kies uw rittype en geef de gewenste reistijden door.</p></div>
<a class="button" href="#boeken">Plan uw taxi <span aria-hidden="true">→</span></a></div>'''

def questions(p):
    n = p['name']
    first = (
        (f'Waar stap ik in bij {p["code"]}?', f'Geef uw vluchtnummer, aankomstdatum en mobiele nummer door bij het aanvragen van de terugrit. Na de landing en het ophalen van uw bagage spreekt u met Taxi TCO een herkenbaar ophaalpunt bij de luchthaven af. Neem bij vertraging zo snel mogelijk contact op.')
        if p['kind'] == 'airport' else
        (f'Kan ik worden opgehaald bij {p["station"]}?', f'Ja, u kunt vervoer vanaf {p["station"]} aanvragen. Geef uw geplande treinaankomst, de uitgang, uw afleveradres en eventueel bagage door. De beschikbaarheid en ophaaltijd worden vooraf bevestigd.')
        if p['kind'] == 'place' else
        (f'Hoe vraag ik {n.lower()} aan?', 'Gebruik het formulier bovenaan of bel ons om de route, ophaaltijd en eventuele bijzonderheden af te stemmen.'))
    return [
        first,
        ('Kan ik meerdere adressen doorgeven?', 'Ja. Voeg de ophaal- en afleveradressen in de gewenste volgorde als tussenstops toe. Zo worden de extra afstand en reistijd meegenomen in de prijsindicatie.'),
        ('Wanneer staat mijn taxi vast?', 'Na het versturen van uw aanvraag controleert Taxi TCO de beschikbaarheid. Pas zodra u een bevestiging van Taxi TCO ontvangt met de gemaakte afspraken, staat uw rit vast.'),
        ('Kan ik een taxibus aanvragen?', 'Ja. Voor één tot vier personen kunt u een auto aanvragen en voor vijf tot acht personen een taxibus. Geef het aantal koffers of de afmetingen van grote bagagestukken vooraf door.'),
        ('Hoe bespreek ik een rit op korte termijn?', f'Bel {phone} voor de actuele beschikbaarheid. Houd uw volledige ophaaladres, bestemming, gewenste tijd en aantal reizigers bij de hand. Wanneer een chauffeur eerst naar een andere plaats moet rijden, kan dit extra aanrijtijd betekenen.'),
        ('Hoe wordt de ritprijs berekend?', 'Vul bovenaan uw ophaaladres, bestemming en eventuele tussenstops in en selecteer het voertuig. Het formulier geeft een prijsindicatie op basis van de afstand, reistijd en eventuele korting. Neem bij bijzondere ritten contact op voor een prijsafspraak.'),
    ]

wa_svg = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.7 14.9L2 22l5.3-1.3A10 10 0 1 0 12 2Zm0 18.1a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3.1.8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.1Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.3-.1-.5-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1-1.5-.7-2.5-1.3-3.4-2.9-.3-.5.3-.5.7-1.5.1-.2 0-.4 0-.5l-.8-1.8c-.2-.5-.4-.5-.6-.5h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.1s.9 2.4 1 2.6c.1.2 1.8 2.7 4.3 3.8 1.6.7 2.2.7 3 .6.5-.1 1.5-.7 1.7-1.3.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3Z"/></svg>'

review_settings = json.loads((root / 'content/reviews-instellingen.json').read_text(encoding='utf-8'))
google_reviews = json.loads((root / 'content/google-reviews.json').read_text(encoding='utf-8'))

def reviews_section():
    profile = escape(review_settings['google_profiel_url'])
    place_id = review_settings.get('google_place_id', '').strip()
    widget_id = review_settings['trustindex_widget_id']
    if widget_id and not place_id:
        if not re.fullmatch(r'[A-Za-z0-9_-]+', widget_id):
            raise ValueError('Gebruik alleen de widget-ID uit de Trustindex-insluitcode.')
        return f'''<section class="block reviews-section" aria-label="Google-reviews"><div class="wrap">
<script async src="https://cdn.trustindex.io/loader.js?{widget_id}"></script></div></section>'''

    summary = json.loads((root / 'content/google-review-overzicht.json').read_text(encoding='utf-8'))
    label = escape(summary.get('label') or 'Google-reviews')
    count = summary.get('aantal')
    count_text = escape(count) + ' recensies' if count else ''
    count_hidden = '' if count else ' hidden'
    star = '<img src="https://cdn.trustindex.io/assets/platform/Google/star/f.svg" alt="" width="17" height="17" loading="lazy">'
    stars = star * 5
    google = 'https://cdn.trustindex.io/assets/platform/Google'
    cards = []
    for review in google_reviews:
        name, text, date = (escape(review[k]) for k in ('name', 'text', 'date'))
        initial = escape(review['name'][:1].upper())
        avatar = f'<span class="review-avatar" aria-hidden="true">{initial}</span>'
        verified = '<span class="review-verified" aria-label="Geverifieerd volgens de bron">✓</span>' if review['verified'] else ''
        time = f'<time datetime="{date}">{date}</time>' if date else ''
        body = f'<p>{text}</p>'
        if len(review['text']) > 180:
            body = f'<p class="review-excerpt">{text}</p><details><summary>Lees verder</summary><p>{text}</p></details>'
        cards.append(f'''<article class="review-card">
<header>{avatar}<div><strong>{name}</strong>{time}</div><img class="review-google" src="{google}/icon.svg" alt="Google" width="17" height="17" loading="lazy"></header>
<div class="review-rating"><span class="review-stars" role="img" aria-label="5 van 5 sterren">{stars}</span>{verified}</div>{body}</article>''')
    return f'''<section class="reviews-section" aria-labelledby="reviews-heading" data-google-place-id="{escape(place_id)}"><div class="wrap">
<div class="review-summary"><h2 id="reviews-heading">{label}</h2><div class="review-stars" aria-hidden="true">{stars}</div>
<p class="review-count"{count_hidden}>Gebaseerd op <strong>{count_text}</strong></p>
<a class="review-source" href="{profile}" aria-label="Bekijk alle reviews op Google Maps"><img src="{google}/logo.svg" alt="Google" width="100" height="33" loading="lazy"></a>
<p class="review-attributions" hidden></p></div>
<div class="review-carousel"><div class="review-track" tabindex="0" aria-label="Google-reviews">{''.join(cards)}</div>
<div class="review-controls" hidden><button type="button" data-review-step="-1" aria-label="Vorige review"></button><button type="button" data-review-step="1" aria-label="Volgende review"></button></div></div>
<div class="review-progress" aria-hidden="true" hidden><span></span></div>
<script defer src="/assets/reviews.js?v=2"></script></div></section>'''

def render(p):
    n = p['name']
    title = p.get('seo_title', p['h1'] + ' | Taxi TCO')
    description = p.get('seo_description', p['intro'])
    canonical = origin + path(p)
    hero = '/assets/' + p['image']
    guide = ride_guide(p)
    alt = p.get('alt_tekst', {})
    booking_settings = escape(json.dumps({
        'kortingen': p.get('kortingen', []),
        'altAuto': alt.get('auto', 'Mercedes E-Klasse'),
        'altBus': alt.get('bus', 'Mercedes taxibus'),
    }, ensure_ascii=False))
    reviews = reviews_section() if not p['slug'] else ''
    faq = ''.join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q,a in questions(p))
    related = [lookup[k] for k in p['nearby'] if k in lookup and k != n]
    related += [page for page in services if page is not p]
    side = ''.join(link(x,p) for x in related)
    offerings = [
        ('#boeken', 'taxi.webp', 'personenvervoer', 'Personenvervoer', 'Van huis naar uw afspraak, een avond uit of het station.', 'Vraag een rit aan'),
        (path(services[0]), services[0]['image'], 'luchthavenvervoer', 'Luchthavenvervoer', 'Van uw voordeur naar de vertrekhal in Nederland of Duitsland.', 'Bekijk luchthavens'),
        (path(services[1]), services[1]['image'], 'zakelijk_vervoer', 'Zakelijk vervoer', 'Plan vervoer voor medewerkers, klanten en zakelijke gasten.', 'Bekijk zakelijk vervoer'),
        (path(services[2]), services[2]['image'], 'zorgvervoer', 'Zorgvervoer', 'Bespreek vervoer naar uw afspraak en eventuele hulp bij het instappen.', 'Bekijk zorgvervoer'),
    ]
    service_copy = p.get('dienst_teksten', {})
    service_cards = ''.join(
        f'<a class="card" href="{href}"><img src="/assets/{escape(photo)}" alt="{escape(alt.get(key, ''))}" loading="lazy" width="400" height="240"><div><h3>{heading}</h3><p>{escape(service_copy.get(key, description))}</p><b>{action} <span aria-hidden="true">→</span></b></div></a>'
        for href, photo, key, heading, description, action in offerings)
    schema = {'@context':'https://schema.org','@type':'TaxiService','name':'Taxi TCO',
              'url':canonical,'areaServed':n if p['kind']=='place' else 'Twente',
              'provider':{'@type':'LocalBusiness','name':'Taxi TCO','url':origin,
                          'telephone':'+31645045025','email':email,'image':origin+'/assets/oldenzaal.webp'}}
    is_home = not p['slug']
    name_markup = escape(p['h1'])
    if is_home:
        name_markup += ' <span>en omstreken</span>'
    airports_list = ''.join(link(x,p) for x in airports)
    towns_list = ''.join(link(x,p) for x in towns)
    pickup = f'Adres in {n}' if p['kind']=='place' else 'Straat, huisnummer en plaats'
    destination = p.get('terminal','Straat, huisnummer en plaats')
    cards = f'''<section class="block services" id="taxidiensten"><div class="wrap">
<div class="section-heading"><p class="eyebrow">Onze taxidiensten</p><h2>Een taxi voor iedere rit</h2></div>
<div class="cards">{service_cards}</div></div></section>''' if p['kind'] == 'place' else ''
    nav_links = f'''<a class="nav-home" href="/">Home</a>{menu('Plaatsen',towns,p)}{menu('Luchthavens',[services[0]]+airports,p)}{menu('Taxidiensten',services,p)}
<a class="nav-contact" href="#contact">Contact</a><a class="button nav-book" href="#boeken">Reserveer uw taxi <span aria-hidden="true">→</span></a>'''
    contact_panel = f'''<section class="contact-panel" id="contact"><div class="wrap contact-inner">
<div><h2>Direct een rit bespreken?</h2><p>Geef uw ophaaladres, bestemming en gewenste tijd door.</p></div>
<div class="contact-actions"><a class="button button-light" href="{wa}">Stuur een WhatsApp</a><a class="button button-outline" href="{tel}">Bel {phone}</a></div>
</div></section>'''
    return f'''<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{escape(canonical)}"><meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{escape(origin+hero)}"><meta property="og:url" content="{escape(canonical)}">
<link rel="icon" href="/assets/logo.png"><link rel="stylesheet" href="/assets/booking.css"><link rel="stylesheet" href="/assets/site.css?v=3">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace('<',chr(92)+'u003c')}</script>
<script defer src="/assets/mobile-nav.js"></script>
<script defer src="/assets/booking-config.js"></script><script defer src="/assets/booking.js"></script>
</head><body><a class="skip button" href="#inhoud">Direct naar de inhoud</a>
<div class="bar"><div class="wrap"><span>Taxi in Twente en over de grens</span><div class="bar-links"><a href="mailto:{email}">{email}</a><a href="{tel}">{phone}</a></div></div></div>
<header class="top"><nav class="wrap nav" aria-label="Hoofdnavigatie">
<a class="logo" href="/" aria-label="Taxi TCO, home"><img src="/assets/logo.png" alt="{escape(alt.get('logo', 'Taxi TCO'))}" width="104" height="51"></a>
<div class="desktop-nav">{nav_links}</div>
<details class="mobile-nav"><summary><span class="menu-symbol" aria-hidden="true"></span><span class="sr-only">Menu</span></summary>
<div class="mobile-nav-panel">{nav_links}</div></details></nav></header>
<main id="inhoud"><section class="hero {'hero-home' if is_home else 'hero-detail'}" aria-labelledby="paginatitel">
<div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">Taxi TCO</p><h1 id="paginatitel" class="hero-title">{name_markup}</h1>
<p class="lead">{escape(p.get('hero_text', p['intro']))}</p>
<div class="hero-actions"><a class="button button-light" href="#boeken">Reserveer uw taxi <span aria-hidden="true">→</span></a><a class="button button-outline" href="{tel}">Bel {phone}</a></div>
<ul class="hero-points"><li>Van deur tot deur</li><li>Ook voor groepen</li></ul>
</div>
<div class="booking-shell" id="boeken"><div id="taxi-booking" data-settings="{booking_settings}" data-pickup="{escape(pickup)}" data-dropoff="{escape(destination)}"></div>
<noscript><a class="button button-light" href="{wa}">Vraag uw rit aan via WhatsApp</a></noscript></div></div></section>
{cards}<article class="article block"><div class="wrap">
<header class="article-intro"><div><h2>{escape(p['headline'])}</h2><p>{escape(p['intro'])}</p></div>
<img src="{hero}" alt="{escape(alt.get('paginafoto', ''))}" width="470" height="210" loading="lazy"></header>
{guide}
<div class="article-end">
<section class="faq-panel"><h2>Veelgestelde vragen</h2><div class="faq">{faq}</div><a class="button" href="#boeken">Vraag uw taxi aan ↗</a></section>
<aside class="side"><h2>Bekijk ook</h2>{side}<a href="{wa}">Stuur ons een WhatsApp</a></aside>
</div></div></article>
{reviews}<section class="block directory-section" id="bestemmingen"><div class="wrap directory"><div><h3>Taxi in Twente en over de grens</h3><div class="pills">{towns_list}</div></div>
<div><h3>Luchthavens</h3><div class="pills">{airports_list}</div></div></div></section>{contact_panel}</main>
<footer class="site-footer"><div class="wrap footer-grid">
<div class="footer-brand"><a class="footer-wordmark" href="/" aria-label="Taxi TCO, home">Taxi<span>TCO</span></a><p>Taxi TCO verzorgt comfortabel en persoonlijk taxivervoer vanuit Oldenzaal naar bestemmingen in Twente, Nederland en daarbuiten.</p></div>
<nav aria-label="Menu in de footer"><h2>Menu</h2><a href="/">Home</a><a href="/#taxidiensten">Taxidiensten</a><a href="#boeken">Taxi reserveren</a><a href="#contact">Contact</a></nav>
<nav aria-label="Pagina’s in de footer"><h2>Pagina’s</h2><a href="#bestemmingen">Alle plaatsen en luchthavens</a>{''.join(link(page,p) for page in services)}</nav>
<div class="footer-contact"><h2>Contact</h2><a href="{tel}">{phone}</a><a href="mailto:{email}">{email}</a><a href="{wa}">Stuur een WhatsApp</a></div>
</div><div class="wrap footer-bottom">© Taxi TCO <a href="#inhoud">Naar boven ↑</a></div></footer>
<a class="whatsapp" href="{wa}" aria-label="WhatsApp Taxi TCO">{wa_svg}</a></body></html>'''

if output.exists():
    shutil.rmtree(output)
output.mkdir()
shutil.copytree(root/'assets', output/'assets')
browser_key = os.environ.get('GOOGLE_MAPS_BROWSER_KEY', '').strip()
if browser_key:
    config_path = output / 'assets/booking-config.js'
    config = config_path.read_text(encoding='utf-8')
    config_path.write_text(config + '\nwindow.TCOBooking.mapsKey = ' + json.dumps(browser_key) + ';\n', encoding='utf-8')
for page in pages:
    directory = output/page['slug']
    directory.mkdir(exist_ok=True)
    (directory/'index.html').write_text(render(page), encoding='utf-8')
urls = ''.join('<url><loc>'+xml_escape(origin+path(p))+'</loc></url>' for p in pages)
(output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>')
(output/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+origin+'/sitemap.xml\n')
print(f'{len(pages)} pages built.')
