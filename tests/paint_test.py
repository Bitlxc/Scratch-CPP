"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/paint'
SOURCE=ROOT/'examples/paint/main.cpp'


from PIL import Image
import io
INITIAL='Sketchpad'
POINTS=[(190,160),(695,195),(380,330)]
INK=[13920808,6319822,7576072]
WHITE=16777215

def exercise(click,drag,sample,redraw):
    checks=[]
    def check(want):
        got=sample();print(got,flush=True);assert got==want,(got,want);checks.append(got)
    click(11);drag([(320,285),(70,160)])
    click(14);click(12);drag([(555,195),(835,355)])
    click(15);click(10);drag([(120,365),(200,320),(300,370),(380,330),(470,370),(560,310),(630,375)])
    check(INK);redraw();check(INK)
    click(16);check([INK[0],INK[1],WHITE]);click(17);check([WHITE]*3)
    return checks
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
        end=time.monotonic()+4
        while time.monotonic()<end and proc.poll() is None:
            u.EnumWindows(find,0)
            if found:return found[0]
            time.sleep(.03)
        raise AssertionError((title,proc.poll()))
    u.SendMessageW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM];u.SendMessageW.restype=wt.LPARAM
    with subprocess.Popen([str(exe)],creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            hwnd=window(INITIAL);output=[]
            u.GetDC.restype=wt.HDC;g=c.WinDLL('gdi32');g.GetPixel.restype=wt.DWORD
            def draw():
                u.InvalidateRect(hwnd,None,False);u.UpdateWindow(hwnd);time.sleep(.06)
            def click(i):u.SendMessageW(wt.HWND(u.GetDlgItem(hwnd,i)),245,0,0)
            def drag(points):
                for i,(x,y) in enumerate(points):
                    up=i==len(points)-1
                    u.SendMessageW(hwnd,514 if up else 512 if i else 513,0 if up else 1,x+(y<<16))
            def sample():
                draw();dc=wt.HDC(u.GetDC(hwnd))
                try:return [g.GetPixel(dc,x,y) for x,y in POINTS]
                finally:u.ReleaseDC(hwnd,dc)
            result=exercise(click,drag,sample,draw)
            u.PostMessageW(hwnd,16,0,0);assert proc.wait(timeout=4)==0
            return result
        finally:
            if proc.poll() is None:proc.kill()

def live(page):
    def wait():page.wait_for_function("lab.cpu.status==='window'",timeout=4000)
    wait();rect=page.locator('canvas[data-compiler-stage]').bounding_box()
    assert rect['x']+rect['width']<=page.viewport_size['width']+1,rect
    print('stage',rect,flush=True)
    def pos(x,y):return rect['x']+(140+x)*rect['width']/1280,rect['y']+(166+y)*rect['height']/720
    def click(i):page.mouse.click(*pos(76+118*(i-10),43));wait()
    def drag(points):
        page.mouse.move(*pos(*points[0]));page.mouse.down();wait()
        for xy in points[1:]:page.mouse.move(*pos(*xy));wait()
        page.mouse.up();wait()
    def redraw():page.evaluate('lab.cpu.deliverMessage(15);lab.resume(false)');wait()
    def sample():
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');assert im.size==(1280,720)
        if not sample.done:im.save(OUT/'stage.png');sample.done=True
        assert page.evaluate('lab.cpu.objects.size===3 && lab.cpu.dc===null')
        return [sum(v<<(8*i) for i,v in enumerate(im.getpixel((140+x,166+y)))) for x,y in POINTS]
    sample.done=False
    result=exercise(click,drag,sample,redraw)
    page.mouse.click(*pos(968,-30));page.wait_for_function("lab.cpu.status==='exited'",timeout=4000)
    assert page.evaluate('lab.cpu.exit===0');return result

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
            try:report=run(page,base,'paint',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            vm=live(page);win=native(exe);assert vm==win
            report.update(vm=vm,native=win,matched=True,points=POINTS,checks=['draw','repaint','undo','clear'])
            for path,name in [(exe,'Paint.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','paint.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
