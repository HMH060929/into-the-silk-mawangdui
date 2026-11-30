import sys,pathlib,json,re,urllib.parse
from html.parser import HTMLParser
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
site=next(p for p in pathlib.Path('.').iterdir() if p.is_dir() and (p/'index.html').exists())
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.refs=[];self.issues=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='script':self.issues.append('script tag')
  if tag=='style' or 'style' in d:self.issues.append('inline CSS')
  for k,v in attrs:
   if k.startswith('on'):self.issues.append('inline event '+k)
   if k in ['src','href','srcset'] and v:self.refs.append((k,v.split(' ')[0] if k=='srcset' else v))
parsers={};issues=[]
for p in site.rglob('*.html'):
 a=Parser();a.feed(p.read_text('utf-8'));parsers[p.resolve()]=a
 if len(a.ids)!=len(set(a.ids)):issues.append(str(p)+': duplicate id')
 issues.extend(str(p)+': '+e for e in a.issues)
for p,a in parsers.items():
 for k,v in a.refs:
  u=urllib.parse.urlsplit(v)
  if u.scheme or u.netloc:continue
  dest=(p.parent/urllib.parse.unquote(u.path)).resolve() if u.path else p
  if not dest.exists():issues.append(f'{p.name}: missing {v}')
  elif u.fragment and dest in parsers and u.fragment not in parsers[dest].ids:issues.append(f'{p.name}: missing anchor {v}')
for p in site.rglob('*.css'):
 for v in re.findall(r'url\([\'\"]?([^\)\'\"]+)',p.read_text('utf-8')):
  if v.startswith(('data:','%23','#')):continue
  if not (p.parent/urllib.parse.unquote(v.split('?')[0])).exists():issues.append(f'{p.name}: missing {v}')
for p in site.rglob('*'):
 if p.suffix.lower() in ['.js','.mjs','.ts','.jsx','.tsx','.png','.jpg','.jpeg','.gif','.mp4']:issues.append(f'forbidden deployed file {p.name}')
report={'html_pages':len(parsers),'css_files':len(list(site.rglob('*.css'))),'webp_files':len(list(site.rglob('*.webp'))),'issues':issues}
pathlib.Path('交付检查/static-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(report,ensure_ascii=False))
