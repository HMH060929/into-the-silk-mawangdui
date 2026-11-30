import sys,pathlib,json,time
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from playwright.sync_api import sync_playwright
out=pathlib.Path('交付检查'); shots=out/'截图'; results=[];errors=[]
base='http://127.0.0.1:8766/'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 for w,h in [(1440,900),(768,1024),(390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},java_script_enabled=False,has_touch=w==390)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r: errors.append(str(r.status)+' '+r.url) if r.status>=400 else None)
  page.goto(base);page.wait_for_timeout(2000)
  page.screenshot(path=str(shots/f'{w}-home.png'))
  for name in ['three-sky','three-life','three-depth','decode','silk-puzzle']:
   el=page.locator('#'+name);el.scroll_into_view_if_needed()
   if name.startswith('three-'):
    page.evaluate('(id)=>{const e=document.getElementById(id);scrollTo(0,e.offsetTop + 180)}',name)
   else:page.evaluate('(id)=>{const e=document.getElementById(id);scrollTo(0,e.getBoundingClientRect().top + scrollY - 80)}',name)
   page.wait_for_timeout(500);page.screenshot(path=str(shots/f'{w}-{name}.png'))
  gallery=page.locator('.decode-list')
  gallery.scroll_into_view_if_needed();page.wait_for_timeout(400)
  snap=[]
  for i in range(5):
   page.locator('.decode-stops a').nth(i).click();page.wait_for_timeout(400)
   snap.append(page.locator('.decode-list > li').nth(i).evaluate('(e)=>({x:e.getBoundingClientRect().x,width:e.getBoundingClientRect().width,center:e.getBoundingClientRect().x+e.getBoundingClientRect().width/2})'))
  page.screenshot(path=str(shots/f'{w}-decode-last.png'))
  row={'width':w,'homepage_overflow':page.evaluate('document.documentElement.scrollWidth > innerWidth'),'gallery_snap':snap,'pages':[]}
  for folder,names in [('decode',['identify-xinzhui','vessels','giant-hands','twin-gates','sun-bird']),('realms',['encounter','human','underworld','gate','heaven'])]:
   for name in names:
    page.goto(base+'html/'+folder+'/'+name+'.html');page.wait_for_timeout(150)
    broken=page.locator('img').evaluate_all('(els)=>els.filter(e=>e.complete && e.naturalWidth===0).map(e=>e.src)')
    row['pages'].append({'path':folder+'/'+name,'overflow':page.evaluate('document.documentElement.scrollWidth > innerWidth'),'broken_images':broken})
    if folder=='realms':
     page.locator('.realm-repair').scroll_into_view_if_needed();page.wait_for_timeout(150)
     if name=='heaven':page.screenshot(path=str(shots/f'{w}-color-repair.png'))
    elif name=='sun-bird':page.screenshot(path=str(shots/f'{w}-sun-bird.png'))
  results.append(row);page.close()
 browser.close()
(out/'browser-results.json').write_text(json.dumps({'results':results,'errors':errors},ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({'results':results,'errors':errors},ensure_ascii=False))

