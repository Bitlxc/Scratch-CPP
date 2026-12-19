"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/kite'
SOURCE=ROOT/'examples/kite/main.cpp'


from PIL import Image
import io
INITIAL='Kitepost'
def verify(log):
    ends=[line for line in log if line.startswith('END ')]
    assert [int(line.split()[1]) for line in ends]==[1,2,3],ends
    assert [line for line in log if line.startswith('POST ')]==['POST 0 107','POST 1 107']
    assert 'LAND 0 432 312' in log and 'LAND 1 480 326' in log
    assert ends==['END 1 384','END 2 576','END 3 1344']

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
            def rgb(x,y):
                col=pixel(x,y);return tuple((col>>shift)&255 for shift in (0,8,16))
            time.sleep(.18)
            first=[rgb(32,310),rgb(47,310)];print('native start',first,flush=True)
            assert first==[(220,241,255),(32,52,86)]
            press(82);time.sleep(.1)
            # Repeat the held key until the fall, including after a focus transition.
            titlebuf=c.create_unicode_buffer(100)
            for attempt in range(50):
                u.SendMessageW(hwnd,256,68,1);time.sleep(.08)
                u.GetWindowTextW(hwnd,titlebuf,100)
                if titlebuf.value=='Kitepost - Fall':break
            u.SendMessageW(hwnd,257,68,0)
            assert titlebuf.value=='Kitepost - Fall',titlebuf.value
            press(69);window('Kitepost - Bump');press(80);window('Kitepost - Delivered');time.sleep(.13)
            last=[rgb(776,310),rgb(791,310)];print('native finish',last,flush=True)
            assert last==[(252,231,218),(32,52,86)]
            assert u.PostMessageW(hwnd,16,0,0)
            out=proc.communicate(timeout=4)[0].decode().splitlines();print('Windows',out,flush=True)
            assert proc.returncode==0;verify(out);return out
        finally:
            if proc.poll() is None:proc.kill()

def live(page):
    def wait(expr,timeout=5000):page.wait_for_function(expr,timeout=timeout)
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');assert im.size==(1280,720)
        im.save(OUT/name);return im
    wait("lab.cpu.status==='window' && lab.cpu.blits>0")
    start=snap('start.png');assert start.getpixel((172,476))==(220,241,255) and start.getpixel((187,476))==(32,52,86)
    page.keyboard.press('r');page.keyboard.down('d');wait("lab.cpu.window.title.endsWith('Fall')");page.keyboard.up('d')
    page.keyboard.press('e');wait("lab.cpu.window.title.endsWith('Bump')")
    page.keyboard.press('p');wait('lab.cpu.get(7212,4)>50 && lab.cpu.get(7208,4)===0');snap('stage.png')
    wait('lab.cpu.get(7184,4)===1',10000);snap('garden.png')
    wait("lab.cpu.window.title.endsWith('Delivered') && lab.cpu.timers.size===0",14000)
    final=snap('finish.png');assert final.getpixel((916,476))==(252,231,218) and final.getpixel((931,476))==(32,52,86)
    assert page.evaluate('lab.cpu.get(7212,4)===540 && lab.cpu.objects.size===3 && !lab.cpu.dc && !lab.cpu.back')
    out=page.evaluate('lab.cpu.output').splitlines();print('VM',out,flush=True);verify(out)
    frames=page.evaluate('lab.cpu.blits');page.keyboard.press('Escape');wait("lab.cpu.status==='exited'");assert page.evaluate('lab.cpu.exit===0');return out,frames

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
            try:report=run(page,base,'kite',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            shutil.copyfile(exe,OUT/'Kite.exe')
            win=native(exe);vm,frames=live(page);assert vm==win
            report.update(vm=vm,native=win,matched=True,blits=frames,sky_samples=['dcf1ff','fce7da'],outline='203456',scroll=540)
            for path,name in [(exe,'Kite.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','kite.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
