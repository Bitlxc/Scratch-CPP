"""Scratch-built CSV filter. Compare independently parsed records and both PE runtimes."""
import csv,io,json,tempfile,shutil,os,subprocess,hashlib
from pathlib import Path
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
SOURCE=ROOT/'examples/csv42'
OUT=ROOT/'out/csv42'

def cases():
    base=SOURCE/'spectrum'
    fixtures=sorted((base/'csvs').glob('*.csv'));assert len(fixtures)==12
    for f in fixtures:
        gold=json.loads((base/'json'/(f.stem+'.json')).read_text(encoding='utf8'))
        yield f.stem,f.read_bytes(),0,gold
    yield 'sample',(SOURCE/'sample.csv').read_bytes(),0,None
    yield 'empty_file',b'',0,None
    yield 'trailing',b'a,b,\n,,\n"",,,',0,None
    yield 'controls',b'a,\x00b\t\\c\n',0,None
    yield 'wide',b','.join(str(i).encode() for i in range(400))+b'\n',0,None
    yield 'large',('"'+('中文😀,x""'*1200)+'",001\n').encode(),0,None
    yield 'many_rows',b'9,8,7\n'*600,0,None
    yield 'unterminated',b'a,b\n1,"bad',2,None
    yield 'after_quote',b'a,b\n1,"ok"junk',4,None

def guest(page,exe,data):
    return page.evaluate('''([hex,text])=>{
        lab.start(hex,false);const v=lab.cpu;let output='';v.stdoutSink=s=>{output+=s};
        const chars=Array.from(text),size=chars.length<200?1:511;
        function drive(){do{v.run(50000)}while(v.status==='running'&&v.steps<50000000);}
        for(let i=0;i<chars.length;i+=size){
            if(v.status==='exited')break;
            v.feed(chars.slice(i,i+size).join(''),false);drive();
            if(!['input','exited'].includes(v.status))throw Error(v.status+': '+v.error);
        }
        v.feed('',true);drive();
        if(v.status!=='exited'||v.allocs.size||v.handles.size)throw Error(v.status+' '+v.error+' live='+v.allocs.size);
        return [output,v.exit,v.steps,v.growths];
    }''',[exe.read_bytes().hex(),data.decode('utf8')])

def check(page,exe,key,data,rc,gold):
    p=subprocess.run([str(exe)],cwd=exe.parent,input=data,capture_output=True,timeout=8)
    native=p.stdout.replace(b'\r\n',b'\n');text,exitcode,steps,growths=guest(page,exe,data)
    assert exitcode==p.returncode==rc,(key,p.returncode,exitcode,rc)
    assert native==text.encode('latin1'),(key,native[:80],text[:80])
    rows=[json.loads(s) for s in native.split(b'\n') if s]
    reference=list(csv.reader(io.StringIO(data.decode().replace('\r\n','\n').replace('\r','\n'),newline=''),strict=True)) if not rc else [['a','b']]
    assert rows==reference,(key,str(rows)[:200],str(reference)[:200])
    verdict='python-csv' if not rc else 'invalid record withheld'
    if gold is not None:
        got=[dict(zip(rows[0],r,strict=True)) for r in rows[1:]]
        if key=='location_coordinates':
            assert len(got)==1 and list(got[0])==list(gold)
            assert [k for k in gold if got[0][k]!=gold[k]]==['Contact Phone Number']
            verdict='upstream phone mismatch; matched input via python-csv'
        else:
            gold=[{k:v.replace('\r\n','\n') for k,v in row.items()} for row in gold]
            assert got==gold,(key,got,gold);verdict='spectrum + python-csv'
    if key=='sample':(OUT/'sample.jsonl').write_bytes(native)
    print('PASS',key,len(rows),verdict,flush=True)
    return dict(exit=rc,records=len(rows),steps=steps,growths=growths,live_after_exit=0,windows_vm_equal=True,reference=verdict)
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
            try:report=run(page,base,'csv42',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            report['checks']={}
            for key,data,rc,gold in cases():report['checks'][key]=check(page,exe,key,data,rc,gold)
            for path,name in [(exe,'CsvToJsonl.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','csv.s')]:shutil.copyfile(path,OUT/name)
            assert hashlib.sha256((OUT/'CsvToJsonl.exe').read_bytes()).hexdigest()==report['sha256']
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print(report['bytes'],report['code'],report['checks']['large'])
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
