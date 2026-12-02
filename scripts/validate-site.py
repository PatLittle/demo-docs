"""Validate the built site using only Python's standard library."""
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import base64
import struct
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument('--site', default='_site')
parser.add_argument('--baseurl', default='/demo-docs')
parser.add_argument('--origin', default='https://patlittle.github.io')
a = parser.parse_args()
origin = a.origin.rstrip('/')
root = Path(a.site).resolve()
base = a.baseurl.rstrip('/')
errors = []
class Document(HTMLParser):
    def __init__(self, path):
        super().__init__(); self.path = path; self.ids = set(); self.refs = []; self.alternates = {}; self.lang = None; self.header = None; self.h1 = 0; self.tags = set(); self.icons = []
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs); self.tags.add(tag)
        if 'id' in attrs:
            if attrs['id'] in self.ids: errors.append(f'{self.path}: duplicate id {attrs["id"]}')
            self.ids.add(attrs['id'])
        if tag == 'html': self.lang = attrs.get('lang')
        if tag == 'link' and attrs.get('rel') == 'icon': self.icons.append(attrs.get('href', ''))
        if tag == 'h1' or tag == 'gcds-heading' and attrs.get('tag') == 'h1': self.h1 += 1
        if tag == 'gcds-header': self.header = attrs
        if tag == 'link' and attrs.get('rel') == 'alternate': self.alternates[attrs.get('hreflang')] = attrs.get('href')
        for key in ('href','src','lang-href','skip-to-href'):
            if attrs.get(key): self.refs.append((tag, key, attrs[key]))
        if tag == 'img' and not attrs.get('alt'): errors.append(f'{self.path}: missing image alt text')

def resolve(ref, source):
    target = urlsplit(urljoin(origin + base + '/' + source.relative_to(root).as_posix(), ref))
    if target.scheme not in ('http','https') or target.netloc != urlsplit(origin).netloc: return None, None
    path = unquote(target.path)
    if base and not (path == base or path.startswith(base + '/')):
        errors.append(f'{source.relative_to(root)}: URL escapes baseurl: {ref}')
        return None, None
    relative = path[len(base):].lstrip('/')
    file = root / relative
    if path.endswith('/') or file.is_dir(): file = file / 'index.html'
    return file, unquote(target.fragment)

docs = {p: Document(p) for p in root.rglob('*.html') if '/assets/' not in str(p)}
localized = []
for path, doc in docs.items():
    try:
        if len(doc.icons) != 1 or not doc.icons[0].startswith('data:image/vnd.microsoft.icon;base64,'):
            raise ValueError('expected one inline ICO favicon')
        icon = base64.b64decode(doc.icons[0].split(',', 1)[1], validate=True)
        if struct.unpack('<HHH', icon[:6]) != (0, 1, 2):
            raise ValueError('invalid ICO header')
        for i in range(2):
            width, height, _, _, _, _, length, offset = struct.unpack('<BBBBHHII', icon[6+i*16:22+i*16])
            if width != height or width not in (16, 32) or offset + length > len(icon):
                raise ValueError('invalid ICO image entry')
    except (ValueError, struct.error) as error:
        errors.append(f'{path}: {error}')
    if path.relative_to(root).parts[0] not in ('en','fr'): continue
    localized.append(doc)
    if doc.h1 != 1: errors.append(f'{path}: expected one H1, found {doc.h1}')
    if doc.lang not in ('en','fr'): errors.append(f'{path}: invalid language')
    if set(doc.alternates) != {'en','fr'}: errors.append(f'{path}: missing EN/FR alternate')
    other = 'fr' if doc.lang == 'en' else 'en'
    alternate = doc.alternates.get(other)
    peer, _ = resolve(alternate or '', path)
    if peer not in docs or docs[peer].lang != other: errors.append(f'{path}: invalid translation target')
    elif docs[peer].alternates.get(doc.lang) != doc.alternates.get(doc.lang): errors.append(f'{path}: translation is not reciprocal')
    if not doc.header or not doc.header.get('lang-href'): errors.append(f'{path}: missing language switch')
    else:
        switch, _ = resolve(doc.header['lang-href'], path)
        if switch != peer: errors.append(f'{path}: switch does not match alternate')
    for tag in doc.tags:
        if tag.startswith('gcds-') and tag not in json.loads(Path('scripts/gcds-elements.json').read_text()): errors.append(f'{path}: unknown component {tag}')
for path, doc in docs.items():
    for tag, key, ref in doc.refs:
        if '{{' in ref or '%7B' in ref: errors.append(f'{path}: unrendered Liquid {ref}')
        # Code examples contain literal Liquid text, not link elements.
        target, fragment = resolve(ref, path)
        if target is None: continue
        if not target.exists(): errors.append(f'{path.relative_to(root)}: missing {ref}')
        elif fragment and target in docs and fragment not in docs[target].ids:
            errors.append(f'{path.relative_to(root)}: missing anchor {ref}')
if len(localized) < 18: errors.append(f'Expected at least 18 localized pages, got {len(localized)}')
if errors:
    print('\n'.join(sorted(set(errors))))
    raise SystemExit(1)
print(f'Validated {len(docs)} pages ({len(localized)} localized): language pairs, components, internal links, images, anchors and favicons.')
