"""Test the compiled maze against an independent ray/box intersection oracle."""
import hashlib, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
from tests.workflow import ROOT, Server, Thread, sync_playwright, open_editor, run

OUT = ROOT/'out/prism'
SOURCE = ROOT/'examples/prism/main.cpp'
CLEAR = '\x1b[2J\x1b[H'
PROBE = '''#include <cmath>
#include <iostream>
int main(){int guard=123;double a[2][3]={};double b[3];int i=0;
b[0]=1.25;b[1]=3;b[2]=-2.5;a[1][0]=b[2];a[0][2]=b[0];a[i++][2]+=std::sqrt(b[1]+1);a[1][0]*=2;a[1][0]-=0.5;a[1][0]/=2;std::cout<<a[0][2]<<","<<a[1][0]<<","<<a[1][2]<<","<<guard<<","<<i;return 0;}'''
GRID = [
    "###########",
    "#....#...E#",
    "###.##.##.#",
    "#......#..#",
    "#.###.##.##",
    "#..K..#...#",
    "#.###...#.#",
    "#.....#...#",
    "###########"
]
ROUTES = {2:'swwddwwddwwaawwaawwwwaawwddwaawwddwww',3:'swwddwwaawwwaawwddwww'}


def project(x,y,heading,col):
    # Intersect every solid square with the ray instead of stepping over cell edges.
    angle=math.radians(heading)
    u=(col-19)*math.tan(0.6)/19
    vx=math.cos(angle)-u*math.sin(angle)
    vy=math.sin(angle)+u*math.cos(angle)
    best=math.inf
    for j,line in enumerate(GRID):
        for i,ch in enumerate(line):
            if ch!='#':continue
            near,far=0,math.inf
            for pos,v,left in ((x+0.46,vx,i),(y+0.5,vy,j)):
                if abs(v)<1e-10:
                    if not left<=pos<=left+1:far=-1
                else:
                    a,b=(left-pos)/v,(left+1-pos)/v
                    near=max(near,min(a,b));far=min(far,max(a,b))
            if near<=far:best=min(best,near)
    assert 0<best<15
    half=int(5.8/best)
    shade='#' if best<1.2 else '%' if best<2.4 else ':' if best<4 else '.'
    return ''.join('+' if r==7 and col==19 else shade if abs(r-7)<half else '=' if abs(r-7)==half
                   else '.' if r>7 and (r+col)%4==0 else ' ' for r in range(15))


def verify(text,mode):
    frames=text.split(CLEAR)[1:];keys=ROUTES[mode]
    assert len(frames)==len(keys)
    x=y=1;angle=key=hits=0;pickup=None
    for tick,(frame,cmd) in enumerate(zip(frames,keys),1):
        if cmd in 'ad':angle=(angle+(45 if cmd=='d' else -45))%360
        else:
            step=1 if cmd=='w' else -1
            nx=x+step*round(math.cos(math.radians(angle)))
            ny=y+step*round(math.sin(math.radians(angle)))
            if GRID[ny][nx]=='#':hits+=1
            elif GRID[ny][nx]!='E' or key:x,y=nx,ny
            if GRID[y][x]=='K' and not key:key=1;pickup=tick
        lines=frame.splitlines()
        assert lines[0]==f' PRISM  X {x} Y {y} DIR {angle} KEY {key} HITS {hits}',(tick,lines[0])
        for c in range(39):
            actual=''.join(row[c+2] for row in lines[2:17]);expected=project(x,y,angle,c)
            assert actual==expected,(mode,tick,c,actual,expected)
        for r,row in enumerate(GRID):
            expected=row.replace('.',' ').replace('K',' ' if key else 'K')
            if r==y:expected=expected[:x]+'@'+expected[x+1:]
            assert lines[2+r][44:]==expected,(tick,r,lines[2+r],expected)
    ending='ESCAPED' if mode==2 else 'KEY REQUIRED'
    assert text.endswith(ending+'\n') and hits==1
    assert (x,y,pickup)==((9,1,19) if mode==2 else (8,1,None))
    return dict(mode=mode,frames=len(frames),rays=39*len(frames),pickup=pickup,outcome=ending,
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
    def wait(cond):page.wait_for_function(cond,timeout=6500)
    wait("lab.cpu.status==='input'")
    box=page.locator('#vm-input');box.fill('1');box.press('Enter')
    wait("lab.cpu.status==='sleep' && lab.cpu.delay===110")
    for k,label in [('w','X 2 Y 1'),('d','DIR 45 '),('w','HITS 1'),('a','DIR 0 '),('s','X 1 Y 1')]:
        page.keyboard.press(k);wait(f"lab.terminal.visible[0]?.includes('{label}')")
    assert page.evaluate("lab.terminal.visible[0].includes('X 1 Y 1 DIR 0 KEY 0 HITS 1')")
    page.locator('#vm-pause').click();wait("lab.cpu.status==='paused'")
    frame=page.evaluate('lab.cpu.frames');page.wait_for_timeout(240)
    assert page.evaluate('lab.cpu.frames')==frame
    page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
    page.locator('#vm-run').click();wait(f'lab.cpu.frames>{frame}')
    page.keyboard.press('x');wait("lab.cpu.status==='exited'")
    assert page.evaluate('lab.cpu.exit===0 && lab.cpu.output.includes("ABORTED")')
    return ['w','d','w blocked','a','s','pause','resume','x']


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
            probe=run(page,base,'arrays',PROBE,'3.25,-2.75,0,123,1',0)
            assert page.evaluate(REPLAY,[exe.read_bytes().hex(),0])['out']==probe['stdout']
            run(page,base,'oversize','int main(){double a[16][16];}',None,'2048')
            run(page,base,'missing index','int main(){double a[4];double b=a;}',None,'下标')
            shutil.copyfile(SOURCE,src)
            report=run(page,base,'prism',None,None,None)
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
            for path,name in [(exe,'Prism.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','prism.s')]:
                shutil.copyfile(path,OUT/name)
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print('PASS',report['keys'])
        finally:
            browser.close();server.shutdown()

if __name__=='__main__':main()
