"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/garden'
SOURCE=ROOT/'examples/garden/main.cpp'


from PIL import Image
import io
INITIAL='Kitepost Studio'
FILES=('courier.bmp','levels.map')
import struct
GOOD=struct.pack('<5i',1263555655,1,288,340,1009*288+57*340+77)
CORRUPT=GOOD[:-1]+b'\x01'
def native(exe,folder,mode):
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
    with subprocess.Popen([str(exe)],cwd=folder,stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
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
            time.sleep(.14)
            def send(code,x,y):u.SendMessageW(hwnd,code,0 if code==514 else 1,x+(y<<16))
            if mode=='edit':
                for x,y in [(250,130),(700,286)]:
                    send(513,x,200);send(512,x,y);send(514,x,y)
                send(513,140,380);send(514,140,380)
            if mode=='play':
                press(80);window('Kitepost - Delivered')
            u.PostMessageW(hwnd,16,0,0);out=proc.communicate(timeout=4)[0].decode().splitlines()
            print('Windows',mode,out,flush=True);assert proc.returncode==0;return out
        finally:
            if proc.poll() is None:proc.kill()

def live(page,exe,folder,mode):
    with page.expect_file_chooser() as req:page.locator('#vm-open').click()
    req.value.set_files([str(exe),*[str(folder/n) for n in FILES]])
    page.wait_for_function("lab.cpu.status==='paused' && lab.cpu.assets.size===2",timeout=4000)
    page.locator('#vm-restart').click();page.locator('#vm-run').click()
    page.wait_for_function("lab.cpu.status==='window' && lab.cpu.blits>0",timeout=5500)
    assert page.evaluate('lab.cpu.handles.size===0')
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');im.save(OUT/(name+'.png'));return im
    if mode=='edit':
        rect=page.locator('canvas[data-compiler-stage]').bounding_box()
        def pos(x,y):return rect['x']+(140+x)*rect['width']/1280,rect['y']+(166+y)*rect['height']/720
        for x,y in [(250,122),(700,302)]:
            page.mouse.move(*pos(x,200));page.mouse.down();page.mouse.move(*pos(x,y),steps=3);page.mouse.up()
        page.mouse.click(*pos(140,380));snap('saved')
        raw=page.evaluate('localStorage.getItem(lab.cpu.prefix+"garden.sav")')
        assert raw is not None and raw.encode('latin1')==GOOD,repr(raw)
        page.mouse.click(*pos(520,380));page.mouse.click(*pos(350,380))
        im=snap('studio');assert im.getpixel((330,305))==(116,215,188),im.getpixel((330,305))
    if mode=='play':
        page.keyboard.press('p');page.wait_for_function('lab.cpu.window.title==="Kitepost" && lab.cpu.blits>=6',timeout=5000)
        assert page.evaluate('lab.cpu.window.paint.some(p=>p.name==="StretchDIBits" && p.w===14 && p.rows===15)')
        snap('large');page.wait_for_function("lab.cpu.window.title.endsWith('Delivered')",timeout=20000)
        assert page.evaluate('lab.cpu.allocs.size===0 && lab.cpu.handles.size===0')
        page.evaluate('s=>localStorage.setItem(lab.cpu.prefix+"garden.sav",s)',CORRUPT.decode('latin1'))
    if mode=='corrupt':snap('fallback')
    out=page.evaluate('lab.cpu.output').splitlines();print('VM',mode,out,flush=True);page.keyboard.press('Escape')
    page.wait_for_function("lab.cpu.status==='exited'",timeout=3000);return out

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
            try:report=run(page,base,'garden',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            report['sessions']={};folder=base/'out'
            for mode,expected in [('edit','OPEN 312 326 0'),('play','OPEN 288 340 2'),('corrupt','OPEN 312 326 3')]:
                for n in FILES:shutil.copyfile((SOURCE.parent/'large' if mode=='play' else SOURCE.parent)/n,folder/n)
                path=folder/'garden.sav'
                if mode=='corrupt':path.write_bytes(CORRUPT)
                win=native(exe,folder,mode);assert win[0]==expected,win
                if mode=='edit':assert path.read_bytes()==GOOD,path.read_bytes()
                if mode=='corrupt':assert path.read_bytes()==CORRUPT
                vm=live(page,exe,folder,mode);assert vm==win,(vm,win)
                if mode=='play':assert 'LAND 0 420 288' in vm and any(x.startswith('LAND 1 ') and x.endswith(' 340') for x in vm) and vm[-1]=='END 3 1344'
                report['sessions'][mode]=vm
            report.update(save_hex=GOOD.hex(),matched=True)
            for path,name in [(exe,'Garden.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','garden.s')]:shutil.copyfile(path,OUT/name)
            for d in [OUT,OUT/'large']:
                d.mkdir(exist_ok=True)
                for n in FILES:shutil.copyfile((SOURCE.parent/'large' if d!=OUT else SOURCE.parent)/n,d/n)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
