"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/parcel'
SOURCE=ROOT/'examples/parcel/main.cpp'


from PIL import Image
import io
INITIAL='Kitepost'
FILES=('courier.bmp','levels.map')
def native(exe,folder):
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
            time.sleep(.18)
            color=rgb(52,315)
            press(80);window('Kitepost - Delivered')
            u.PostMessageW(hwnd,16,0,0);out=proc.communicate(timeout=4)[0].decode().splitlines()
            assert proc.returncode==0;return color,out
        finally:
            if proc.poll() is None:proc.kill()

def live(page,exe,folder,label):
    with page.expect_file_chooser() as req:page.locator('#vm-open').click()
    req.value.set_files([str(exe),*[str(folder/n) for n in FILES]])
    page.wait_for_function("lab.cpu.status==='paused' && lab.cpu.assets.size===2",timeout=4000)
    page.locator('#vm-restart').click();page.locator('#vm-run').click()
    page.wait_for_function("lab.cpu.status==='window' && lab.cpu.blits>0",timeout=5500)
    assert page.evaluate('lab.cpu.handles.size===0')
    png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
    im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');im.save(OUT/(label+'.png'))
    color=im.getpixel((192,481));page.keyboard.press('p')
    page.wait_for_function("lab.cpu.window.title.endsWith('Delivered')",timeout=18000)
    out=page.evaluate('lab.cpu.output').splitlines();page.keyboard.press('Escape')
    page.wait_for_function("lab.cpu.status==='exited'",timeout=3000)
    return color,out

def invalid(page,exe,root):
    good=(SOURCE.parent/FILES[0]).read_bytes();image=exe.read_bytes().hex();codes=[]
    for i,(bmp,level,expected) in enumerate([(None,None,31),(good[:110],None,32),(b'ZZ'+good[2:],None,32),(good,None,33),(good,b'999 326',34),(good,b'312 abc',34)]):
        d=root/str(i);d.mkdir();data=[]
        for n,b in zip(FILES,[bmp,level]):
            if b is not None:(d/n).write_bytes(b);data.append([n,list(b)])
        win=subprocess.run([str(exe)],cwd=d,capture_output=True,timeout=3)
        vm=page.evaluate('''([hex,assets])=>{const m=new BlockCPU(hex);m.assets=new Map(assets.map(([n,b])=>[n,Uint8Array.from(b)]));m.run(3000000);return [m.exit,m.handles.size,m.output]}''',[image,data])
        assert vm==[expected,0,win.stdout.decode().replace('\r','')] and win.returncode==expected,(vm,win.returncode);codes.append(expected)
    return codes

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
            try:report=run(page,base,'parcel',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            report['errors']=invalid(page,exe,base);print('invalid',report['errors'],flush=True);report['packs']=[]
            for label,folder,color,heights in [('default',SOURCE.parent,(255,181,85),(312,326)),('violet',SOURCE.parent/'violet',(166,136,242),(288,300))]:
                win=native(exe,folder);print('native',label,win,flush=True)
                vm=live(page,exe,folder,label);print('vm',label,vm,flush=True)
                assert vm==win and win[0]==color and win[1][-1]=='END 3 1344'
                for i,h in enumerate(heights):assert any(row.startswith(f'LAND {i} ') and row.endswith(' '+str(h)) for row in win[1]),win
                assert hashlib.sha256(exe.read_bytes()).hexdigest()==report['sha256']
                report['packs'].append(dict(name=label,color=color,heights=heights,events=win[1],matched=True))
                dest=OUT if label=='default' else OUT/label;dest.mkdir(exist_ok=True)
                for n in FILES:shutil.copyfile(folder/n,dest/n)
                shutil.copyfile(exe,dest/'Parcel.exe')
            shutil.copyfile(base/'files/main.s',OUT/'parcel.s');shutil.copyfile(base/'out/trace.json',OUT/'trace.json')
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
