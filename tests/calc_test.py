"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/calc'
SOURCE=ROOT/'examples/calc/main.cpp'


INITIAL='Integer calculator'
CASES=[('24','6',10,'30'),('6','19',11,'-13'),('-17','4',13,'-4'),('10','0',13,'Cannot divide by zero'),('abc','2',10,'Enter -9999 to 9999'),('10000','1',11,'Enter -9999 to 9999'),('7','8',14,'Choose an operation'),('123','45',12,'5535')]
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
            def ctrl(i):
                h=u.GetDlgItem(hwnd,i);assert h,i
                return wt.HWND(h)
            def text(i):
                buf=c.create_unicode_buffer(128);u.SendMessageW(ctrl(i),13,128,c.addressof(buf));return buf.value
            for a,b,cmd,want in CASES:
                for i,val in [(1,a),(2,b)]:
                    buf=c.create_unicode_buffer(val);u.SendMessageW(ctrl(i),12,0,c.addressof(buf))
                u.SendMessageW(ctrl(cmd),245,0,0);got=text(20);print('native',cmd,got,flush=True);assert got==want,(cmd,got,want)
                if cmd==14:assert text(1)==text(2)==''
                output.append(got)
            assert u.PostMessageW(hwnd,16,0,0);assert proc.wait(timeout=4)==0
            return output
        finally:
            if proc.poll() is None:proc.kill()

def live(page):
    page.wait_for_function("lab.cpu.status==='window'");canvas=page.locator('canvas[data-compiler-stage]');rect=canvas.bounding_box()
    def click(x,y):canvas.click(position={'x':rect['width']*x/640,'y':rect['height']*y/360})
    def text(i):return page.evaluate('i=>lab.cpu.window.children.find(c=>c.id===i).text',i)
    output=[]
    for a,b,cmd,want in CASES:
        click(220,164)
        for i,val in [(1,a),(2,b)]:
            if i==2:page.keyboard.press('Tab')
            page.keyboard.press('Control+a');page.keyboard.type(val);assert text(i)==val,(i,text(i),val)
        click(185+65*(cmd-10),212)
        got=text(20);print('VM',cmd,got,flush=True);assert got==want,(cmd,got,want)
        if cmd==14:assert text(1)==text(2)==''
        output.append(got)
    png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
    (OUT/'stage.png').write_bytes(base64.b64decode(png));click(484,103)
    page.wait_for_function("lab.cpu.status==='exited'",timeout=3500);assert page.evaluate('lab.cpu.exit')==0
    return output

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
            try:report=run(page,base,'calc',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            vm=live(page);win=native(exe);assert vm==win
            report.update(cases=CASES,vm=vm,native=win,matched=True)
            for path,name in [(exe,'Calc.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','calc.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
