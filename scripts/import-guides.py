"""One-time source import. Re-running requires --overwrite to protect editorial changes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse
import argparse
import hashlib
import json
import re
import requests
import yaml
from bs4 import BeautifulSoup
from markdownify import markdownify

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ['your-account', 'proactive-publication', 'upload-data']
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--overwrite', action='store_true')
args = parser.parse_args()
if any((ROOT / 'content/en/guide' / (slug + '.md')).exists() for slug in SOURCES) and not args.overwrite:
    raise SystemExit('Import would replace edited guides. Use --overwrite only after reviewing your changes.')

def fetch(url):
    response = requests.get(url, timeout=60)
    if response.status_code in (429, 500, 502, 503, 504):
        response = requests.get(url, params={'_demo_import': '20261202'}, timeout=60)
    response.raise_for_status()
    response.encoding = 'utf-8'
    return response

pages = []
for order, slug in enumerate(SOURCES, 1):
    en_url = 'https://open.canada.ca/en/registry-operations-guide/' + slug
    en = BeautifulSoup(fetch(en_url).text, 'html.parser')
    fr_url = urljoin(en_url, en.select_one('a[hreflang="fr"]')['href'])
    for lang, url, soup in [('en', en_url, en), ('fr', fr_url, BeautifulSoup(fetch(fr_url).text, 'html.parser'))]:
        body = soup.select_one('.field--name-body')
        if not body:
            raise ValueError(f'No body in {url}')
        # The old WET chapter tabs are replaced by the shared documentation sidebar.
        for tabs in body.select('ul.toc'):
            wrapper = tabs.find_parent('div', class_='brdr-bttm')
            (wrapper or tabs).decompose()
        pages.append(dict(lang=lang, url=url, soup=soup, body=body, slug=slug, order=order))
url_map = {p['url']: f"/{p['lang']}/guide/{p['slug']}/" for p in pages}
images = {}
for p in pages:
    for img in p['body'].select('img'):
        url = urljoin(p['url'], img['src'])
        path = 'assets/images/guide/' + p['lang'] + '/' + urlparse(url).path.split('/')[-1]
        images[url] = path
        img['src'] = "{{ '" + '/' + path + "' | relative_url }}"
    for a in p['body'].select('a[href]'):
        href = a['href']
        if href.startswith('#'):
            continue
        resolved = urljoin(p['url'], href)
        base, sep, fragment = resolved.partition('#')
        if base.rstrip('/') in url_map:
            a['href'] = "{{ '" + url_map[base.rstrip('/')] + "' | relative_url }}" + (sep + fragment if sep else '')
        else:
            a['href'] = resolved

def image_download(item):
    url, path = item
    data = fetch(url).content
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return dict(url=url, path=path, sha256=hashlib.sha256(data).hexdigest())
with ThreadPoolExecutor(max_workers=8) as pool:
    assets = list(pool.map(image_download, images.items()))
manifest = dict(imported='2026-12-02', sources=[], assets=assets)
for p in pages:
    body = p['body']
    # Preserve all source anchor IDs through conversion to editable Markdown.
    anchors = []
    for node in body.select('[id]'):
        ident = node['id']
        if node.name in ['h2','h3','h4','h5','h6']:
            node.insert_before(BeautifulSoup(f'<p>ANCHOR{len(anchors)}TOKEN</p>', 'html.parser'))
            anchors.append(f'<a id="{ident}"></a>')
        del node['id']
    md = markdownify(str(body), heading_style='ATX', bullets='-', strip=['div', 'section'])
    for i, anchor in enumerate(anchors):
        md = md.replace(f'ANCHOR{i}TOKEN', anchor)
    # Repair a missing anchor in the original French source.
    if p['lang'] == 'fr' and p['slug'] == 'upload-data':
        md = md.replace('#### Modifier une ressource', '<a id="modifier-ressource"></a>\n\n#### Modifier une ressource')
    # markdownify escapes underscores in Liquid expressions. Restore them.
    md = md.replace('relative\\_url', 'relative_url')
    md = re.sub(r'\n{3,}', '\n\n', md).strip()
    title = p['soup'].select_one('h1').get_text(' ', strip=True)
    title = title.split(':')[0].strip() if p['lang'] == 'en' else title
    if p['lang'] == 'fr':
        title = {'your-account': 'Votre compte', 'proactive-publication': 'Publication proactive', 'upload-data': 'Téléversement de données et de renseignements ouverts'}[p['slug']]
    desc = p['body'].select_one('p').get_text(' ', strip=True)
    meta = dict(layout='documentation', lang=p['lang'], translation_key=p['slug'], title=title, description=desc, section='registry', nav_order=p['order'], source_url=p['url'], imported='2026-12-02', updated='2026-12-02')
    target = ROOT / 'content' / p['lang'] / 'guide' / (p['slug'] + '.md')
    target.write_text('---\n' + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + '---\n\n' + md + '\n')
    manifest['sources'].append(dict(url=p['url'], path=str(target.relative_to(ROOT)), title=title))
    print(target.relative_to(ROOT), len(md), 'characters')
(ROOT / 'source-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print('Downloaded', len(assets), 'screenshots')
