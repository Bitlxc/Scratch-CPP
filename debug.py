from server import *
from playwright.sync_api import sync_playwright
from threading import Thread

def open_editor(browser,s):
 page=browser.new_page(locale='zh-CN',viewport={'width':1536,'height':900})
 page.on('pageerror',lambda e: print('ERROR',str(e)[:350]))
 page.on('console',lambda m:print(m.type,m.text[:280]) if m.type in ('error','warning') and '404' not in m.text else None)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(s.url+'/') else r.abort())
 page.goto(s.url+'/editor');page.wait_for_function('window.compilerReady===true',timeout=12000);return page
STATE='''() => {const v=vm.runtime.getTargetForStage().variables;return Object.fromEntries(Object.values(v).map(x=>[x.name,typeof x.value==='string'?x.value.slice(-190):Array.isArray(x.value)?x.value.slice(-10):x.value]))}'''
if __name__=='__main__':
 s=Server(port=0);Thread(target=s.serve_forever,daemon=True).start()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge');p=open_editor(browser,s);print(p.evaluate('Object.keys(vm.runtime.getTargetForStage().blocks._blocks).length'));print(p.evaluate('document.body.innerText.slice(-170)'));p.evaluate('vm.greenFlag()');p.wait_for_timeout(2600);print(p.evaluate(STATE));p.screenshot(path='editor.png');browser.close()
