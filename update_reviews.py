"""Refresh the local copy from the public Google widget on the existing site."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from lxml import html

root = Path(__file__).resolve().parent
settings = json.loads((root / 'content/reviews-instellingen.json').read_text(encoding='utf-8'))
parser = argparse.ArgumentParser()
parser.add_argument('--html', type=Path, help='Use a local copy of the source HTML')
args = parser.parse_args()
if args.html:
    source = args.html.read_bytes()
else:
    request = Request(settings['bron_url'], headers={'User-Agent': 'TaxiTCO website review synchronisatie'})
    with urlopen(request, timeout=22) as response:
        source = response.read(5_000_000)

document = html.fromstring(source)

def with_class(node, name):
    return node.xpath('.//*[contains(concat(" ",normalize-space(@class)," "), $class)]',
                      **{'class': f' {name} '})

reviews = []
for card in with_class(document, 'ti-review-item'):
    if 'source-Google' not in card.get('class', '').split():
        continue
    stars = [star for star in with_class(card, 'ti-star') if urlsplit(star.get('src', '')).path.endswith('/star/f.svg')]
    names = with_class(card, 'ti-name')
    texts = with_class(card, 'ti-review-content')
    if len(stars) != 5 or not names or not texts:
        continue
    name = ' '.join(names[0].text_content().split())
    text = ' '.join(texts[0].text_content().split())
    if not name or not text:
        continue
    photo = next((img.get('src', '') for panel in with_class(card, 'ti-profile-img') for img in panel.iter('img')), '')
    if urlsplit(photo).scheme != 'https' or not (urlsplit(photo).hostname or '').endswith('.googleusercontent.com'):
        photo = ''
    try:
        date = datetime.fromtimestamp(int(card.get('data-time', 0)), timezone.utc).date().isoformat()
    except (ValueError, OverflowError, OSError):
        date = ''
    reviews.append(dict(name=name, text=text, photo=photo, date=date,
                        verified=bool(with_class(card, 'ti-verified-platform'))))

if not reviews:
    raise SystemExit('Geen Google-reviews aangetroffen. De eerder opgeslagen versie blijft beschikbaar.')
target = root / 'content/google-reviews.json'
target.write_text(json.dumps(reviews[:12], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'{min(len(reviews), 12)} Google-reviews bijgewerkt.')
