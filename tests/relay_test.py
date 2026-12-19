from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
import hashlib,subprocess,json,shutil,re,tempfile
from pathlib import Path
D=ROOT/'examples/relay';OUT=ROOT/'out/relay'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        base=Path(td).resolve();(base/'files').mkdir();(base/'out').mkdir();src=base/'files/main.cpp';shutil.copyfile(D/'main.cpp',src)
        s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
        try:
            page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');page.set_default_timeout(14000)
            ops=run(page,base,'bitwise','int main(){int v=3; v|=8; v^=5; v&=7; return v+(~0&7)+(-16>>2)+(1<<2+1);}','',17)
            shutil.copyfile(D/'main.cpp',src)
            try:report=run(page,base,'relay',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-7):j+8],flush=True)
            exe=base/'out/main.exe';data=exe.read_bytes();print(report,flush=True)
            report.update(bitwise=ops,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),replays=[])
            for mode in (2,3):
                r=subprocess.run([str(exe)],input=f'{mode}\n'.encode(),capture_output=True,timeout=10)
                text=r.stdout.decode().replace('\r\n','\n');print(mode,r.returncode,len(text),text[-242:],flush=True);assert r.returncode==0
                vm=page.evaluate('''([hex,mode])=>{const m=new BlockCPU(hex);m.feed(String(mode)+"\\n",true);let frames=0;while(frames<120){m.run(4000000);if(m.status!=='sleep')break;if(m.delay!==12)throw Error('delay');frames++;m.status='paused'}return {out:m.output,exit:m.exit,count:m.steps,error:m.error}}''',[data.hex(),mode])
                assert vm.get('exit')==0 and text==vm['out'],(vm['error'],vm['out'][-180:])
                rows=re.findall(r'SCORE (\d+)  HITS (\d+)  LOST (\d+).*?FRAME (\d+)',text,re.S)
                assert len(rows)==(115 if mode==2 else 61)
                for number,(score,hits,lost,frame) in enumerate(rows,1):
                    assert int(frame)==number and int(score)==100*int(hits)
                assert rows[-1]==(('3000','30','0','115') if mode==2 else ('0','0','7','61'))
                report['replays'].append(dict(mode=mode,matched=True,frames=len(rows),output_sha256=hashlib.sha256(text.encode()).hexdigest(),steps=vm['count'],final=rows[-1]))
            page.wait_for_function("lab.cpu.status==='input'");page.locator('#vm-input').fill('1');page.locator('#vm-input').press('Enter')
            def wait(expr):page.wait_for_function(expr,timeout=5500)
            wait("lab.cpu.status==='sleep' && lab.cpu.delay===160")
            page.keyboard.press('a');wait("lab.terminal.visible[13]?.indexOf('/^')===14")
            page.keyboard.press('d');wait("lab.terminal.visible[13]?.indexOf('/^')===17")
            page.keyboard.press('Space');wait("lab.terminal.visible[1]?.includes('EMP 1')")
            page.locator('#vm-pause').click();wait("lab.cpu.status==='paused'")
            frame=page.evaluate('lab.cpu.frames');page.wait_for_timeout(220);assert page.evaluate('lab.cpu.frames')==frame
            page.locator('#vm-run').click();wait('lab.cpu.frames>'+str(frame));page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
            page.keyboard.press('f');wait("lab.cpu.output.includes('AUTO 0')");page.keyboard.press('x');wait("lab.cpu.status==='exited'");assert page.evaluate('lab.cpu.exit===0 && lab.cpu.output.includes("ABORTED")')
            report['keys']=['a','d','space','pause','resume','f','x'];print('PASS',report['replays'],report['keys'])
            for a,b in [(exe,'Relay.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','relay.s')]:shutil.copyfile(a,OUT/b)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        finally:browser.close();s.shutdown()
if __name__=='__main__':main()
