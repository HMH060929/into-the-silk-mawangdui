"""Read-only resource/link audit. Defaults to the sole project root, never backups."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, quote
from urllib.request import urlopen
from collections import Counter
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids, self.stylesheets = [], set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])
        if tag == 'a' and a.get('name'):
            self.ids.add(a['name'])
        for key in ('href', 'src', 'poster', 'xlink:href', 'data'):
            if a.get(key):
                self.refs.append((tag + ':' + key, a[key]))
        if a.get('srcset'):
            self.refs.extend(('srcset', x.strip().split()[0]) for x in a['srcset'].split(',') if x.strip())
        if tag == 'link' and a.get('rel') == 'stylesheet':
            self.stylesheets.append(a.get('href'))
        if tag == 'meta' and a.get('http-equiv', '').lower() == 'refresh':
            m = re.search(r'url\s*=\s*(.+)', a.get('content', ''), re.I)
            if m:
                self.refs.append(('redirect', m[1].strip()))

    handle_startendtag = handle_starttag

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def run(root, http_base=None):
    root = root.resolve()
    files = [root/'index.html']
    if (root/'打开网站.html').exists():
        files.append(root/'打开网站.html')
    for directory in ('css', 'assets', 'html', 'fonts'):
        files += [p for p in (root/directory).rglob('*') if p.is_file() and p.name != '.DS_Store']
    files = sorted(set(files))
    errors, refs, pages, ids, css_map = [], [], {}, {}, {}
    for p in files:
        if p.suffix.lower() not in ('.html', '.css', '.svg'):
            continue
        content = p.read_text(encoding='utf-8-sig')
        rel = p.relative_to(root).as_posix()
        local_refs = []
        if p.suffix == '.html':
            page = Page(); page.feed(content)
            local_refs += page.refs; ids[p] = page.ids
            pages[rel] = {'stylesheets': page.stylesheets, 'ids': sorted(page.ids)}
        elif p.suffix == '.svg':
            try:
                tree = ET.fromstring(content)
                ids[p] = {x.attrib['id'] for x in tree.iter() if 'id' in x.attrib}
                for x in tree.iter():
                    for key in ('href', '{http://www.w3.org/1999/xlink}href'):
                        if key in x.attrib:
                            local_refs.append(('svg:href', x.attrib[key]))
            except ET.ParseError as e:
                errors.append({'source': rel, 'error': 'invalid SVG', 'detail': str(e)})
        css_content = re.sub(r'/\*.*?\*/', '', content, flags=re.S)
        for match in re.finditer(r'url\(\s*([\'"]?)(.*?)\1\s*\)', css_content, re.S | re.I):
            local_refs.append(('css:url', match[2].strip()))
        for match in re.finditer(r'@import\s+[\'"]([^\'"]+)[\'"]', css_content, re.I):
            local_refs.append(('css:import', match[1]))
        for kind, value in local_refs:
            split = urlsplit(value)
            if split.scheme or split.netloc or not value:
                continue
            target = ((root / unquote(split.path).lstrip('/')) if split.path.startswith('/') else (p.parent / unquote(split.path))).resolve() if split.path else p
            if target.is_dir():
                target /= 'index.html'
            try:
                dest = target.relative_to(root).as_posix()
            except ValueError:
                errors.append({'source': rel, 'ref': value, 'error': 'outside project root'}); continue
            record = {'source': rel, 'kind': kind, 'ref': value, 'target': dest}
            if split.fragment:
                record['fragment'] = unquote(split.fragment)
            refs.append(record)
            if not target.is_file():
                errors.append({**record, 'error': 'missing file'})
            if p.suffix == '.css':
                css_map.setdefault(rel, set()).add(dest)
    for ref in refs:
        target = root/ref['target']
        if ref.get('fragment') and ref['kind'] != 'css:url' and target in ids and ref['fragment'] not in ids[target]:
            errors.append({**ref, 'error': 'missing fragment'})
        if ref['target'].split('/')[0] in ('backups', 'reference', 'docs'):
            errors.append({**ref, 'error': 'production reference to nonproduction folder'})
    manifest = [{'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files]
    http = []
    if http_base:
        for item in manifest:
            url = http_base.rstrip('/') + '/' + quote(item['path'], safe='/')
            try:
                with urlopen(url, timeout=15) as response:
                    body = response.read(); mime = response.headers.get_content_type()
                    entry = {'path': item['path'], 'status': response.status, 'mime': mime, 'bytes': len(body)}
                    compared_body = body
                    if Path(item['path']).suffix in ('.html', '.svg'):
                        # Live Server adds its own reload script to these response types;
                        # it does not alter the source file. Verify everything else exactly.
                        compared_body, count = re.subn(rb'<!-- Code injected by live-server -->\r?\n<script>.*?</script>\r?\n', b'', body, count=1, flags=re.S)
                        entry['live_server_reload_injection_removed_for_comparison'] = bool(count)
                    entry['bytes_match'] = hashlib.sha256(compared_body).hexdigest() == item['sha256']
                    if not entry['bytes_match']:
                        errors.append({'source': item['path'], 'error': 'HTTP body differs from local file'})
                    expected = {'.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2'}
                    if Path(item['path']).suffix in expected and mime != expected[Path(item['path']).suffix]:
                        errors.append({'source': item['path'], 'error': 'unexpected MIME', 'mime': mime})
                    http.append(entry)
            except Exception as e:
                errors.append({'source': item['path'], 'error': 'HTTP load failed', 'detail': str(e)})
    return {'root': str(root), 'http_base': http_base, 'file_count': len(files), 'types': dict(Counter(p.suffix.lower() for p in files)), 'reference_count': len(refs), 'errors': errors, 'pages': pages, 'css_dependencies': {k: sorted(v) for k,v in css_map.items()}, 'references': refs, 'files': manifest, 'http': http}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--http-base')
    args = parser.parse_args()
    report = run(args.root, args.http_base)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('root','file_count','types','reference_count','errors')}, ensure_ascii=False, indent=2))
