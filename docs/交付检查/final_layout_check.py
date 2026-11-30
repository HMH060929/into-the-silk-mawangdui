import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from playwright.sync_api import sync_playwright
out=pathlib.Path('交付检查/截图');result=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 for w,h in [(1440,900),(768,1024),(390,844)]:
  pg=b.new_page(viewport={'width':w,'height':h},java_script_enabled=False)
  pg.goto('http://127.0.0.1:8766/#decode');pg.wait_for_timeout(500)
  # Align section below the common header to show the complete chapter composition.
  pg.screenshot(path=str(out/f'{w}-decode-final.png'))
  result.append({'width':w,'decode_overflow':pg.evaluate('document.documentElement.scrollWidth>innerWidth'),'footer_bottom':pg.locator('.decode-browse').bounding_box()['y']+pg.locator('.decode-browse').bounding_box()['height']})
  pg.goto('http://127.0.0.1:8766/#decode-q2');pg.wait_for_timeout(300);pg.screenshot(path=str(out/f'{w}-decode-centered-final.png'))
  pg.goto('http://127.0.0.1:8766/#three-sky');pg.wait_for_timeout(300);pg.screenshot(path=str(out/f'{w}-three-final.png'))
  pg.goto('http://127.0.0.1:8766/html/realms/heaven.html#heaven-repair');pg.wait_for_timeout(1000);pg.screenshot(path=str(out/f'{w}-repair-final.png'))
  pg.close()
 b.close()
pathlib.Path('交付检查/final-layout-results.json').write_text(json.dumps(result,indent=2),'utf-8');print(result)
