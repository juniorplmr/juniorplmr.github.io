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

if output.exists():
    shutil.rmtree(output)
output.mkdir()
shutil.copytree(root/'assets', output/'assets')
browser_key = os.environ.get('GOOGLE_MAPS_BROWSER_KEY', '').strip()
if browser_key:
    config_path = output / 'assets/booking-config.js'
    config = config_path.read_text(encoding='utf-8')
    config_path.write_text(config + '\nwindow.TCOBooking.mapsKey = ' + json.dumps(browser_key) + ';\n', encoding='utf-8')
urls = ''
for file in sorted((root / 'paginas').glob('*.html')):
    slug = '' if file.stem == 'taxi-oldenzaal' else file.stem
    url = origin + '/' + (slug + '/' if slug else '')
    html = file.read_text(encoding="utf-8").replace('https://taxitco.nl/',origin+'/')
    html = html.replace('<!-- Google-reviews -->', reviews_section() if not slug else '')
    folder = output / slug
    folder.mkdir(exist_ok=True)
    (folder / 'index.html').write_text(html,encoding="utf-8")
    urls += '<url><loc>'+xml_escape(url)+'</loc></url>'
(output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>')
(output/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+origin+'/sitemap.xml\n')

# Keep existing bookmarks working on GitHub Pages and Hostinger.
legacy = output / 'luchthavenvervoer-oldenzaal'
legacy.mkdir()
(legacy / 'index.html').write_text(f'''<!doctype html>
<html lang="nl"><head><meta charset="utf-8">
<title>Luchthavenvervoer | Taxi TCO</title>
<link rel="canonical" href="{escape(origin)}/luchthavenvervoer/">
<meta http-equiv="refresh" content="0;url=/luchthavenvervoer/">
</head><body><a href="/luchthavenvervoer/">Luchthavenvervoer</a></body></html>''', encoding='utf-8')
(output / '.htaccess').write_text('RedirectMatch 301 ^/luchthavenvervoer-oldenzaal(?:/index[.]html|/)?$ /luchthavenvervoer/\n', encoding='utf-8')
