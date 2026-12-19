"""Check 720p pen rendering, record precision, occlusion, chase and dynamic storage."""
import base64,hashlib,json,os,re,shutil,subprocess,tempfile
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run
OUT=ROOT/'out/shift'
SOURCE=ROOT/'examples/shift/main.cpp'
PROBE='''#include <iostream>
struct Dot{double x; int hp; double y;};
int main(){Dot a={1.0000000000000002,3,2};Dot b=a;int n=4;double* z=new double[n];z[1]=b.x;z[2]=b.y;z[2]+=0.125;b.x+=2.0;std::cout<<(z[1]>1.0)<<","<<z[2]<<","<<b.x<<","<<a.hp;delete[] z;return 0;}'''
ROUTES=(2,3)


def verify(text,mode):
    frames=text.split('\x1b[2J\x1b[H')[1:]
    ending='SECTOR CLEAR' if mode==2 else 'OVERRUN'
    assert len(frames)==(22 if mode==2 else 16) and text.endswith(ending+'\n')
    for t,frame in enumerate(frames,1):
        life=3 if mode==2 else min(3,4-t//4)
        assert frame.startswith(f' NIGHT SHIFT   T {t}  HP {life}  '),(t,frame[:62])
        aim,hit=map(int,re.search(r'AIM (-?[0-9]+)  HIT (-?[0-9]+)',frame).groups())
        if mode==2:
            target=0 if t<=2 else 1 if t<=4 else -1 if t<20 else 2
            assert aim==target and hit==(-1 if t==20 else target),(t,aim,hit)
            if t==5:assert 'MISS' in frame and 'DRONES  0 / 0 / 2' in frame
            if t==1:assert 'DRONES  1 / 2 / 2' in frame
            if t==22:assert 'CLEAR 3/3' in frame
        else:assert (aim,hit)==(0,-1)
    return dict(mode=mode,frames=len(frames),outcome=ending,output_sha256=hashlib.sha256(text.encode()).hexdigest())

REPLAY = r'''([hex,mode])=>{
    const m=new BlockCPU(hex);m.feed(String(mode)+'\n',true);
    for(let i=0;i<180;i++){
        m.run(3000000);
        if(m.status==='exited' && m.exit===0)return {out:m.output,steps:m.steps,sleeps:i,live:m.allocs.size,peak:m.peakLive};
        if(m.status!=='sleep'||m.delay!==12)throw Error(m.status+' '+m.error);
        m.status='paused';
    }
    throw Error('replay timeout');
}'''


def live(page):
    def wait(cond):page.wait_for_function(cond,timeout=6000)
    wait("lab.cpu.status==='input'")
    box=page.locator('#vm-input');box.fill('1');box.press('Enter')
    wait("lab.cpu.status==='sleep' && lab.cpu.delay===350")
    page.locator('#vm-pause').click();wait("lab.cpu.status==='paused'")
    frame=page.evaluate('lab.cpu.frames');page.wait_for_timeout(400)
    assert page.evaluate('lab.cpu.frames')==frame
    size=page.evaluate('''()=>{const rt=vm.runtime,r=rt.renderer,c=r.canvas;
        return [rt.stageWidth,rt.stageHeight,...r.getNativeSize(),c.width,c.height]}''')
    assert size==[1280,720]*3,size
    png=page.evaluate('''()=>{const r=vm.runtime.renderer;return new Promise(resolve=>{r.requestSnapshot(url=>resolve(url.split(',')[1]));vm.runtime.requestRedraw();r.draw()})}''')
    from PIL import Image
    import io
    image=Image.open(io.BytesIO(base64.b64decode(png))).convert('RGB')
    assert image.size==(1280,720)
    for area in [(20,70,650,610),(718,130,900,300)]:
        assert sum(1 for pixel in image.crop(area).getdata() if min(pixel)>140)>300,area
    image.save(OUT/'stage.png')
    page.locator('#vm-run').click();wait(f'lab.cpu.frames>{frame}')
    page.keyboard.press('Space');wait("lab.terminal.visible.some(s=>s.includes('HIT 0'))")
    page.keyboard.press('d');wait("lab.terminal.visible[0].includes('DIR 45')")
    page.keyboard.press('x');wait("lab.cpu.status==='exited'")
    assert page.evaluate('lab.cpu.exit===0 && lab.cpu.output.includes("ABORTED") && lab.cpu.allocs.size===0')
    return ['pause','resume','space','d','x']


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
            probe=run(page,base,'double-fields',PROBE,'1,2.125,3,3',0)
            assert page.evaluate(REPLAY,[exe.read_bytes().hex(),0])['out']==probe['stdout']
            run(page,base,'oversize','int main(){double a[16][16];}',None,'2048')
            run(page,base,'missing index','int main(){double a[4];double b=a;}',None,'下标')
            shutil.copyfile(SOURCE,src)
            report=run(page,base,'shift',None,None,None)
            report.update(probe=probe,replays=[],source_sha256=hashlib.sha256(src.read_bytes()).hexdigest())
            for mode in ROUTES:
                native=subprocess.run([str(exe)],input=f'{mode}\n'.encode(),capture_output=True,timeout=8,check=True)
                text=native.stdout.decode().replace('\r\n','\n')
                vm=page.evaluate(REPLAY,[exe.read_bytes().hex(),mode])
                if text!=vm['out']:
                    i=next((i for i,(a,b) in enumerate(zip(text,vm['out'])) if a!=b),min(len(text),len(vm['out'])))
                    raise AssertionError((mode,i,text[i-32:i+48],vm['out'][i-32:i+48]))
                result=verify(text,mode);assert result['frames']==vm['sleeps']+1
                assert vm['live']==0 and vm['peak']==2,vm['live']
                result.update(steps=vm['steps'],matched=True,live=vm['live'],peak=vm['peak']);report['replays'].append(result)
                print(result,flush=True)
            report['keys']=live(page)
            for path,name in [(exe,'Shift.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','shift.s')]:
                shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print('PASS',report['keys'])
        finally:
            browser.close();server.shutdown()

if __name__=='__main__':main()
