from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import tempfile,shutil,subprocess,hashlib,json,ctypes
D=ROOT/'examples/vault';OUT=ROOT/'out/vault'
def main():
    ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        base=Path(td).resolve();src=base/'files';src.mkdir();dest=base/'out';dest.mkdir();shutil.copyfile(D/'main.cpp',src/'main.cpp')
        s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,s)
        try:
            page.evaluate('vm.setCompilerOptions({enabled:true})')
            try:report=run(page,base,'vault',None,None,None)
            finally:
                state=json.loads((dest/'trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(j-7,0):j+8],flush=True)
            exe=dest/'main.exe';data=exe.read_bytes();print(report,flush=True);save=dest/'ember.sav';log=[]
            def check(name,keys,marker,rc=0):
                native=subprocess.run([str(exe)],cwd=dest,input=keys.encode(),capture_output=True,timeout=8)
                text=native.stdout.decode().replace('\r\n','\n');print(name,native.returncode,text[-135:],flush=True)
                vm=page.evaluate("([hex,keys])=>{let c=new BlockCPU(hex,localStorage);c.feed(keys,true);c.run(20000000);return {output:c.output,code:c.exit,error:c.error,steps:c.steps,key:c.prefix+'ember.sav'}}",[data.hex(),keys]);print('VM',vm.get('code'),vm['error'],vm['output'][-95:]);assert vm.get('code')==native.returncode==rc and vm['output']==text and marker in text,name
                log.append(dict(name=name,rc=rc,steps=vm['steps'],stdout_sha256=hashlib.sha256(text.encode()).hexdigest()));return vm
            check('missing','2\n','INVALID',2)
            first=check('save','1\n1\nswewsdddkq\n','SAVED');raw=save.read_bytes();assert raw.decode()==page.evaluate('key=>localStorage.getItem(key)',first['key']);print('save',raw[:65])
            page.reload();page.wait_for_function('window.compilerReady');check('load','2\nq\n','Blade: equipped')
            with page.expect_file_chooser() as event:page.locator('#vm-open').click()
            event.value.set_files(str(exe));page.wait_for_function("lab.cpu?.status==='paused'");page.locator('#vm-run').click()
            page.wait_for_function("lab.cpu.status==='input'");page.locator('#vm-input').fill('2');page.locator('#vm-input').press('Enter')
            page.wait_for_function("lab.cpu.status==='input' && lab.cpu.output.includes('Blade: equipped')")
            assert page.evaluate("lab.terminal.visible.some(s=>s.includes('Potions 1')) && lab.terminal.visible.some(s=>s.includes('Kills 1'))")
            page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'));report['stage_resume']=True
            check('finish','2\n'+'d'*24+'\n','VAULT CLEARED  HP 5  KILLS 6')
            check('lost','1\n2\n'+'d'*9+'\n','FALLEN')
            healed=check('heal','2\ndddddhq\n','Potions 0');assert 'HP 15/20' in healed['output'] and 'HP 20/20' in healed['output'].split('\x1b[2J')[-1]
            altered=raw.replace(b'7101 1 ',b'7101 2 ',1);assert altered!=raw;save.write_bytes(altered)
            page.evaluate('([key,text])=>localStorage.setItem(key,text)',[first['key'],altered.decode()]);check('changed','2\n','INVALID',2)
            save.write_bytes(raw[:30]);page.evaluate('key=>localStorage.setItem(key,localStorage.getItem(key).slice(0,30))',first['key']);check('truncated','2\n','INVALID',2)
            report.update(sessions=log,save_bytes=len(raw),save_sha256=hashlib.sha256(raw).hexdigest());print('PASS',len(log))
            for f,n in [(exe,'Vault.exe'),(dest/'trace.json','trace.json'),(src/'main.s','vault.s')]:shutil.copyfile(f,OUT/n)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();s.shutdown()
if __name__=='__main__':main()
