from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import zipfile, hashlib, json,re
site=next(p for p in Path('.').iterdir() if p.is_dir() and (p/'index.html').exists())
class P(HTMLParser):
 def __init__(self):super().__init__();self.keep=False;self.text=[]
 def handle_starttag(self,t,a):
  if t in ['p','h1','h2','h3','figcaption','legend']:self.keep=True
 def handle_endtag(self,t):
  if t in ['p','h1','h2','h3','figcaption','legend']:self.keep=False
 def handle_data(self,d):
  if self.keep and d.strip():self.text.append(d.strip())
with zipfile.ZipFile('原版完整备份-20261128.zip') as z:
 bad=z.testzip(); checks=[]
 for p in site.rglob('*.html'):
  name=site.name+'/'+p.relative_to(site).as_posix(); old=z.read(name).decode('utf-8');a=P();a.feed(old);b=P();b.feed(p.read_text('utf-8'));lost=list((Counter(a.text)-Counter(b.text)).elements());checks.append({'file':p.relative_to(site).as_posix(),'lost_reading_text':lost})
 assets=[]
 for p in (site/'assets').rglob('*'):
  if p.is_file():assets.append(z.read(site.name+'/'+p.relative_to(site).as_posix())==p.read_bytes())
 result={'backup_integrity':bad is None,'all_original_assets_byte_identical':all(assets),'original_asset_count':len(assets),'reading_content':checks}
 Path('交付检查/preservation-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(result,ensure_ascii=False))
