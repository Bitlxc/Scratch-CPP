"""Compile in the editor, then operate only windows owned by the test child."""
import base64,ctypes as c,hashlib,json,os,shutil,subprocess,tempfile,time
from ctypes import wintypes as wt
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/atlas'
SOURCE=ROOT/'examples/atlas/main.cpp'


from PIL import Image
import io
INITIAL='Cloud Atlas'
import struct

def exercise(click,mode):
    def cell(x,y):click(45+x*50,83+y*50)
    def tool(i):click(810,77+43*i)
    def cmd(i):click(85+i*154,440)
    if mode=='edit':
        click(55,25) # level 2
        for _ in range(14):click(260,25)
        tool(4);cell(11,2) # global column 25
        click(55,25);cmd(0);cmd(2);cmd(3) # undo across levels, save B
        cmd(1);cmd(2);cmd(3) # redo, save A
    elif mode=='locked':
        tool(7);cell(5,5);cmd(5)
    elif mode=='enemy':cmd(5)
    elif mode=='corrupt':
        cell(0,0);cmd(4);cmd(2);cmd(3) # failed load must preserve the edit
    else:cmd(4)

TITLES={'locked':'Locked','enemy':'Retry','clear':'Clear'}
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
        end=time.monotonic()+17
        while time.monotonic()<end and proc.poll() is None:
            u.EnumWindows(find,0)
            if found:return found[0]
            if hold is not None:u.SendMessageW(hold,256,68,1)
            time.sleep(.04)
        raise AssertionError((title,proc.poll()))
    u.SendMessageW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM];u.SendMessageW.restype=wt.LPARAM
    with subprocess.Popen([str(exe)],cwd=folder,stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            hwnd=window(INITIAL)
            def press(key):
                u.SendMessageW(hwnd,256,key,1);u.SendMessageW(hwnd,257,key,0)
            time.sleep(.14)
            def send(code,x,y):u.SendMessageW(hwnd,code,0 if code==514 else 1,x+(y<<16))
            def click(x,y):send(513,x,y);send(514,x,y)
            exercise(click,mode)
            if mode in TITLES:
                if mode=='clear':press(80)
                else:u.SendMessageW(hwnd,256,68,1)
                window(INITIAL+' - '+TITLES[mode],hold=hwnd if mode!='clear' else None)
                if mode=='clear':press(69);click(85+154*2,440);click(85+154*3,440)
            u.PostMessageW(hwnd,16,0,0);out=proc.communicate(timeout=4)[0].decode().splitlines()
            print('native',mode,out,flush=True);assert proc.returncode==0;return out
        finally:
            if proc.poll() is None:
                proc.kill();print('interrupted',proc.communicate()[0],flush=True)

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
    if mode in TITLES:
        if mode=='clear':page.keyboard.press('p')
        else:page.keyboard.down('d')
        if mode=='clear':
            page.wait_for_function("lab.cpu.output.includes('OPEN 2')",timeout=20000);snap('scroll')
        page.wait_for_function('title=>lab.cpu.window.title===title',arg=INITIAL+' - '+TITLES[mode],timeout=20000)
        page.keyboard.up('d');snap(mode)
        if mode=='clear':page.keyboard.press('e');click(85+154*2,440);click(85+154*3,440)
    else:snap(mode)
    assert page.evaluate('[...lab.cpu.allocs.values()]')==[2352,224 if mode in TITLES else 112]
    out=page.evaluate('lab.cpu.output').splitlines();print('vm',mode,out,flush=True)
    page.keyboard.press('Escape');page.wait_for_function("lab.cpu.status==='exited'",timeout=4000)
    resources=page.evaluate('[lab.cpu.allocs.size,lab.cpu.handles.size,[...lab.cpu.objects.keys()]]')
    assert resources==[0,0,[100,105,107]],resources
    return out

def saved(page,folder,key):
    name='atlas'+key+'.sav';data=(folder/name).read_bytes()
    raw=page.evaluate('n=>localStorage.getItem(lab.cpu.prefix+n)',name)
    assert raw is not None and raw.encode('latin1')==data,name
    magic,version,count,total,*cells=struct.unpack('<396i',data)
    assert (magic,version,count)==(302807,1,392)
    check=30
    for i,x in enumerate(cells,1):check=(check*131+x*i)%1000003
    assert total==check
    return cells,data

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
            probe=(ROOT/'examples/pointer32/main.cpp').read_text(encoding='utf8')
            pointer=run(page,base,'pointer32',probe,'9225 10275\n',0)
            page.wait_for_function("lab.cpu.status==='exited'",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==['9225 10275\n',0]
            print('pointer32',pointer,flush=True)
            life=(ROOT/'examples/method33/main.cpp').read_text(encoding='utf8')
            expected='C7\n'*4+'21 23\nD3\nD2\nD1\n24\nD4\n'
            methods=run(page,base,'method33',life,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('D4')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('method33',methods,flush=True)
            ctor=(ROOT/'examples/constructor34/main.cpp').read_text(encoding='utf8')
            expected='81185 81405 81295\n60865 81405 81955\n'
            constructors=run(page,base,'constructor34',ctor,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('81955')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('constructor34',constructors,flush=True)
            invalid=[]
            for key,init,reason in [('duplicate','x(1),x(2)','重复的成员初始化'),('unknown','missing(2)','构造初值指向未知字段')]:
                source='struct Bad { int x; Bad():'+init+'{} }; int main(){Bad b;return 0;}'
                invalid.append(run(page,base,key,source,None,reason))
            overload_src=(ROOT/'examples/overload35/main.cpp').read_text(encoding='utf8')
            expected='100 302 500\n1507 1507 2507\n100 3507 1500\n'
            overload=run(page,base,'overload35',overload_src,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('3507')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('overload35',overload,flush=True)
            for key,source,reason in [
                ('ambiguous','struct T { int x; T(){} T(int v=0){} }; int main(){T a;return 0;}','构造重载参数个数冲突'),
                ('no_default','struct T { int x; T(int v):x(v){} }; int main(){T* a=new T[2];delete[] a;return 0;}','没有匹配的构造函数'),
                ('move_only','struct T { int x; T(){} T(T&& src):x(src.x){} }; int main(){T a;T b(a);return 0;}','声明移动构造后需要显式复制构造')]:
                invalid.append(run(page,base,key,source,None,reason))
            assign_src=(ROOT/'examples/assign36/main.cpp').read_text(encoding='utf8')
            expected='1507 3507 507\n3507 4507 500 6507\n8517 4500 6507\n'
            assignment=run(page,base,'assign36',assign_src,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('8517')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('assign36',assignment,flush=True)
            bad_ops=[]
            for key,source,reason in [
                ('no_add','struct T {int x;}; int main(){T a;a+=2;return 0;}','没有匹配的 operator+='),
                ('copy_deleted','struct T {int x;T& operator=(T&& s){x=s.x;return *this;}}; int main(){T a;T b;a=b;return 0;}','缺少可用的复制赋值运算符'),
                ('duplicate_add','struct T {int x;T& operator+=(int n){return *this;} T& operator+=(int v){return *this;}}; int main(){return 0;}','重复的结构体运算符')]:
                bad_ops.append(run(page,base,key,source,None,reason))
            vector_src=(ROOT/'examples/vectors37/main.cpp').read_text(encoding='utf8')
            expected='9 -8 19 2\n1 1 0\n'
            vectors=run(page,base,'vectors37',vector_src,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('9 -8')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('vectors37',vectors,flush=True)
            for key,source,reason in [
                ('bad_sum','struct T {int x;}; int main(){T a;T b;T c=a+b;return 0;}','缺少匹配的结构体二元运算符'),
                ('mixed_sum','struct T {int x;}; int main(){T a;T c=a+1;return 0;}','二元运算需要同类型结构体'),
                ('bad_return','struct T {int x;}; T f(){return 7;} int main(){T a=f();return 0;}','返回结构体类型不匹配')]:
                bad_ops.append(run(page,base,key,source,None,reason))
            motion_src=(ROOT/'examples/motion38/main.cpp').read_text(encoding='utf8')
            expected='6.75 3.375 1\n144 72 1.5\n'
            motion=run(page,base,'motion38',motion_src,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('144 72')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            peak=page.evaluate("vm.runtime.getTargetForStage().variables['v返回区峰值'].value")
            assert 0<peak<=168,peak
            motion['temporary_peak_bytes']=peak
            print('motion38',motion,flush=True)
            vec=motion_src.split('int main()')[0]
            for key,body,reason in [
                ('bad_scale','Vec a;Vec b=a*a;','向量乘除需要数值标量'),
                ('frame_limit','Vec a;Vec b=a'+('*2'*88)+';','局部变量和临时返回区超过 2048 字节')]:
                bad_ops.append(run(page,base,key,vec+'int main(){'+body+'return 0;}',None,reason))
            print('rejected',bad_ops[-2:],flush=True)
            sweep_src=(ROOT/'examples/sweep39/main.cpp').read_text(encoding='utf8')
            assert sweep_src.split('struct Vec',1)[1].split('int main()',1)[0]==SOURCE.read_text(encoding='utf8').split('struct Vec',1)[1].split('Vec screenPosition',1)[0]
            expected='5 5 1 1\n1 1 0 1 0 0\n'
            sweep=run(page,base,'sweep39',sweep_src,expected,0)
            page.wait_for_function("lab.cpu.status==='exited' && lab.cpu.output.includes('1 1 0 1 0 0')",timeout=5000)
            assert page.evaluate('[lab.cpu.output,lab.cpu.allocs.size]')==[expected,0]
            print('sweep39',sweep,flush=True)
            shutil.copyfile(SOURCE,src)
            try:report=run(page,base,'atlas',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-5):j+5],flush=True)
            print(report,flush=True)
            report.update(sweep39=sweep,motion38=motion,vectors37=vectors,assign36=assignment,invalid_operators=bad_ops,overload35=overload,constructor34=constructors,invalid_initializers=invalid[:2],invalid_constructors=invalid[2:])
            report['method33']=methods;report['pointer32']=pointer;report['runs']={};folder=base/'out'
            cases={'edit':[], 'locked':['POOL 2 4','PATROL 1 3 775 1093','BLOCK 1 10'], 'enemy':['POOL 2 4','PATROL 1 3 775 1093','OPEN 1','END 3 1 1'],
                   'clear':['POOL 2 4','PATROL 1 3 775 1093','OPEN 1','FLAG 1 2','PATROL 2 3 575 993','OPEN 2','FLAG 2 4','END 2 2 4'],
                   'corrupt':['LOAD ERROR 6']}
            for mode,expected in cases.items():
                if mode=='corrupt':
                    bad=bytearray(original);bad[16]^=1
                    (folder/'atlasA.sav').write_bytes(bad)
                    page.evaluate("v=>localStorage.setItem(lab.cpu.prefix+'atlasA.sav',v)",bad.decode('latin1'))
                win=native(exe,folder,mode);vm=live(page,mode);assert vm==win==expected,(win,vm)
                report['runs'][mode]=vm
                if mode=='edit':
                    edited,original=saved(page,folder,'A');plain,b=saved(page,folder,'B')
                    assert plain[277]==0 and edited[277]==5
                    assert [i for i in range(392) if plain[i]!=edited[i]]==[277]
                    report['slots']={k:hashlib.sha256(d).hexdigest() for k,d in [('A',original),('B',b)]}
                if mode=='clear':assert saved(page,folder,'B')[1]==original
                if mode=='corrupt':assert saved(page,folder,'B')[0]==[1]+plain[1:]
            report.update(vm_heap_bytes=2576,patrol_capacity=4,vm_live_after_close=0,save_bytes=1584)
            for path,name in [(exe,'Atlas.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','atlas.s')]:shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
