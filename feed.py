"""Genera feeds/<tablero>.xml con los pines de pins.json cuya fecha ya ha llegado (los 30 más recientes).
Lo ejecuta GitHub Actions dos veces al día; Pinterest lee los feeds y publica los pines nuevos."""
import json, re, datetime, html, os
from email.utils import format_datetime
BASE = 'https://x-pablof-x.github.io/pencil-pals-pins/'
def landing(p):
    k = re.search(r'/img/(.+)-[a-z0-9]+\.jpg', p['Media URL']).group(1)
    return BASE + 'l/' + k + '.html'
ahora = datetime.datetime.now(datetime.timezone.utc)
pins = json.load(open('pins.json'))
slug = lambda b: re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-')
por = {}
for p in pins:
    t = datetime.datetime.fromisoformat(p['Publish date']).replace(tzinfo=datetime.timezone.utc)
    if t <= ahora: por.setdefault(p['Pinterest board'], []).append((t, p))
os.makedirs('feeds', exist_ok=True)
for b in sorted({p['Pinterest board'] for p in pins}):
    items = sorted(por.get(b, []), key=lambda x: x[0])[-30:][::-1]
    e = html.escape; xs = []
    for t, p in items:
        xs.append(f"""<item><title>{e(p['Title'])}</title><link>{e(landing(p))}</link>
<description>{e(p['Description'])}</description><guid isPermaLink="false">{e(p['Media URL'])}#{t:%Y%m%d%H}</guid>
<pubDate>{format_datetime(t)}</pubDate><enclosure url="{e(p['Media URL'])}" type="image/jpeg" length="0"/>
<media:content url="{e(p['Media URL'])}" medium="image" type="image/jpeg"/></item>""")
    open(f'feeds/{slug(b)}.xml', 'w').write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<title>{e(b)} - Pencil Pals Print Shop</title><link>https://x-pablof-x.github.io/pencil-pals-pins/</link>
<description>Printable coloring pages for kids ages 4-8</description><lastBuildDate>{format_datetime(ahora)}</lastBuildDate>
{chr(10).join(xs)}
</channel></rss>
""")
    print(b, len(items))
