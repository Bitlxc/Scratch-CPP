"""Compile in TurboWarp, replay the PE on Win64 and BlockCPU, check ballistic arcs."""
import hashlib, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run

OUT = ROOT/'out/lander'
SOURCE = ROOT/'examples/lander/main.cpp'
ROUTES = {2: ((20,28,33,35),35,'DOCKED'), 3: ((20,23,26,29),67,'DOCKED'), 4: ((),29,'CRASH')}
CLEAR = '\x1b[2J\x1b[H'
PROBE = '''#include <cmath>
#include <iostream>
int main(){
    double n=static_cast<double>(-7);
    std::cout<<static_cast<int>(n/2)<<","<<static_cast<int>(3.99)<<","<<std::sqrt(81)
             <<","<<std::cos(std::sin(0))<<","<<static_cast<int>(std::sin(-0.5)*1000);
    return 0;
}'''


def arc(t, pulses):
    # Closed form for a discrete trajectory: a pulse affects every step from its tick onwards.
    active = [t-k+1 for k in pulses if k<=t]
    dx, dy = -0.095, 0.095*math.sqrt(3)
    return (8+0.42*t+dx*sum(active), 10.4-0.012*t*(t+1)+dy*sum(active),
            0.42+dx*len(active), dy*len(active)-0.024*t)


def verify(text, mode):
    pulses, count, ending = ROUTES[mode]
    frames = text.split(CLEAR)[1:]
    assert len(frames)==count and text.endswith(ending+'\n'), (len(frames),text[-100:])
    contacts = []
    for t,frame in enumerate(frames,1):
        lines = frame.splitlines()
        tilt = -15*sum(k<=t for k in (2,4)) if pulses else 0
        fuel = 8-sum(k<=t for k in pulses)
        assert lines[0]==f' DRIFT DOCK   T {t}   FUEL {fuel}   TILT {tilt}',lines[0]
        match = re.fullmatch(r' X (\S+)  Y (\S+)  V (\S+)  HITS (\d+)',lines[1]);assert match,lines[1]
        px,py,speed,hits = map(float,match.groups())
        x,y,vx,vy = arc(t,pulses)
        if mode==3 and t>45:
            x0,y0,vx0,vy0 = arc(45,pulses); dt=t-45
            vx,vy = vx0*0.88,-vy0*0.62-0.024*dt
            x,y = x0+vx*dt,-y0-vy0*0.62*dt-0.012*dt*(dt+1)
        if y<=0:
            contacts.append(t)
            y = 0 if t==count else -y
        assert hits==int(mode==3 and t>=45)
        for actual,expected in zip((px,py,speed),(x,y,math.hypot(vx,vy))):
            assert math.isclose(actual,expected,rel_tol=5.1e-6,abs_tol=1e-10),(mode,t,actual,expected)
        col,row = int(round(x,9)+0.5),int(round(y,9)+0.5)
        marker = '[<]' if tilt<0 else '[^]'
        assert lines[15-row][col+1:col+4]==marker,(mode,t,col,row,lines[15-row])
    assert contacts==([45,67] if mode==3 else [count]),contacts
    return dict(mode=mode,frames=count,contacts=contacts,outcome=ending,x=px,speed=speed,
                output_sha256=hashlib.sha256(text.encode()).hexdigest())


REPLAY = r'''([hex,mode])=>{
    const m=new BlockCPU(hex);m.feed(String(mode)+'\n',true);
    for(let i=0;i<180;i++){
        m.run(3000000);
        if(m.status==='exited' && m.exit===0)return {out:m.output,steps:m.steps,sleeps:i};
        if(m.status!=='sleep'||m.delay!==12)throw Error(m.status+' '+m.error);
        m.status='paused';
    }
    throw Error('replay timeout');
}'''


def live(page):
    def wait(condition):page.wait_for_function(condition,timeout=6500)
    wait("lab.cpu.status==='input'")
    box=page.locator('#vm-input');box.fill('1');box.press('Enter')
    wait("lab.cpu.status==='sleep' && lab.cpu.delay===240")
    for key,label in [('a','TILT -15'),('d','TILT 0'),('a','TILT -15'),('Space','FUEL 7')]:
        page.keyboard.press(key);wait(f"lab.terminal.visible[0]?.includes('{label}')")
    page.locator('#vm-pause').click();wait("lab.cpu.status==='paused'")
    frame=page.evaluate('lab.cpu.frames');page.wait_for_timeout(300)
    assert page.evaluate('lab.cpu.frames')==frame
    assert page.evaluate("lab.terminal.visible.some(line=>line.includes('[<]'))")
    page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
    page.locator('#vm-run').click();wait(f'lab.cpu.frames>{frame}')
    page.keyboard.press('x');wait("lab.cpu.status==='exited'")
    assert page.evaluate('lab.cpu.exit===0 && lab.cpu.output.includes("ABORTED")')
    return ['a','d','a','space','pause','resume','x']


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='msedge') if os.getenv('ProgramFiles(x86)') else pw.chromium.launch()
        try:
            page=open_editor(browser,server);page.evaluate('vm.setCompilerOptions({enabled:true})')
            exe=base/'out/main.exe';src=base/'files/main.cpp'
            probe=run(page,base,'cmath',PROBE,'-3,3,9,1,-479',0)
            assert page.evaluate(REPLAY,[exe.read_bytes().hex(),0])['out']==probe['stdout']
            shutil.copyfile(SOURCE,src)
            report=run(page,base,'lander',None,None,None)
            report.update(probe=probe,replays=[],source_sha256=hashlib.sha256(src.read_bytes()).hexdigest())
            for mode in ROUTES:
                native=subprocess.run([str(exe)],input=f'{mode}\n'.encode(),capture_output=True,timeout=8,check=True)
                text=native.stdout.decode().replace('\r\n','\n')
                vm=page.evaluate(REPLAY,[exe.read_bytes().hex(),mode])
                if text!=vm['out']:
                    i=next((i for i,(a,b) in enumerate(zip(text,vm['out'])) if a!=b),min(len(text),len(vm['out'])))
                    raise AssertionError((mode,i,text[i-32:i+48],vm['out'][i-32:i+48]))
                result=verify(text,mode);assert result['frames']==vm['sleeps']+1
                result.update(steps=vm['steps'],matched=True);report['replays'].append(result)
                print(result,flush=True)
            report['keys']=live(page)
            for path,name in [(exe,'Lander.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','lander.s')]:
                shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print('PASS',report['keys'])
        finally:
            browser.close();server.shutdown()

if __name__=='__main__':main()
