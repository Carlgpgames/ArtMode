import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from xml.etree import ElementTree as ET
import sys

with TemporaryDirectory() as tmp, sync_playwright() as pw:
    root = Path(tmp)
    with ZipFile(sys.argv[1]) as z:
        assert set(z.namelist()) == {'index.html','config.xml','start.js','art-103.png','author-signature.xml','signature1.xml'}
        xml = ET.fromstring(z.read('config.xml'))
        assert xml.find('{*}name').text == 'ArtMode'
        assert xml.find('{*}icon').get('src') == 'art-103.png'
        assert [n.get('name') for n in xml.findall('{*}privilege')]==['http://tizen.org/privilege/application.launch']
        z.extractall(root)
    browser=pw.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH"))
    page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=0.5)
    assert xml.find('{*}application').get('id') == 'KArtMode01.ArtMode'
    assert xml.find('{*}application').get('package') == 'KArtMode01'
    assert all((root/name).read_bytes() == (Path(__file__).resolve().parents[1]/'widget'/name).read_bytes()
               for name in ('index.html','config.xml','start.js','art-103.png'))
    errors=[]; req=[]
    page.on('pageerror',lambda e:errors.append(e.name))
    page.on('request',lambda r:req.append(r.url.split(':')[0]))
    page.goto((root/'index.html').as_uri())
    assert 'does not support' in page.locator('p').inner_text()
    page.add_init_script("""window.calls=[];window.exits=0;
    window.isHidden=location.hash==='#preload';
    Object.defineProperty(document,'hidden',{get:()=>isHidden});
    window.hide=(v)=>{isHidden=v;document.dispatchEvent(new Event('visibilitychange'))};
    window.tizen={application:{getCurrentApplication:()=>({exit:()=>exits++}),
      launch(id,ok,fail){calls.push(id);window.ok=ok;window.fail=fail;
      if(location.hash==='#fail')throw new DOMException('secret','SecurityError');}}};
    window.setTimeout=(f)=>{window.expire=f;return 1};""")
    def check(n,exits):
        assert page.evaluate('calls')==['org.tizen.art-app']*n
        assert page.evaluate('exits')==exits
    page.reload()
    check(1,0)
    assert not page.locator('#panel').is_visible()
    page.keyboard.press('Enter')
    page.evaluate('ok()')
    check(1,0)
    page.evaluate('hide(true);hide(false);hide(false)')
    check(1,1)
    page.reload()
    page.evaluate('hide(true);ok();ok();hide(false)')
    check(1,1)
    page.evaluate("location.hash='preload'")
    page.reload()
    check(0,0)
    page.evaluate('hide(false);hide(false)')
    check(1,0)
    page.evaluate("expire();window.oldok=ok")
    assert page.locator('#panel').is_visible()
    page.keyboard.press('Enter')
    page.evaluate("oldok();fail({name:'NotFoundError'})")
    check(2,0)
    assert 'not found' in page.locator('p').inner_text()
    page.evaluate("location.hash='fail'")
    page.reload()
    check(1,0)
    assert 'denied' in page.locator('p').inner_text() and 'secret' not in page.locator('body').inner_text()
    page.evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{keyCode:10009}))")
    check(1,1)
    assert not errors and set(req)=={'file'},(errors,req)
    print('Instant startup, preload, handoff ordering, return, timeout, retry, denial, Back and offline checks passed')
    browser.close()
