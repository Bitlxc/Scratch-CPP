from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
import tempfile,os,json,subprocess,hashlib,shutil,sys
from pathlib import Path
SOURCE=ROOT/'examples/types47'
OUT=ROOT/'out/types47'
# Expected observations are constants, not inferred from either runtime.
CASES={"int_to_double":12,"negative_int_to_double":-8,"double_to_int":7,"negative_double_to_int":-4,"bool_nonzero":1,"bool_zero":0,"return_int":8,"return_negative":-3,"return_double":9,"mixed":26,"nested":77,"add_assign":3,"sub_assign":3,"mul_assign":3,"conditional_left_int":3,"conditional_left_double":1.5,"conditional_else":1.25,"branch_once":1}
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
            try:report=run(page,base,'types47',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            native=subprocess.run([str(exe)],cwd=exe.parent,capture_output=True,timeout=4)
            guest=page.evaluate('''hex=>{const v=new BlockCPU(hex);v.feed('',true);v.run(2000000);return [v.status,v.exit,v.output,v.error,v.allocs.size]}''',exe.read_bytes().hex())
            assert native.returncode==0 and guest[0]=='exited' and guest[1]==0 and guest[4]==0,guest
            win=native.stdout.decode().splitlines();vm=guest[2].splitlines()
            assert len(win)==len(vm)==len(CASES),(win,vm)
            report['checks']={k:dict(expected=v,windows=x,vm=y,passed=x==y==str(v)) for (k,v),x,y in zip(CASES.items(),win,vm)}
            bad=[k for k,row in report['checks'].items() if not row['passed']]
            report.update(failures=bad,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),compiler_sha256=hashlib.sha256((ROOT/'Compiler.sb3').read_bytes()).hexdigest())
            print('passed',len(CASES)-len(bad),'of',len(CASES),'failures',bad,'native',win,'vm',vm,flush=True)
            baseline='--baseline' in sys.argv
            (OUT/('baseline.json' if baseline else 'report.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
            if not baseline:
                assert not bad,bad
                for path,name in [(exe,'Types.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','control.s')]:shutil.copyfile(path,OUT/name)
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
