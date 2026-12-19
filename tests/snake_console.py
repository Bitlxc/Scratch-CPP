# Run only as the isolated hidden console helper spawned by snake_test.py.
import re,ctypes as c,subprocess,time,sys,struct,json,threading
from ctypes import wintypes as wt
k=c.WinDLL('kernel32',use_last_error=True);k.CreateFileW.restype=wt.HANDLE
h=wt.HANDLE(k.CreateFileW('CONIN$',0xc0000000,3,None,3,0,None));n=wt.DWORD()
assert k.GetConsoleProcessList((wt.DWORD*8)(),8)==1
with subprocess.Popen([sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
    try:
        data=bytearray()
        def read():
            while True:
                buf=p.stdout.read1(4096)
                if not buf:return
                data.extend(buf)
        t=threading.Thread(target=read,daemon=True);t.start()
        def wait(mark):
            end=time.monotonic()+5
            while mark not in data:
                if p.poll() is not None or time.monotonic()>end:raise RuntimeError((p.poll(),bytes(data[-160:])))
                time.sleep(.01)
        def key(ch):
            raw=b''.join(struct.pack('<HHIHHHHI',1,0,down,1,ord(ch.upper()),0,ord(ch),0) for down in (1,0))
            assert k.WriteConsoleInputW(h,raw,2,c.byref(n)) and n.value==2
        wait(b'choice (1-3): ');p.stdin.write(b'1\n');p.stdin.flush();wait(b'X=Exit');start=time.monotonic();key('d');wait(b'play again?');elapsed=time.monotonic()-start
        p.stdin.write(b'n\n');p.stdin.flush();rc=p.wait(timeout=4);t.join(1);assert rc==0 and b'GAME OVER!' in data and b'Thank you for playing!' in data
        frames=bytes(data).split(b'Controls:')[:-1];assert len(frames)>=10
        centers=[re.search(rb'#[ F]*O[ F]*#',frame)[0].index(b'O')-1 for frame in frames]
        assert 1.7<elapsed<4.5 and centers[-10:]==list(range(10,20)),(elapsed,centers[:15],centers[-10:])
        print(json.dumps(dict(exit=rc,frames=len(frames),elapsed=round(elapsed,3),head=centers)))
    finally:
        if p.poll() is None:p.kill()
