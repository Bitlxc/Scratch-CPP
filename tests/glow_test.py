"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/glow'
SOURCE=ROOT/'examples/glow/main.cpp'


from PIL import Image
import io
INITIAL='Glow Orchard'
EXPECTED=[f'{i},2,0' for i in range(6)]+[f'{i},{slot},{i+1}' for i,slot in enumerate([0,4,1,3,0,4])]
POINTS=[(136,204),(112,244),(104,244),(90,226),(176,236)]
COLORS=[(104,214,200),(255,197,72),(23,54,85),(243,129,97),(255,255,242)]
def native(exe):
    u=c.WinDLL('user32');cb=c.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    u.GetDlgItem.restype=wt.HWND
    def window(title,enabled=True):
        found=[]
        @cb
        def find(hwnd,_):
            pid=wt.DWORD();h=wt.HWND(hwnd);u.GetWindowThreadProcessId(h,c.byref(pid))
            if pid.value==proc.pid and u.IsWindowVisible(h):
                s=c.create_unicode_buffer(200);u.GetWindowTextW(h,s,200)
                if s.value==title and (not enabled or u.IsWindowEnabled(h)):found.append(h)
            return True
        end=time.monotonic()+17
        while time.monotonic()<end and proc.poll() is None:
            u.EnumWindows(find,0)
            if found:return found[0]
            time.sleep(.03)
        raise AssertionError((title,proc.poll()))
    u.SendMessageW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM];u.SendMessageW.restype=wt.LPARAM
    with subprocess.Popen([str(exe)],stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            hwnd=window(INITIAL);output=[]
            u.GetDC.restype=wt.HDC;g=c.WinDLL('gdi32');g.GetPixel.restype=wt.DWORD
            def press(key):
                u.SendMessageW(hwnd,256,key,1);u.SendMessageW(hwnd,257,key,0)
            def pixel(x,y):
                dc=wt.HDC(u.GetDC(hwnd))
                try:return g.GetPixel(dc,x,y)
                finally:u.ReleaseDC(hwnd,dc)
            time.sleep(.16)
            samples=[tuple((pixel(x,y)>>shift)&255 for shift in (0,8,16)) for x,y in POINTS]
            print('Native pixels',samples,flush=True);assert samples==COLORS
            press(32);end=time.monotonic()+1.4
            while time.monotonic()<end and pixel(136,276)!=0xc8d668:time.sleep(.015)
            assert pixel(136,276)==0xc8d668
            window('Glow Orchard - Dusk');press(80);window('Glow Orchard - Bloom')
            time.sleep(.09);assert pixel(700,179)==0x48c5ff
            assert u.PostMessageW(hwnd,16,0,0)
            out=proc.communicate(timeout=4)[0].decode().splitlines();print('Windows',out,flush=True)
            assert proc.returncode==0 and out==EXPECTED;return out
        finally:
            if proc.poll() is None:proc.kill()

def live(page):
    def wait(expr,timeout=5000):page.wait_for_function(expr,timeout=timeout)
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');assert im.size==(1280,720)
        im.save(OUT/name);return im
    wait("lab.cpu.status==='window' && lab.cpu.blits>0")
    start=snap('start.png');samples=[start.getpixel((140+x,166+y)) for x,y in POINTS]
    assert samples==COLORS,samples
    page.keyboard.press('Space');wait('lab.cpu.get(7172,4)>=3')
    wing=snap('wing.png');assert wing.getpixel((276,442))==COLORS[0]
    page.keyboard.down('a');wait('lab.cpu.get(7176,4)===0');page.keyboard.up('a')
    page.keyboard.press('r');wait("lab.cpu.window.title.endsWith('Dusk') && lab.cpu.timers.size===0",16000)
    page.keyboard.press('p');wait('lab.cpu.get(7172,4)>=52 && lab.cpu.timers.size===1',9500)
    snap('stage.png');wait("lab.cpu.window.title.endsWith('Bloom') && lab.cpu.timers.size===0",15000)
    final=snap('finish.png');assert final.getpixel((840,345))==COLORS[1]
    out=page.evaluate('lab.cpu.output').splitlines();print('VM',out,flush=True);assert out==EXPECTED
    frames=page.evaluate('lab.cpu.blits');assert page.evaluate('lab.cpu.objects.size===3 && !lab.cpu.dc && !lab.cpu.back')
    page.keyboard.press('Escape');wait("lab.cpu.status==='exited'");assert page.evaluate('lab.cpu.exit===0');return out,frames

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        edge=Path(os.getenv('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe'
        browser=pw.chromium.launch(executable_path=str(edge)) if edge.is_file() else pw.chromium.launch()
        try:
            page=open_editor(browser,server);page.evaluate('vm.setCompilerOptions({enabled:true})')
            exe=base/'out/main.exe';src=base/'files/main.cpp'
            page.wait_for_timeout(220);page.screenshot(path=str(OUT/'editor.png'))
            shutil.copyfile(SOURCE,src)
            try:report=run(page,base,'glow',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            vm,frames=live(page);win=native(exe);assert vm==win
            report.update(vm=vm,native=win,matched=True,blits=frames,samples=COLORS,points=POINTS,wing_checked=True,cleanup=True)
            for path,name in [(exe,'Glow.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','glow.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
