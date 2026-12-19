from tests.workflow import *
import shutil,time,re
D=ROOT/'examples/snake';OUT=ROOT/'out/snake'
def native(exe):
    si=subprocess.STARTUPINFO();si.dwFlags|=subprocess.STARTF_USESHOWWINDOW;si.wShowWindow=0
    r=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tests/snake_console.py'),str(exe)],capture_output=True,timeout=15,creationflags=subprocess.CREATE_NEW_CONSOLE,startupinfo=si)
    print('native',r.returncode,r.stdout[-250:],r.stderr[-440:]);assert r.returncode==0;return json.loads(r.stdout)
def main():
    meta=json.loads((D/'source.json').read_text());OUT.mkdir(parents=True,exist_ok=True)
    for n,h in meta['sha256'].items():assert hashlib.sha256((D/n).read_bytes()).hexdigest()==h
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        base=Path(td).resolve();(base/'files').mkdir();(base/'out').mkdir();shutil.copyfile(D/'main.cpp',base/'files/main.cpp');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
        try:
            page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');page.set_default_timeout(7000)
            try:report=run(page,base,'snake',None,None,None)
            finally:
                v=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=v['游标'];print(v['状态'],v['Token'][max(j-8,0):j+8],flush=True)
            print(report,page.evaluate('[lab.cpu?.status,lab.cpu?.error,lab.cpu?.output.slice(-240)]'))
            exe=base/'out/main.exe';shutil.copyfile(exe,OUT/'Snake.exe');shutil.copyfile(D/'LICENSE',OUT/'LICENSE');shutil.copyfile(base/'out/trace.json',OUT/'trace.json')
            page.wait_for_function("lab.cpu.status==='input'")
            def send(x):
                page.locator('#vm-input').fill(x);page.locator('#vm-input').press('Enter')
            def ready(ms):page.wait_for_function("lab.cpu.status==='sleep' && lab.cpu.delay==="+str(ms))
            send('1');ready(200);page.wait_for_timeout(250);page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
            print('first',page.evaluate('[lab.terminal.visible.length,lab.cpu.frames,lab.cpu.output.slice(-120)]'))
            page.keyboard.press('d');page.wait_for_function("lab.terminal.visible[11]?.indexOf('O')>11");page.keyboard.press('a');page.wait_for_function("lab.cpu.status==='input'")
            assert page.evaluate("lab.cpu.output.includes('GAME OVER!')")
            send('y');page.wait_for_function("lab.cpu.status==='input' && lab.cpu.output.endsWith('choice (1-3): ')");send('2');ready(100);page.keyboard.press('x');page.wait_for_function("lab.cpu.status==='input'");send('y');send('3');ready(50);page.keyboard.press('x');page.wait_for_function("lab.cpu.status==='input'");send('n');page.wait_for_function("lab.cpu.status==='exited'");print('browser pass',page.evaluate('lab.cpu.exit'))
            report['browser']=page.evaluate('[lab.cpu.exit,lab.cpu.frames,lab.cpu.steps]');report['source']=meta
            report['fruit']=page.evaluate(r"""hex=>{
              const c=new BlockCPU(hex);c.feed('1\n');const path=[];
              function advance(key){
                if(key)c.key(key.charCodeAt(0));
                if(c.status==='sleep')c.status='paused';
                c.run(2000000);if(c.status!=='sleep'||c.delay!==200)throw Error(c.status+' '+c.error);
                const lines=c.output.split('\x1b[2J').pop().split('\n');
                const cells=lines.slice(1,21).map(s=>s.slice(1,-1)).join('');
                const head=cells.indexOf('O'),food=cells.indexOf('F');
                if(head<0||food<0||cells.length!==400)throw Error('incomplete board');
                path.push(head);return {head,food,tail:cells.indexOf('o'),score:Number(lines[22].split(': ')[1])};
              }
              // Each Sleep follows Draw, Input and Logic. The next Draw shows the last move.
              const first=advance(''),dx=first.food%20-first.head%20,dy=Math.floor(first.food/20)-Math.floor(first.head/20);
              const route=(dx>0?'d':'a').repeat(Math.abs(dx))+(dy>0?'s':'w').repeat(Math.abs(dy));
              for(const key of route)advance(key);
              const turn=dy!==0?(first.food%20<10?'d':'a'):(first.food<200?'s':'w');
              const eat=advance(turn);
              if(eat.score!==10||eat.head!==first.food||eat.food===eat.head)throw Error('bad food or score '+JSON.stringify({first,eat,path}));
              const grown=advance('x');
              if(grown.tail!==eat.head||grown.head===eat.head)throw Error('bad tail '+JSON.stringify({eat,grown,path}));
              return {path,score:eat.score,nextFruit:eat.food,tailAfterMove:grown.tail};
            }""",exe.read_bytes().hex())
            print('fruit',report['fruit'])
            report['native']=native(exe)
            assert report['native']['head'][-10:]==list(range(10,20))
            report['instant_input']=True;report['delays_ms']=[200,100,50]
            report['vm_sequence']=page.evaluate('''hex=>{
              const c=new BlockCPU(hex);c.feed('1\\n');let path=[];
              for(let i=0;i<18;i++){
                c.run(2000000);if(c.status==='input')break;
                if(c.status!=='sleep'||c.delay!==200)throw Error(c.error||c.status);
                const line=c.output.split('\\x1b[2J').pop().split('\\n')[11];path.push(line.indexOf('O')-1);
                if(i===0)c.key(100);if(i===3)c.key(97);c.status='paused';
              }return path;
            }''',exe.read_bytes().hex())
            assert report['vm_sequence'][-10:]==report['native']['head'][-10:],report['vm_sequence']
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        except Exception:
            print(page.evaluate('lab.cpu && [lab.cpu.pc,lab.cpu.error,lab.cpu.status,lab.cpu.output.slice(-180)]'));raise
        finally:browser.close();s.shutdown()
if __name__=='__main__':main()
