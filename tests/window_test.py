"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/window'
SOURCE=ROOT/'examples/window/main.cpp'


INITIAL='Signal - click inside the window'
CHANGED='Signal received - press Esc to close'
EXPECTED='CLICK\nKEEP\nDESTROY\n'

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
    def choose(button):
        hwnd=window('Confirm exit');b=u.GetDlgItem(hwnd,button);assert b
        assert u.PostMessageW(wt.HWND(b),0xf5,0,0)
        end=time.monotonic()+3
        while u.IsWindow(hwnd) and time.monotonic()<end:time.sleep(.03)
        assert not u.IsWindow(hwnd)
    with subprocess.Popen([str(exe)],stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            hwnd=window(INITIAL)
            assert u.PostMessageW(hwnd,513,1,100|(70<<16))
            assert window(CHANGED).value==hwnd.value
            assert u.PostMessageW(hwnd,16,0,0);choose(7)
            assert window(CHANGED).value==hwnd.value
            assert u.PostMessageW(hwnd,256,27,1);choose(6)
            out=proc.communicate(timeout=4)[0].decode().replace('\r\n','\n')
            return [proc.returncode,out]
        finally:
            if proc.poll() is None:proc.kill()

def live(page):
    def wait(expr):page.wait_for_function(expr,timeout=4500)
    def snap(name):
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        (OUT/name).write_bytes(base64.b64decode(png))
    wait("lab.cpu.status==='window'")
    assert page.evaluate('[lab.cpu.window.width,lab.cpu.window.height,lab.cpu.window.title]')==[760,380,INITIAL]
    canvas=page.locator('canvas[data-compiler-stage]');rect=canvas.bounding_box()
    def click(x,y):canvas.click(position={'x':rect['width']*x/640,'y':rect['height']*y/360})
    steps=page.evaluate('lab.cpu.steps');page.wait_for_timeout(120);assert page.evaluate('lab.cpu.steps')==steps
    click(320,190);wait("lab.cpu.window.title.startsWith('Signal received')")
    assert page.evaluate('lab.cpu.window.title')==CHANGED
    snap('stage.png');click(494,113);wait("lab.cpu.status==='dialog'");snap('confirm.png')
    page.keyboard.press('ArrowRight');page.keyboard.press('Enter');wait("lab.cpu.status==='window'")
    assert page.evaluate('lab.cpu.window.visible && lab.cpu.output.includes("KEEP")')
    page.keyboard.press('Escape');wait("lab.cpu.status==='dialog'");page.keyboard.press('Enter')
    wait("lab.cpu.status==='exited'");assert page.evaluate('!lab.cpu.window.visible && lab.cpu.callbackFrames.length===0')
    return page.evaluate('[lab.cpu.exit,lab.cpu.output]')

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
            shutil.copyfile(SOURCE,src)
            try:report=run(page,base,'window',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,page.evaluate('[lab.cpu.status,lab.cpu.error,lab.cpu.window,vm.runtime.renderer.useHighQualityRender]'),flush=True)
            vm=live(page);print('VM',vm,flush=True)
            win=native(exe);print('Windows',win,flush=True)
            assert vm==win==[23,EXPECTED]
            report.update(vm=vm,native=win,matched=True,actions=['click','close','no','escape','yes'])
            for path,name in [(exe,'Window.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','window.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
