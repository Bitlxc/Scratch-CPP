from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import base64,tempfile,os,json,hashlib,subprocess,shutil,struct
OUT=ROOT/'out/db45'
SOURCE=ROOT/'examples/db45'

def verify(page,exe,report):
    names=['pocketA.sav','pocketB.sav']
    folder=exe.parent
    image=exe.read_bytes().hex()
    # Each call starts a new process and a new CPU on persistent, isolated storage.
    script='''([hex,input,names,damage])=>{
        const cpu=new BlockCPU(hex,localStorage);
        for(const [name,data] of Object.entries(damage))localStorage.setItem(cpu.prefix+name,atob(data));
        for(let i=0;i<input.length;i+=512){
            cpu.feed(input.slice(i,i+512),false);
            do{cpu.run(50000)}while(cpu.status==='running'&&cpu.steps<90000000);
            if(cpu.status!=='input')break;
        }
        cpu.feed('',true);
        do{cpu.run(50000)}while(cpu.status==='running'&&cpu.steps<90000000);
        if(cpu.status!=='exited'||cpu.handles.size||cpu.allocs.size)throw Error(cpu.status+' '+cpu.error+' heap='+cpu.allocs.size+' steps='+cpu.steps);
        const snapshots={};for(const name of names){const raw=localStorage.getItem(cpu.prefix+name);if(raw!==null)snapshots[name]=btoa(raw)}
        return [cpu.exit,cpu.output,snapshots,cpu.steps];
    }'''
    def files():return {n:(folder/n).read_bytes() for n in names if (folder/n).exists()}
    def session(key,commands,expected,rc=0,damage=None):
        damage=damage or {}
        for n,data in damage.items():(folder/n).write_bytes(data)
        before=files()
        p=subprocess.run([str(exe)],cwd=folder,input=commands.encode(),capture_output=True,timeout=8)
        native=p.stdout.decode().splitlines()
        assert (p.returncode,native)==(rc,expected),(key,p.returncode,native[:12],native[-6:],expected[-6:])
        code,text,snaps,steps=page.evaluate(script,[image,commands,names,{n:base64.b64encode(data).decode() for n,data in damage.items()}])
        assert (code,text.splitlines())==(rc,expected),(key,code,text[:100],text[-100:])
        after=files();assert {n:base64.b64decode(s) for n,s in snaps.items()}==after,key
        if rc or not any(s.startswith('COMMIT') for s in expected):assert after==before,key
        report['sessions'][key]=dict(exit=rc,steps=steps,commands=len(commands.splitlines()),equal=True,slots={n:hashlib.sha256(b).hexdigest() for n,b in after.items()})
        print('PASS',key,steps,flush=True)
    session('insert','P 7 91\nP -2 10\nP 3 15\nR -2 7\nC\nQ\n',
            ['READY 0 0','INSERT','INSERT','INSERT','-2 10','3 15','7 91','END','COMMIT 1'])
    a=files()[names[0]]
    session('restart','g 3\nP 3 -22\nD -2\nD 999\nN\nC\nC\nQ\n',
            ['READY 1 3','15','UPDATE','DELETED','MISS','2','COMMIT 2','COMMIT 2'])
    b=files()[names[1]];assert files()[names[0]]==a
    session('rollback','P 3 800\nQ\n',['READY 2 2','UPDATE','DISCARDED'])
    session('reopen','G 3\nG -2\nR 7 3\nN',['READY 2 2','-22','MISS','END','2'])
    session('malformed','P 1\nP 9999999999 1\nG 1oops\nD 1 2\n'+('X'*120)+'\nN\n',['READY 2 2']+['ERROR']*5+['2'])
    session('truncate','G -2\nG 3\nQ\n',['RECOVERED','READY 1 3','10','15'],damage={names[1]:b[:-1]})
    session('checksum','P 5 50\nC\nQ\n',['RECOVERED','READY 1 3','INSERT','COMMIT 2'],damage={names[1]:b[:-1]+bytes([b[-1]^1])})
    session('repaired','R 3 7\n',['READY 2 4','3 15','5 50','7 91','END'])
    session('both_invalid','P 9 9\nC\n',['CORRUPT'],2,{names[0]:b'broken',names[1]:b'bad'})
    # Start from a valid empty table and check the bound without quadratic insert order.
    empty=struct.pack('<5i',450123,1,1,0,0)
    h=317
    for x in empty[:16]:h=(h*131+x)%10000019
    empty=empty[:16]+struct.pack('<i',h)
    session('capacity',''.join(f'P {i} {i*3}\n' for i in range(4096))+'P 4096 1\nP 4095 -1\nC\nQ\n',
            ['READY 1 0']+['INSERT']*4096+['FULL','UPDATE','COMMIT 2'],damage={names[0]:empty,names[1]:empty})
    session('full_restart','N\nR 4093 4100\nQ\n',['READY 2 4096','4096','4093 12279','4094 12282','4095 -1','END'])
    report.update(capacity=4096,vm_live_after_exit=0)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    report={}
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        edge=Path(os.getenv('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe'
        browser=pw.chromium.launch(executable_path=str(edge)) if edge.is_file() else pw.chromium.launch()
        try:
            page=open_editor(browser,server);page.evaluate('vm.setCompilerOptions({enabled:true})')
            exe=base/'out/main.exe';src=base/'files/main.cpp'
            shutil.copyfile(SOURCE/'main.cpp',src)
            try:report=run(page,base,'db45',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            report['sessions']={}
            verify(page,exe,report)
            for path,name in [(exe,'PocketDB.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','pocket.s')]:shutil.copyfile(path,OUT/name)
            assert hashlib.sha256((OUT/'PocketDB.exe').read_bytes()).hexdigest()==report['sha256']
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print(report['bytes'],report['code'])
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
