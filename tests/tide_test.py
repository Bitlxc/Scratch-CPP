"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/tide'
SOURCE=ROOT/'examples/tide/main.cpp'


from PIL import Image
import io
INITIAL='Tide Courier'
EXPECTED=['0,2,2,0','1,2,2,0','2,2,1,0','3,2,1,0','4,2,0,0']+[f'{i},{lane},3,{10*(i+1)}' for i,lane in enumerate([0,3,1,4,0,2,4,1])]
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
            time.sleep(.15)
            assert pixel(312,400)==13920808,pixel(312,400)
            press(32);u.SendMessageW(hwnd,256,37,1)
            end=time.monotonic()+2
            while time.monotonic()<end and pixel(76,400)!=13920808:time.sleep(.04)
            u.SendMessageW(hwnd,257,37,0);assert pixel(76,400)==13920808
            press(82);window('Tide Courier - Lost');press(80);window('Tide Courier - Delivered')
            time.sleep(.12);assert pixel(653,220)==9160462,pixel(653,220)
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
    assert snap('start.png').getpixel((452,566))==(40,106,212)
    page.keyboard.press('Space');page.keyboard.down('ArrowLeft')
    wait('lab.cpu.get(7176,4)===0');page.keyboard.up('ArrowLeft')
    wait('lab.cpu.get(7188,4)===0');page.keyboard.down('d');wait('lab.cpu.get(7176,4)===2');page.keyboard.up('d')
    wait('lab.cpu.get(7192,4)===0');page.locator('#vm-pause').click();wait("lab.cpu.status==='paused'")
    frames=page.evaluate('lab.cpu.blits');page.wait_for_timeout(310);assert page.evaluate('lab.cpu.blits')==frames
    page.locator('#vm-run').click();wait('lab.cpu.blits>'+str(frames));page.keyboard.press('r')
    wait("lab.cpu.window.title.endsWith('Lost') && lab.cpu.timers.size===0",16000)
    page.keyboard.press('p');wait('lab.cpu.get(7172,4)>=68 && lab.cpu.timers.size===1',9000)
    snap('stage.png');wait("lab.cpu.window.title.endsWith('Delivered') && lab.cpu.timers.size===0",15000)
    final=snap('finish.png');assert final.getpixel((793,386))==(14,199,139),final.getpixel((793,386))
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
            try:report=run(page,base,'tide',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            vm,frames=live(page);win=native(exe);assert vm==win
            report.update(vm=vm,native=win,matched=True,blits=frames,pause=True,cleanup=True)
            for path,name in [(exe,'Tide.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','tide.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
