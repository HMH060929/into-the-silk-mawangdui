import sys,pathlib,zipfile,json
root=pathlib.Path.cwd();sys.path.insert(0,str(root/'.work-tools'))
from PIL import Image
for p in (root/'交付检查/截图').glob('*.png'):
 dest=p.with_suffix('.webp');Image.open(p).save(dest,'WEBP',quality=90,method=4)
 assert dest.exists() and dest.stat().st_size>0
 assert p.resolve().is_relative_to((root/'交付检查/截图').resolve())
 p.unlink()
site=next(p for p in root.iterdir() if p.is_dir() and (p/'index.html').exists())
# Confirm the final deliverable, rather than temporary development tools.
issues=[]
for p in [*site.rglob('*.html'),*site.rglob('*.svg')]:
 t=p.read_text('utf-8').lower()
 if '<script' in t or 'javascript:' in t:issues.append(str(p))
assert not issues
with zipfile.ZipFile(root/'交付检查-截图与测试.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in (root/'交付检查').rglob('*'):
  if p.is_file() and p.suffix in ['.webp','.json']:z.write(p,p.relative_to(root).as_posix())
print('WebP screenshots:',len(list((root/'交付检查/截图').glob('*.webp'))))
print('Interaction checks:',len(json.loads((root/'交付检查/interaction-results.json').read_text('utf-8'))))
