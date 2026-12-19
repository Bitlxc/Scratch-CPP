"""Build the pinned upstream game in a fresh TurboWarp session and play the native result."""
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
import ctypes,hashlib,json,subprocess,tempfile,threading,shutil
from pathlib import Path
SOURCE=ROOT/'examples/guess/guess_the_number.cpp'
HASH='af168d31e23bc51d25d935d62b13e0a1ada901f0c3e12877ae4e553c36299744'

def play(exe):
    logs=[]
    def check(keys,markers):
        result=subprocess.run([str(exe)],input=keys.encode(),capture_output=True,timeout=5)
        out=result.stdout.decode().replace('\r','')
        assert result.returncode==0 and all(x in out for x in markers),(result.returncode,out[-480:])
        logs.append(dict(keys=keys,output=out,exit=result.returncode))
        return out
    check('0\n',['Welcome to guess','Game ended!'])
    check('9\nY\n0\n',['Invalid level!','Play again','Game ended!'])
    for level,count in [(1,10),(2,7),(3,5)]:
        out=check(f'{level}\n'+'0\n101\n'+'0\n'*(count-2)+'n\n',[f'You have {count} choices','greater than','lesser than','Hard Luck','Play again'])
        assert out.count('choices left.')==count-1
    # Read each prompt before choosing the next input; the bot never reads the secret.
    with subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        timer=threading.Timer(8,proc.kill);timer.start();history=[];keys=[]
        try:
            def prompt():
                data=bytearray()
                while not data.endswith((b'Enter the number: ',b'Play again ? (y/n)')):
                    c=proc.stdout.read(1)
                    if not c:raise RuntimeError(bytes(data[-360:]))
                    data+=c
                history.append(data.decode().replace('\r',''));return history[-1]
            def send(k):
                keys.append(str(k));proc.stdin.write((str(k)+'\n').encode());proc.stdin.flush()
            prompt();send(1);prompt();lo,hi=1,100
            for _ in range(7):
                guess=(lo+hi)//2;send(guess);msg=prompt()
                if 'You won, ' in msg:
                    assert f'You won, {guess} is the secret number' in msg;break
                if 'greater than' in msg:lo=guess+1
                elif 'lesser than' in msg:hi=guess-1
                else:raise AssertionError(msg)
            else:raise AssertionError('no win')
            send('y');prompt();send(0);history.append(proc.stdout.read().decode().replace('\r',''))
            assert proc.wait(timeout=3)==0 and 'Game ended!' in history[-1]
            logs.append(dict(keys=keys,output=''.join(history),exit=0,won=guess))
        finally:timer.cancel()
    return logs

def main():
    ctypes.windll.kernel32.SetErrorMode(3)
    raw=SOURCE.read_bytes();assert hashlib.sha256(raw).hexdigest()==HASH
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp).resolve();(base/'files').mkdir();(base/'out').mkdir();(base/'files/main.cpp').write_bytes(raw)
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge')
        try:
            page=open_editor(browser,server);report=run(page,base,'Guess the Number',None,None,None)
        finally:browser.close();server.shutdown()
        exe=base/'out/main.exe';report['source_sha256']=HASH;report['sessions']=play(exe)
        dest=ROOT/'out/guess';dest.mkdir(exist_ok=True)
        for src,name in [(exe,'Guess.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','guess.s'),(SOURCE.parent/'LICENSE','LICENSE')]:shutil.copyfile(src,dest/name)
        assert hashlib.sha256((dest/'Guess.exe').read_bytes()).hexdigest()==report['sha256']
        (dest/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        print('PASS',report['bytes'],'bytes; 6 sessions; win+replay:',report['sessions'][-1]['keys'])
if __name__=='__main__':main()
