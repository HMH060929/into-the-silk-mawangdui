import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 pg=b.new_page(viewport={'width':1440,'height':900},java_script_enabled=False);pg.goto('http://127.0.0.1:8766/')
 for i in range(5):
  pg.evaluate('(i)=>{const e=document.querySelector(".wheel-track");scrollTo(0,e.getBoundingClientRect().top+scrollY+(e.offsetHeight-innerHeight)*(i*.2+.08))}',i);pg.wait_for_timeout(700)
  print(i,pg.evaluate('({y:scrollY,track:document.querySelector(".wheel-track").getBoundingClientRect().toJSON(),caps:[...document.querySelectorAll(".cap")].map(e=>({v:getComputedStyle(e).visibility,o:getComputedStyle(e).opacity,time:e.getAnimations().map(a=>a.currentTime?.toString())}))})'))
  pg.screenshot(path='交付检查/截图/wheel-'+str(i)+'.png')
 b.close()
