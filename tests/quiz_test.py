from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import tempfile,shutil,subprocess,hashlib,json,ctypes,re,threading
D=ROOT/'examples/quiz';OUT=ROOT/'out/quiz'
def play(exe,page):
    # Solve the actual generated expression; Windows and VM may have different RNG seeds.
    reports=[]
    for platform in ('Windows','TurboWarp'):
        proc=None;timer=None;history=[]
        if platform=='Windows':
            proc=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
            timer=threading.Timer(14,proc.kill);timer.start()
        def prompt(end,key=None):
            if proc:
                if key is not None:proc.stdin.write((str(key)+'\n').encode());proc.stdin.flush()
                block=bytearray()
                if end:
                    while not block.endswith(end.encode()):
                        c=proc.stdout.read(1)
                        if not c:raise RuntimeError((proc.poll(),block[-270:]))
                        block+=c
                else:block=proc.stdout.read()
                text=block.decode().replace('\r','')
            else:
                text=page.evaluate(r"key=>{const c=lab.cpu;const pos=key===null?0:c.output.length;if(key!==null){c.feed(String(key)+'\n');c.run(5000000)}lab.refresh();if(c.error)throw Error(c.error);return c.output.slice(pos)}",key)
                assert not end or text.endswith(end),(end,text[-360:])
            history.append(dict(input=key,output=text));return text
        try:
            prompt('5:mix) ')
            for op,level,points in [(1,1,4),(2,2,0),(3,3,2),(4,1,4),(5,4,3)]:
                if op==1:prompt('5:mix) ',9)
                prompt('4:mix) ',op);prompt('(1/10) ',level);text=prompt('= ',4)
                for i in range(4):
                    m=re.search(r'(\d+)\s*([+*/-])\s*(\d+)\s*=\s*$',text);assert m,text
                    a,b=int(m[1]),int(m[3]);symbol=m[2];answer={'+':a+b,'-':a-b,'*':a*b,'/':a//b}[symbol]
                    text=prompt('= ' if i<3 else '(y/n) ',answer+(i>=points));assert ('Right Answer' if i<points else 'Wrong Answer') in text,text
                assert ('PASS' if points>2 else 'FAIL') in text and re.search('Right Answers.*'+str(points),text) and re.search('Wrong Answers.*'+str(4-points),text),text
                if not proc and op==3:page.wait_for_timeout(170);page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
                prompt('5:mix) ' if op!=5 else '', 'y' if op!=5 else 'n')
            rc=proc.wait(timeout=3) if proc else page.evaluate('lab.cpu.exit');assert rc==0
            reports.append(dict(platform=platform,rounds=5,questions=20,exit=rc,history=history));print('PASS',platform,flush=True)
        finally:
            if timer:timer.cancel()
            if proc and proc.poll() is None:proc.kill();proc.wait()
    return reports

def main():
    ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(parents=True,exist_ok=True);meta=json.loads((D/'source.json').read_text())
    for n,h in meta['sha256'].items():assert hashlib.sha256((D/n).read_bytes()).hexdigest()==h
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        base=Path(td).resolve();src=base/'files';src.mkdir();dest=base/'out';dest.mkdir();s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,s)
        try:
            page.evaluate('vm.setCompilerOptions({enabled:true})');page.set_default_timeout(12000)
            for filename in ['items.cpp','game.cpp']:
                shutil.copyfile(D/filename,src/'main.cpp')
                try:report=run(page,base,filename,None,None,None)
                finally:
                    state=json.loads((dest/'trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(j-7,0):j+8],flush=True)
                exe=dest/'main.exe';data=exe.read_bytes();print(report,flush=True)
                if filename=='items.cpp':
                    r=subprocess.run([str(exe)],capture_output=True,timeout=5);print(r.returncode,r.stdout,flush=True);expected='Silver:45,Gilver:35,Flint:36\n40:Gilver:35\n';assert r.returncode==0 and r.stdout.decode().replace('\r\n','\n')==expected
                    assert page.evaluate('lab.cpu.output')==expected;inventory=report
            report.update(inventory=inventory,source=meta,game=play(exe,page))
            for f,n in [(exe,'Quiz.exe'),(dest/'trace.json','trace.json'),(src/'main.s','quiz.s'),(D/'LICENSE','LICENSE')]:shutil.copyfile(f,OUT/n)
            (OUT/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
        finally:browser.close();s.shutdown()
if __name__=='__main__':main()
