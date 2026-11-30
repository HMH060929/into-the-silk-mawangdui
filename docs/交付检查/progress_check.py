import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from playwright.sync_api import sync_playwright
result={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 pg=b.new_page(viewport={'width':1440,'height':900},java_script_enabled=False);pg.goto('http://127.0.0.1:8766/#decode')
 gallery=[]
 for q in ['q4','q2','q1']:
  pg.locator(f'.decode-stops a[href="#decode-{q}"]').click();pg.wait_for_timeout(300)
  gallery.append(pg.locator('.decode-progress span').evaluate('(e)=>getComputedStyle(e).transform'))
 result['gallery_progress_transforms']=gallery
 fills=[]
 for n in [0,.5,1]:
  pg.evaluate('(n)=>{const e=document.querySelector(".realm-panel");scrollTo(0,e.getBoundingClientRect().top+scrollY+(e.offsetHeight-innerHeight)*n)}',n);pg.wait_for_timeout(200)
  fills.append(pg.locator('.realm-panel').first.locator('.is-current i').evaluate('(e)=>getComputedStyle(e,"::after").transform'))
 result['three_realm_progress_transforms']=fills
 result['progress_changes_with_scroll']=len(set(gallery))==3 and len(set(fills))==3
 pg.goto('http://127.0.0.1:8766/html/realms/heaven.html#heaven-repair');pg.wait_for_timeout(400)
 result['repair_heading_y']=pg.locator('#heaven-repair-title').bounding_box()['y']; pg.screenshot(path='交付检查/截图/1440-repair-final.png')
 b.close()
pathlib.Path('交付检查/progress-results.json').write_text(json.dumps(result,indent=2),'utf-8');print(result)
