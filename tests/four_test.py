"""Compile the port in an isolated TurboWarp folder. An independent Python oracle uses immutable boards."""
import ctypes,hashlib,json,subprocess,tempfile,re,shutil
from pathlib import Path
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
D=ROOT/'examples/four'; DEST=ROOT/'out/four'
LINES=[tuple((y+k*v)*8+x+k*u for k in range(4)) for x in range(8) for y in range(8) for u,v in ((1,0),(0,1),(1,1),(1,-1)) if 0<=x+3*u<8 and 0<=y+3*v<8]
EMPTY='.'*64

def drop(b,c,p):
    i=next(i for i in range(c,64,8) if b[i]=='.')
    return b[:i]+p+b[i+1:]

def win(b,p):return any(all(b[i]==p for i in line) for line in LINES)
def frame(b):return [b[i:i+8] for i in range(56,-1,-8)]

def parse(text):
    rows=[''.join(row.split()) for row in re.findall(r'^\| ([.OX ]+)\|$',text,re.M)]
    assert len(rows)%8==0
    return [rows[i:i+8] for i in range(0,len(rows),8)]

def value(b,p):
    score=sum((1 if v==p else -1)*min(i%8+1,8-i%8) for i,v in enumerate(b) if v!='.')
    for line in LINES:
        vals=[b[i] for i in line];mine=vals.count(p);other=4-vals.count('.')-mine
        if not other:score+=(0,1,10,50)[mine]
        elif not mine:score-=(0,1,10,60)[other]
    return score

def cpu(b,p,depth=3):
    # Exhaustive reference: no pruning, mutation or undo. Search all legal continuations.
    if '.' not in b:return 0
    if depth==0:return value(b,p)
    scores={}
    for c in sorted(range(8),key=lambda x:abs(x-3.5)):
        if b[56+c]!='.':continue
        after=drop(b,c,p)
        scores[c]=1000000-(3-depth) if win(after,p) else -cpu(after,'XO'[p=='X'],depth-1)
    return max(scores,key=scores.get) if depth==3 else max(scores.values())

def play(exe):
    logs=[]
    def session(name,keys):
        r=subprocess.run([str(exe)],input=('\n'.join(map(str,keys))+'\n').encode(),capture_output=True,timeout=15)
        text=r.stdout.decode().replace('\r','');assert r.returncode==0,(name,r.returncode,text[-340:]);logs.append(dict(name=name,keys=keys,stdout=text,exit=r.returncode));return text
    for name,seq,ending in [('horizontal',[1,8,2,8,3,7,4],'X wins'),('vertical',[1,2,3,2,5,2,7,2],'O wins'),('diag',[1,2,2,3,8,3,3,4,8,4,7,4,4],'X wins'),('mirror',[8,7,7,6,1,6,6,5,1,5,2,5,5],'X wins'),('full',[-1,9]+[4]*9+[1,0],None),('draw',([1,3,2,4,5,7,6,8]+[3,1,4,2,7,5,8,6])*4,'Draw')]:
        b=EMPTY;frames=[frame(b)];p='X';invalid=0
        for k in seq:
            if not k:break
            if not 1<=k<=8 or b[55+k]!='.':invalid+=1;continue
            b=drop(b,k-1,p);frames.append(frame(b));p='XO'[p=='X']
        out=session(name,[2]+seq);assert parse(out)==frames and out.count('Invalid column')==invalid and (not ending or out.strip().endswith(ending)),(name,out[-420:])
    for name,seq in [('ai-block',[1,1,1]),('ai-win',[1,8,1,8]),('ai-center',[4,4,5,6])]:
        out=session(name,[1]+seq+[0]);b=EMPTY;frames=[frame(b)];expect=[]
        for k in seq:
            b=drop(b,k-1,'X');frames.append(frame(b))
            if win(b,'X'):break
            col=cpu(b,'O');expect.append(col+1);b=drop(b,col,'O');frames.append(frame(b))
            if win(b,'O'):break
        actual=list(map(int,re.findall(r'^CPU (\d+)$',out,re.M)));assert actual==expect and parse(out)==frames,(name,expect,actual,out[-320:]);logs[-1]['oracle']=expect
        if name=='ai-block': assert actual[-1]==1
        if name=='ai-win': assert win(b,'O') and out.strip().endswith('O wins')
    out=session('self-play',[3]);b=EMPTY;frames=[frame(b)];moves=list(map(int,re.findall(r'^CPU (\d+)$',out,re.M)))
    for i,k in enumerate(moves):
        assert not win(b,'X') and not win(b,'O');b=drop(b,k-1,'XO'[i%2]);frames.append(frame(b))
    ending='X wins' if win(b,'X') else 'O wins' if win(b,'O') else 'Draw' if '.' not in b else 'unfinished'
    assert parse(out)==frames and out.strip().endswith(ending),(len(moves),out[-320:]);print('self-play',len(moves),ending)
    return logs

def main():
    ctypes.windll.kernel32.SetErrorMode(3)
    meta=json.loads((D/'upstream/source.json').read_text())
    for n,digest in meta['sha256'].items():assert hashlib.sha256((D/'upstream'/n).read_bytes()).hexdigest()==digest
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp).resolve();(base/'out').mkdir();shutil.copytree(D/'port',base/'files')
        s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
        try:
            page=open_editor(browser,s)
            checks=[run(page,base,'missing-include','#include "absent.cpp"\nint main(){}',None,'absent.cpp'),
                    run(page,base,'excess-init','int main(){int a[2]={1,2,3};return 0;}',None,'数组初值过多'),
                    run(page,base,'array-ops','constexpr int N=5; int main(){int a[N]={8,2}; a[0]+=3; a[1]*=5; a[2]++; return std::min(a[0],a[1])+a[2]+a[4];}','',11)]
            shutil.copyfile(D/'port/main.cpp',base/'files/main.cpp')
            report=run(page,base,'Four port',None,None,None)
            report['compiler_checks']=checks
        finally:browser.close();s.shutdown()
        state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));assert state['已读文件']==['ai.cpp','board.cpp'],state['已读文件']
        print(report,'tokens',len(state['Token']));exe=base/'out/main.exe';report.update(upstream=meta,port={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (D/'port').glob('*.cpp')},includes=state['已读文件'],sessions=play(exe))
        DEST.mkdir(exist_ok=True)
        for src,name in [(exe,'Four.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','four.s'),(D/'upstream/LICENSE','LICENSE')]:shutil.copyfile(src,DEST/name)
        assert hashlib.sha256((DEST/'Four.exe').read_bytes()).hexdigest()==report['sha256']
        (DEST/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        print('PASS',len(report['sessions']),[x['oracle'] for x in report['sessions'] if 'oracle' in x])
if __name__=='__main__':main()
