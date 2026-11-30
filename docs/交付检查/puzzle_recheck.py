import sys,pathlib,json,re
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from playwright.sync_api import sync_playwright
out=pathlib.Path('交付检查');results=[];base='http://127.0.0.1:8766/'
def check(label,fn):
 try:fn();results.append({'check':label,'pass':True})
 except Exception as e:results.append({'check':label,'pass':False,'error':str(e)[:1500]})
def visible(loc):assert loc.is_visible(),str(loc)

with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 page=b.new_page(viewport={'width':390,'height':844},java_script_enabled=False,has_touch=True);page.set_default_timeout(6000)
 def quiz():
  page.goto(base+'#silk-puzzle')
  for realm in ['encounter','human','underworld','gate','heaven']:
   page.locator(f'[popovertarget="review-{realm}"]').first.click()
   page.locator('#unlock-'+realm).check()
   page.locator(f'#review-{realm} .puzzle-review-success button').click()
   page.locator('label[for="pick-'+realm+'"]').click()
   assert page.locator('#pick-'+realm).is_checked()
   page.locator('#fit-'+realm).check()
  visible(page.locator('.puzzle-continue'))
  page.wait_for_timeout(1000);page.screenshot(path=str(out/'截图/390-puzzle-completed.png'))
  page.locator('.puzzle-reset').click()
  assert not page.locator('.puzzle-continue').is_visible()
 check('all five puzzle pieces and reset',quiz)
 b.close()
previous=json.loads((out/'interaction-results.json').read_text('utf-8'))
previous=[results[0] if x['check']==results[0]['check'] else x for x in previous]
(out/'interaction-results.json').write_text(json.dumps(previous,ensure_ascii=False,indent=2),'utf-8');print(results)
