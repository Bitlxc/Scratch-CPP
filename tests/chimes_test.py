"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/chimes'
SOURCE=ROOT/'examples/chimes/main.cpp'


from PIL import Image
import io
INITIAL='Sky Chimes'
import struct

TITLES={'loss':'Retry','demo':'Clear'}
def native(exe,folder,mode):
    u=c.WinDLL('user32');cb=c.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    u.GetDlgItem.restype=wt.HWND
    def window(title,enabled=True,hold=None):
        found=[]
        @cb
        def find(hwnd,_):
            pid=wt.DWORD();h=wt.HWND(hwnd);u.GetWindowThreadProcessId(h,c.byref(pid))
            if pid.value==proc.pid and u.IsWindowVisible(h):
                s=c.create_unicode_buffer(200);u.GetWindowTextW(h,s,200)
                if s.value==title and (not enabled or u.IsWindowEnabled(h)):found.append(h)
            return True
        end=time.monotonic()+32
        while time.monotonic()<end and proc.poll() is None:
            u.EnumWindows(find,0)
            if found:return found[0]

            time.sleep(.04)
        raise AssertionError((title,proc.poll()))
    u.SendMessageW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM];u.SendMessageW.restype=wt.LPARAM
    with subprocess.Popen([str(exe)],cwd=folder,stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            hwnd=window(INITIAL)
            def press(key):
                u.SendMessageW(hwnd,256,key,1);u.SendMessageW(hwnd,257,key,0)
            time.sleep(.14)
            press(80 if mode=='demo' else 32)
            if mode=='loss':
                press(32);window(INITIAL+' - Paused');press(32)
            window(INITIAL+' - '+TITLES[mode])
            u.PostMessageW(hwnd,16,0,0);out=proc.communicate(timeout=4)[0].decode().splitlines()
            print('native',mode,out,flush=True);assert proc.returncode==0;return out
        finally:
            if proc.poll() is None:
                proc.kill();print('interrupted',proc.communicate()[0],flush=True)

def live(page,mode):
    if mode!='loss':page.evaluate('lab.start(lab.image)')
    page.wait_for_function("lab.cpu.status==='window' && lab.cpu.blits>0",timeout=4000)
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        im=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB');im.save(OUT/(name+'.png'));return im
    if mode=='loss':
        snap('stage');page.keyboard.press('Space');page.keyboard.press('Space')
        page.wait_for_function("lab.cpu.window.title.endsWith('Paused')",timeout=5000);snap('paused')
        page.keyboard.press('Space')
    else:
        page.keyboard.press('p');page.wait_for_function("lab.cpu.output.includes('SAVE')",timeout=12000);snap('play')
    page.wait_for_function('title=>lab.cpu.window.title===title',arg=INITIAL+' - '+TITLES[mode],timeout=40000)
    snap(mode)
    assert page.evaluate('[...lab.cpu.allocs.values()]')==[144]
    out=page.evaluate('lab.cpu.output').splitlines();print('vm',mode,out,flush=True)
    page.keyboard.press('Escape');page.wait_for_function("lab.cpu.status==='exited'",timeout=4000)
    resources=page.evaluate('[lab.cpu.allocs.size,lab.cpu.handles.size,[...lab.cpu.objects.keys()]]')
    assert resources==[0,0,[100,105,107]],resources
    return out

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

            reflect=(ROOT/'examples/reflect40/main.cpp').read_text(encoding='utf8')
            assert reflect.split('struct Vec',1)[1].split('int main()',1)[0]==SOURCE.read_text(encoding='utf8').split('struct Vec',1)[1].split('struct Orb',1)[0]
            expected='3 -4 -3 4\n-3 -4 5 1 1\n1\n'
            physics=run(page,base,'reflect40',reflect,expected,0)
            page.wait_for_function("lab.cpu.status==='exited'",timeout=4000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            shutil.copyfile(SOURCE,src)
            try:report=run(page,base,'chimes',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            print(report,flush=True);report.update(reflection=physics,runs={})
            cases={'loss':['FIRST 2 19','END 3 3 0 0 0 60'],'demo':['FIRST 2 19','SAVE 2','END 2 12 1 9 5 653']}
            for mode,expected in cases.items():
                win=native(exe,base/'out',mode);vm=live(page,mode);assert vm==win==expected,(win,vm)
                report['runs'][mode]=vm
            report.update(vm_heap_bytes=144,vm_live_after_close=0)
            for path,name in [(exe,'Chimes.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','chimes.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
