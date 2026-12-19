"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/tiles'
SOURCE=ROOT/'examples/tiles/main.cpp'


from PIL import Image
import io
INITIAL='Cloud Tiles'
import struct

def layout(enemy):
    grid=[0]*84+[1]*14
    for k in (60,61,52,53,30):grid[k]=1
    grid[72]=3;grid[80]=4
    if enemy:grid[76]=2
    return grid

def exercise(click,mode):
    def cell(x,y):click(45+x*50,83+y*50)
    def tool(i):click(810,80+60*i)
    def cmd(i):click(85+i*154,440)
    if mode=='edit':
        cell(2,2);tool(4);cell(8,5);tool(1);cell(6,5);tool(2);cell(2,5);tool(3);cell(10,5)
        cmd(0);cmd(1);cmd(3);cmd(2);tool(4);cell(6,5);cmd(0);cmd(1);cmd(3)
    else:
        if mode=='clear':cmd(2)
        cmd(4);cmd(5)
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
            def click(x,y):send(513,x,y);send(514,x,y)
            exercise(click,mode)
            if mode!='edit':
                window('Cloud Tiles - Play');u.SendMessageW(hwnd,256,68,1)
                window('Cloud Tiles - '+('Clear' if mode=='clear' else 'Retry'))
            u.PostMessageW(hwnd,16,0,0);out=proc.communicate(timeout=4)[0].decode().splitlines()
            print('native',mode,out,flush=True);assert proc.returncode==0;return out
        finally:
            if proc.poll() is None:proc.kill()

def live(page,mode):
    if mode!='edit':page.evaluate('lab.start(lab.image)')
    page.wait_for_function("lab.cpu.status==='window' && lab.cpu.blits>0",timeout=4000)
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');im.save(OUT/(name+'.png'));return im
    rect=page.locator('canvas[data-compiler-stage]').bounding_box()
    def click(x,y):
        page.mouse.click(rect['x']+(140+x)*rect['width']/1280,rect['y']+(166+y)*rect['height']/720)
        page.wait_for_function("lab.cpu.status==='window'",timeout=3500)
    if mode=='edit':snap('stage')
    exercise(click,mode)
    if mode!='edit':
        page.wait_for_function("lab.cpu.window.title.endsWith('Play')",timeout=4000)
        page.keyboard.down('d');page.wait_for_function("lab.cpu.output.includes('END')",timeout=6000);page.keyboard.up('d')
        snap(mode)
    else:snap('edited')
    out=page.evaluate('lab.cpu.output').splitlines();print('vm',mode,out,flush=True)
    page.keyboard.press('Escape');page.wait_for_function("lab.cpu.status==='exited'",timeout=4000);return out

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
            try:report=run(page,base,'tiles',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            report['slots']={};report['runs']={};folder=base/'out'
            for mode,expected in [('edit',[]),('enemy',['END 3 6 5']),('clear',['END 2 10 5'])]:
                win=native(exe,folder,mode);vm=live(page,mode);assert vm==win==expected,(win,vm)
                report['runs'][mode]=vm
                if mode=='edit':
                    for key in 'AB':
                        name='cloud'+key+'.sav';data=(folder/name).read_bytes()
                        raw=page.evaluate('n=>localStorage.getItem(lab.cpu.prefix+n)',name)
                        assert raw is not None and raw.encode('latin1')==data,(name,raw)
                        values=struct.unpack('<102i',data);assert list(values[4:])==layout(key=='A'),(name,values)
                        report['slots'][key]=hashlib.sha256(data).hexdigest()
            for path,name in [(exe,'Tiles.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','tiles.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
