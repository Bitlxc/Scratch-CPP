"""Build two pinned upstream sources as a single unit, then play through Windows stdin/stdout."""
from tests.workflow import ROOT, Server, Thread, run, sync_playwright, open_editor
from pathlib import Path
import ctypes, hashlib, json, re, shutil, subprocess, tempfile

SOURCE=ROOT/'examples/ttt'
OUT=ROOT/'out/ttt'

def sources():
    meta=json.loads((SOURCE/'source.json').read_text())
    data={}
    for name,sha in meta['sha256'].items():
        data[name]=(SOURCE/name).read_bytes()
        assert hashlib.sha256(data[name]).hexdigest()==sha, name
    return meta,data['main.cpp']+b'\n'+data['tic_tac_toe.cpp']

def play(exe):
    logs=[]
    def session(name,keys,expected):
        r=subprocess.run([str(exe)],input=keys.encode(),capture_output=True,timeout=6)
        text=r.stdout.decode(errors='replace').replace('\r','')
        assert r.returncode==0 and 'Goodbye!' in text,(name,r.returncode,text[-490:])
        for phrase in expected:
            assert phrase in text,(name,phrase,text[-650:])
        logs.append({'case':name,'stdin':keys,'stdout':text,'exit':r.returncode})
        return text
    session('exit','2\n',[])
    session('bad-menu','7\n\n2\n',['Invalid choice!'])
    games=[('row',[1,4,2,5,3],'X'),('column',[1,2,3,5,4,8],'O'),('diagonal',[1,2,5,3,9],'X'),('anti-diagonal',[3,1,5,2,7],'X'),('draw',[1,2,3,5,4,6,8,7,9],'draw'),('retry',[0,10,1,1,4,2,5,3],'X')]
    for name,moves,winner in games:
        expected=["It's a DRAW!" if winner=='draw' else f'Player {winner} WINS!', 'Thanks for playing Tic Tac Toe!']
        if name=='retry':expected+=['Invalid input!','Position already taken!']
        text=session(name,'1\n'+''.join(f'{m}\n' for m in moves)+'n\n\n2\n',expected)
        assert text.count('WINS!')+text.count('DRAW!')==1
        rows=re.findall(r'^  ([XO1-9])  \|  ([XO1-9])  \|  ([XO1-9])$',text,re.M)
        board=list('123456789');who='X';turns=[];frames=[''.join(board)]
        for move in moves:
            turns.append(who)
            if 1<=move<=9 and board[move-1] not in ('X','O'):
                board[move-1]=who;who='O' if who=='X' else 'X'
            frames.append(''.join(board))
        assert re.findall(r'Player ([XO]), enter position',text)==turns,name
        assert ''.join(''.join(row) for row in rows)==''.join(frames),(name,rows[:4],text[:750])
    again=session('rematch','1\n1\n4\n2\n5\n3\ny\n1\n2\n3\n5\n4\n8\nn\n\n2\n',['Player X WINS!','Player O WINS!'])
    assert again.count('WINS!')==2
    return logs

def main():
    ctypes.windll.kernel32.SetErrorMode(3)
    meta,raw=sources()
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp).resolve();(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
        try:
            page=open_editor(browser,server)
            checks=[('recursion','int fac(int n){if(n<=1)return 1;return n*fac(n-1);} int main(){return fac(5);}',120),('array','int sum(int a[], int n){int v=0;for(int i=0;i<n;i++)v+=a[i];return v;} int main(){int a[4];for(int i=0;i<4;i++)a[i]=i+2;return sum(a,4);}',14)]
            features=[run(page,base,key,src,'',code) for key,src,code in checks];print('feature tests passed')
            (base/'files/main.cpp').write_bytes(raw)
            report=run(page,base,'Tic Tac Toe',None,None,None)
        finally:browser.close();server.shutdown()
        print(report);exe=base/'out/main.exe';report.update(source=meta,checks=features,sessions=play(exe))
        OUT.mkdir(exist_ok=True)
        for src,name in [(exe,'TicTacToe.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','game.s'),(SOURCE/'LICENSE','LICENSE')]:shutil.copyfile(src,OUT/name)
        assert hashlib.sha256((OUT/'TicTacToe.exe').read_bytes()).hexdigest()==report['sha256']
        (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        print('PASS:',[i['case'] for i in report['sessions']])
if __name__=='__main__':main()
