"""Compile in the editor, then operate only dialogs owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/dialog'
SOURCE=ROOT/'examples/dialog/main.cpp'

def native(exe,choice):
    u=c.WinDLL('user32'); cb=c.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    u.GetDlgItem.restype=wt.HWND
    def click(title,button):
        windows=[]
        @cb
        def find(hwnd,_):
            pid=wt.DWORD();u.GetWindowThreadProcessId(wt.HWND(hwnd),c.byref(pid))
            if pid.value==p.pid:
                text=c.create_unicode_buffer(128);u.GetWindowTextW(wt.HWND(hwnd),text,128)
                if text.value==title and u.IsWindowVisible(wt.HWND(hwnd)):windows.append(hwnd)
            return True
        end=time.monotonic()+5
        while time.monotonic()<end and p.poll() is None:
            windows.clear();u.EnumWindows(find,0)
            if windows:
                hwnd=wt.HWND(windows[0])
                if button==1:
                    # Closing an OK-only message box also returns IDOK.
                    assert u.PostMessageW(hwnd,0x10,0,0)
                    return
                control=u.GetDlgItem(hwnd,button)
                if control and u.IsWindowEnabled(wt.HWND(control)):
                    assert u.PostMessageW(wt.HWND(control),0xf5,0,0)
                    return
            time.sleep(.04)
        raise RuntimeError((title,button,p.poll()))
    with subprocess.Popen([str(exe)],stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        try:
            click('Night Shift',choice)
            if choice==6:click('Launch',1)
            out=p.communicate(timeout=4)[0].decode();return p.returncode,out
        finally:
            if p.poll() is None:p.kill()

def live(page,exe,choice):
    if choice!=6:page.evaluate('hex=>lab.start(hex)',exe.read_bytes().hex())
    def wait(expr):page.wait_for_function(expr,timeout=5000)
    wait("lab.cpu?.status==='dialog' && lab.cpu.dialog.title==='Night Shift'")
    assert page.evaluate("vm.runtime.renderer.useHighQualityRender && lab.terminal.hitBoxes.length===3 && lab.cpu.dialog.body.includes('checkpoint')")
    if choice==6:
        png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
        (OUT/'stage.png').write_bytes(base64.b64decode(png))
        canvas=page.locator('canvas[data-compiler-stage]');rect=canvas.bounding_box()
        canvas.click(position={'x':rect['width']*.46,'y':rect['height']*.675})
        wait("lab.cpu.dialog?.title==='Launch'")
        page.keyboard.press('Enter')
    elif choice==7:
        page.keyboard.press('ArrowRight');page.keyboard.press('Enter')
    else:page.keyboard.press('Escape')
    wait("lab.cpu.status==='exited'")
    return tuple(page.evaluate('[lab.cpu.exit,lab.cpu.output]'))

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
            try:report=run(page,base,'dialog',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,page.evaluate('[lab.cpu.status,lab.cpu.error,lab.cpu.dialog,vm.runtime.renderer.useHighQualityRender]'),flush=True)
            report['cases']=[]
            for choice,expect in [(6,'LAUNCH'),(7,'STAY'),(2,'CANCEL')]:
                vm=live(page,exe,choice);print('VM',vm,flush=True)
                win=native(exe,choice);print('Windows',win,flush=True)
                assert vm==win==(choice,expect)
                report['cases'].append(dict(choice=choice,output=expect,matched=True))
            for path,name in [(exe,'Dialog.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','dialog.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
