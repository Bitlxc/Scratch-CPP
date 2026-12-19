from tests.workflow import ROOT,Server,Thread,run,open_editor,sync_playwright
from pathlib import Path
import tempfile,subprocess,ctypes,json,hashlib,shutil,random,re
D=ROOT/'examples/reversi';U=D/'upstream';DEST=ROOT/'out/reversi'
START='.'*27+'BW......WB'+'.'*27

def legal(b,p):
    # Walk outwards from every friendly piece to find the far ends of opponent runs.
    moves={};q='W' if p=='B' else 'B'
    for i,v in enumerate(b):
        if v!=p: continue
        for delta in (-11,-10,-9,-1,1,9,10,11):
            spot=11+(i//8)*10+i%8;line=[]
            while True:
                spot+=delta;y,x=divmod(spot,10)
                if not (1<=x<=8 and 1<=y<=8): break
                k=(y-1)*8+x-1
                if b[k]==q:line.append(k);continue
                if line and b[k]=='.':moves.setdefault(k,set()).update(line)
                break
    return moves

def change(b,p,k,m):return ''.join(p if i==k or i in m[k] else c for i,c in enumerate(b))
def other(p):return 'W' if p=='B' else 'B'
def coord(k):return chr(97+k%8)+str(k//8+1)
def invoke(exe,keys):
    r=subprocess.run([str(exe)],input=keys.encode(),capture_output=True,timeout=20);assert r.returncode==0,(r.returncode,r.stdout[-200:]);return r.stdout.decode().replace('\r','\n').replace('\n\n','\n')
def parse(out):
    frames=[]
    for chunk in out.split('  a b c d e f g h\n')[1:]:
        b=''.join(''.join(r.split()) for r in re.findall(r'^\d ([.BW ]+)$',chunk,re.M));assert len(b)==64,chunk[:200]
        assert f"Black: {b.count('B')}  |  White: {b.count('W')}" in chunk
        frames.append((b,re.search('Turn: ([BW])',chunk)[1]))
    return frames

def games(exe):
    reports=[]
    for seed in range(200):
        rng=random.Random(seed);b=START;p='B';seq=[];frames=[];passes=0;multi=0
        while True:
            frames.append((b,p));m=legal(b,p)
            if not m:
                if not legal(b,other(p)):break
                passes+=1
            else:
                k=rng.choice(sorted(m));seq.append(coord(k));multi=max(multi,len(m[k]));b=change(b,p,k,m)
            p=other(p)
        if not passes:continue
        text=invoke(exe,'2\n'+'\n'.join(seq)+'\n');actual=parse(text);assert actual==frames,(len(actual),len(frames),text[-250:]);assert text.count('PASS')==passes
        winner='B' if b.count('B')>b.count('W') else 'W' if b.count('B')<b.count('W') else 'D';assert 'RESULT '+winner in text
        reports.append(dict(case='complete',moves=seq,passes=passes,max_flip=multi,result=winner,score=[b.count('B'),b.count('W')]))
        if len(reports)==3:break
    assert len(reports)==3
    out=invoke(exe,'2\na1\nd4\ne3\nu\nq\n');frames=parse(out);assert out.count('Illegal move')==2 and frames[-1]==(START,'B') and frames[-2][0]!=START and 'RESTORED' in out
    reports.append(dict(case='illegal and undo',frames=frames))
    for mode,keys in [(1,'1\ne3\nu\nq\n'),(3,'3\n')]:
        out=invoke(exe,keys);frames=parse(out);assert frames[0]==(START,'B')
        if mode==1:assert frames[-1]==(START,'B') and 'RESTORED' in out and 'CPU ' in out;frames=frames[:-1]
        for (b,p),(after,nextp) in zip(frames,frames[1:]):
            m=legal(b,p);assert nextp==other(p);assert after in ([change(b,p,k,m) for k in m] if m else [b])
        if mode==3:
            b=frames[-1][0];assert not legal(b,'B') and not legal(b,'W');assert 'RESULT ' in out
        reports.append(dict(case='vs CPU' if mode==1 else 'self-play',frames=len(frames),end=frames[-1],output=out))
    return reports

def main():
    ctypes.windll.kernel32.SetErrorMode(3);meta=json.loads((U/'source.json').read_text());DEST.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp).resolve();src=base/'files';src.mkdir();(base/'out').mkdir()
        for n in ('src/Board.cpp','include/Board.hpp','include/Enums.hpp','LICENSE'):
            data=(U/n).read_bytes();assert hashlib.sha256(data).hexdigest()==meta['sha256'][n];(src/Path(n).name).write_bytes(data)
        shutil.copyfile(D/'Corrected.cpp',src/'Corrected.cpp');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');rep={'upstream':meta,'compiler_enabled':True}
        try:
            page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})')
            for name in ('upstream_probe','main'):
                shutil.copyfile(D/(name+'.cpp'),src/'main.cpp')
                try:rep[name]=run(page,base,name,None,None,None)
                finally:
                    state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));i=state['游标'];print(name,state['状态'],state['Token'][max(i-7,0):i+7],flush=True)
                exe=base/'out/main.exe'
                if name=='upstream_probe':
                    text=invoke(exe,'');print('upstream',repr(text),flush=True);rep['baseline']=text;assert int(text.splitlines()[0])>4 and '4:1 W' in text
                else:
                    rep['sessions']=games(exe);print('PASS',rep[name]['bytes'],[(g['case'],g.get('score',0)) for g in rep['sessions']]);
                    for f,n in [(exe,'Reversi.exe'),(U/'LICENSE','LICENSE'),(base/'out/trace.json','trace.json'),(src/'main.s','game.s')]:shutil.copyfile(f,DEST/n)
                    (DEST/'report.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf8')
        finally:browser.close();s.shutdown()
if __name__=='__main__':main()
