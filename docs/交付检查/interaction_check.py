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
 page.goto(base)
 def nav():
  page.locator('.menu-button').click();visible(page.locator('.chapter-dropdown'));page.locator('.chapter-dropdown a[href="#three-realms"]').click();page.locator('.menu-button').click();assert not page.locator('.chapter-dropdown').is_visible();assert page.url.endswith('#three-realms')
 check('mobile chapter navigation',nav)
 def audio():
  page.locator('.sound-control summary').click();visible(page.locator('audio'));assert page.locator('audio').get_attribute('controls') is not None;page.locator('.sound-control summary').click()
 check('native audio entry',audio)
 for q,name in [('q4','identify-xinzhui'),('q5','vessels'),('q2','giant-hands'),('q3','twin-gates'),('q1','sun-bird')]:
  def link(q=q,name=name):
   page.goto(base+'#decode-'+q);page.locator('#decode-'+q+' .decode-card').click();assert name in page.url;page.locator('.decode-exit-fixed').click();page.wait_for_timeout(250);assert page.url.endswith('#decode-'+q);box=page.locator('#decode-'+q).bounding_box();assert abs(box['x']+box['width']/2-195)<2
  check('decode round trip '+q,link)
 def swipe():
  page.goto(base+'#decode-q2');page.wait_for_timeout(300);card=page.locator('#decode-q2').bounding_box(); y=min(600,card['y']+150);cdp=page.context.new_cdp_session(page)
  start=page.locator('.decode-list').evaluate('(e)=>e.scrollLeft')
  cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':330,'y':y}]})
  for x in [290,240,190,140,80]:cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y}]});page.wait_for_timeout(40)
  cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(600)
  assert page.locator('.decode-list').evaluate('(e)=>e.scrollLeft')>start
 check('native mobile touch swipe',swipe)
 def quiz():
  page.goto(base+'#silk-puzzle')
  for realm in ['encounter','human','underworld','gate','heaven']:
   page.locator(f'[popovertarget="review-{realm}"]').first.click();page.locator('#unlock-'+realm).check();page.locator(f'#review-{realm} .puzzle-review-success button').click();page.locator('label[for="pick-'+realm+'"]').click();assert page.locator('#pick-'+realm).is_checked();page.locator('#fit-'+realm).check()
  visible(page.locator('.puzzle-continue'));page.locator('.puzzle-reset').click();assert not page.locator('.puzzle-continue').is_visible()
 check('all five puzzle pieces and reset',quiz)
 sequences={'encounter':['select-envoys','seat-envoys','select-xinzhui','seat-xinzhui'],'human':['dust-vessel','dust-offering','dust-observer'],'underworld':['stack-pick-earth','stack-fit-earth','stack-pick-giant','stack-fit-giant','stack-pick-fish','stack-fit-fish'],'gate':['light-left','light-right'],'heaven':['pigment-blue','paint-moon','pigment-red','paint-sun','pigment-pale','paint-deity']}
 for realm,ids in sequences.items():
  def repair(realm=realm,ids=ids):
   page.goto(base+f'html/realms/{realm}.html#{realm}-repair');page.wait_for_timeout(300)
   for id in ids:page.locator('#'+id).check()
   visible(page.locator('.repair-complete'));page.screenshot(path=str(out/'截图'/f'390-{realm}-completed.png'));page.locator('.repair-reset').click();assert not page.locator('.repair-complete').is_visible()
  check(realm+' repair completion and reset',repair)
 def wrong_color():
  page.goto(base+'html/realms/heaven.html#heaven-repair');page.locator('#pigment-ochre').check();page.locator('#paint-miss-sun').check();visible(page.locator('.repair-trial-error'));page.locator('#paint-miss-sun').uncheck();page.locator('#pigment-red').check();page.locator('#paint-sun').check();assert not page.locator('.repair-trial-error').is_visible()
 check('wrong color feedback and retry',wrong_color)
 # Desktop wheel and horizontal mouse / trackpad input
 desktop=b.new_page(viewport={'width':1440,'height':900},java_script_enabled=False)
 desktop.goto(base)
 for i in range(5):
  def wheel(i=i):
   desktop.evaluate('(i)=>{const e=document.querySelector(".wheel-track");scrollTo(0,e.getBoundingClientRect().top+scrollY+(e.offsetHeight-innerHeight)*(i*.2+.08))}',i);desktop.wait_for_timeout(700);visible(desktop.locator('.cap').nth(i));assert float(desktop.locator('.cap').nth(i).evaluate('(e)=>getComputedStyle(e).opacity'))>.9
  check('wheel scene '+str(i+1),wheel)
 def horizontal():
  desktop.goto(base+'#decode-q2');desktop.locator('.decode-list').hover();start=desktop.locator('.decode-list').evaluate('(e)=>e.scrollLeft');desktop.mouse.wheel(700,0);desktop.wait_for_timeout(700);assert desktop.locator('.decode-list').evaluate('(e)=>e.scrollLeft')>start
 check('desktop native horizontal wheel',horizontal)
 def keyboard():
  desktop.goto(base+'#decode');desktop.locator('.decode-list').focus();desktop.keyboard.press('ArrowRight');desktop.wait_for_timeout(500);assert desktop.locator('.decode-list').evaluate('(e)=>e.scrollLeft')>0
 check('keyboard horizontal gallery',keyboard)
 # Reduced-motion and a CSS feature-query fallback simulation.
 for mode in ['reduced-motion','no-scroll-timeline']:
  ctx=b.new_context(viewport={'width':390,'height':844},java_script_enabled=False,reduced_motion='reduce' if mode=='reduced-motion' else 'no-preference')
  if mode=='no-scroll-timeline':
   def route(r):
    response=r.fetch();text=response.text();text=re.sub(r'(@supports\s+(?:not\s+)?\([^)]*)animation-timeline:',r'\1unsupported-scroll-timeline:',text);r.fulfill(response=response,body=text)
   ctx.route('**/*.css*',route)
  pg=ctx.new_page();pg.goto(base)
  def fallback():
   for el in pg.locator('.cap').all():assert el.is_visible();assert float(el.evaluate('(e)=>getComputedStyle(e).opacity'))==1
   for el in pg.locator('.shaft-beat').all():assert float(el.evaluate('(e)=>getComputedStyle(e).opacity'))==1
   assert pg.locator('.realm-panel').count()==3
   pg.locator('#realms').scroll_into_view_if_needed();pg.screenshot(path=str(out/'截图'/f'390-{mode}.png'))
  check(mode+' all five scenes and prologue readable',fallback);ctx.close()
 b.close()
(out/'interaction-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(results,ensure_ascii=False))
