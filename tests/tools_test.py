"""Non-game acceptance: same Scratch-built PE on Windows and in TurboWarp's BlockCPU."""
import hashlib,json,os,shutil,subprocess,tempfile
from pathlib import Path
from PIL import Image
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run

OUT=ROOT/'out/tools41'
SOURCE=ROOT/'examples/tools41'

def digest(data):return hashlib.sha256(data).hexdigest()

def vm_stdout(page,exe,src):
    script='''([hex,text])=>{
        lab.start(hex,false);
        const cpu=lab.cpu, chunks=[];
        let buf='';
        cpu.stdoutSink=s=>{buf+=s;if(buf.length>=8192){chunks.push(buf);buf=''}};
        for(let i=0;i<text.length;i+=1024){
            cpu.feed(text.slice(i,i+1024),false);
            do{cpu.run(100000)}while(cpu.status==='running'&&cpu.steps<40000000);
            if(cpu.status!=='input')throw Error(cpu.status+': '+cpu.error);
        }
        cpu.feed('',true);
        do{cpu.run(100000)}while(cpu.status==='running'&&cpu.steps<40000000);
        if(cpu.status!=='exited'||cpu.exit!==0||cpu.allocs.size||cpu.handles.size)throw Error(cpu.status+': '+cpu.error+' steps '+cpu.steps);
        chunks.push(buf);return [chunks.join(''),cpu.steps,cpu.output.length];
    }'''
    text,steps,tail=page.evaluate(script,[exe.read_bytes().hex(),src.decode('utf8')])
    return text.encode('latin1'),steps,tail

def checks(name):
    if name=='gradient':
        yield 'ppm',b'',b'P3\n256 256\n255\n'+b''.join(f'{x} {y} 0\n'.encode() for y in range(256) for x in range(256))
        return
    for key,data in [('empty',b''),('mixed',b'a\tbb\tccc\n\tend'),('aligned',b'abcdefgh\tX\n\n'),('utf8','中文\t工具\n'.encode()),('long',b'ab\t c\n'*2400)]:
        if name=='wc':expected=f'{data.count(bytes([10]))} {len(data.split())} {len(data)}\n'.encode()
        else:expected=data.expandtabs(8)
        yield key,data,expected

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
            for name in ['wc','expand','gradient']:
                shutil.copyfile(SOURCE/(name+'.cpp'),src)
                if name=='gradient':assert digest(src.read_bytes())=='9a5a9de51114a1148a4eff03042e6ad0f0045847e64433f656b6ed2a742ce548'
                try:result=run(page,base,name,None,None,None)
                finally:
                    state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标']
                    print(name,state['状态'],state['Token'][max(0,j-6):j+5],flush=True)
                result.update(source_sha256=digest(src.read_bytes()),checks={})
                for key,data,expected in checks(name):
                    p=subprocess.run([str(exe)],cwd=base/'out',input=data,capture_output=True,timeout=9)
                    native=p.stdout.replace(b'\r\n',b'\n')
                    assert p.returncode==0 and native==expected,(name,key,p.returncode,native[:90],expected[:90])
                    guest,steps,tail=vm_stdout(page,exe,data)
                    assert guest==expected,(name,key,guest[:90],len(guest),expected[:90])
                    result['checks'][key]=dict(bytes=len(guest),sha256=digest(guest),steps=steps,terminal_chars=tail,windows=True,vm=True)
                    print('PASS',key,len(guest),steps,flush=True)
                    if key=='ppm':
                        (base/'out/gradient.ppm').write_bytes(native)
                        with Image.open(base/'out/gradient.ppm') as im:
                            assert im.size==(256,256) and im.mode=='RGB'
                            im.save(base/'out/gradient.png')
                        for ext in ['png','ppm']:shutil.copyfile(base/('out/gradient.'+ext),OUT/('gradient.'+ext))
                for path,ext in [(exe,'.exe'),(base/'files/main.s','.s'),(base/'out/trace.json','.json')]:shutil.copyfile(path,OUT/(name+ext))
                report[name]=result
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
