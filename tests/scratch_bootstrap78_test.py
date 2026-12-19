"""Drive the Scratch compiler and chain two VM compiles. No host execution of PE files."""
from tests.debug import ROOT,Server,Thread,sync_playwright
from pathlib import Path
import time,hashlib,json,tempfile,re,struct

OUT=ROOT/'out/bootstrap78'
def sha(data):return hashlib.sha256(data).hexdigest()
def decode_pe(text):
    assert re.fullmatch('[a-fA-F0-9]+',text) and len(text)%2==0,(len(text),text[:100])
    raw=bytes.fromhex(text)
    assert raw[:2]==b'MZ' and len(raw)>=64
    offset=struct.unpack_from('<I',raw,60)[0]
    assert raw[offset:offset+6]==bytes.fromhex('504500006486'),offset
    return raw

def run():
    OUT.mkdir(exist_ok=True)
    src=(ROOT/'bootstrap.cpp').read_bytes()
    report=dict(sb3=sha((ROOT/'ScratchVM.sb3').read_bytes()),source=sha(src),source_bytes=len(src),runs=[],passed=False)
    def save(): (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    save()
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir();(base/'files/main.cpp').write_bytes(src)
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',args=['--disable-background-timer-throttling','--disable-renderer-backgrounding'])
        try:
            page=browser.new_page();page.goto(server.url+'/scratch');page.wait_for_function('window.compilerReady===true',timeout=45000);ev=page.evaluate
            ev('vm.setCompilerOptions({enabled:true})');assert ev("typeof BlockCPU==='undefined'&&!performance.getEntriesByType('resource').some(r=>/blockcpu.js/.test(r.name))")
            def state(): return ev("Object.fromEntries(['status','steps','inputAt','exitCode','error','pc','api'].map(n=>[n,lab.get(n)]).concat([['alloc',lab.list('alloc').length],['chars',String(lab.get('output')).length]]))")
            def load(image,initial=False,ready='input'):
                if not initial:ev('hex=>lab.start(hex)',image.hex())
                page.wait_for_function("hex=>lab.get('image')===hex&&lab.get('load')===''&&['fault','input','exited'].includes(lab.get('status'))",arg=image.hex(),timeout=45000)
                st=state();print('loaded',st,flush=True);assert st['status']==ready,st
            def compile_vm(image,data,name):
                start=time.monotonic();ev('s=>lab.feed(s,true)',data.decode('utf8'));last=start
                while True:
                    st=state();elapsed=time.monotonic()-start
                    if st['status'] in ['exited','fault'] or elapsed>1200:break
                    if time.monotonic()-last>=15:
                        print(name,round(elapsed,1),st,flush=True);last=time.monotonic()
                    page.wait_for_timeout(350)
                text=ev("lab.get('output')");st.update(name=name,seconds=round(elapsed,3),compiler_sha256=sha(image),input_sha256=sha(data),preview=text[:80]);report['runs'].append(st);save();print(st,flush=True)
                assert st['status']=='exited' and st['exitCode']==0 and st['inputAt']==len(data) and st['alloc']==0,st
                result=decode_pe(text);st.update(bytes=len(result),sha256=sha(result));(OUT/(name+'.exe')).write_bytes(result);save();return result
            start=time.monotonic();ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}")
            page.wait_for_function("/^(成功|失败)/.test(String(lab.vars['v状态'].value))",timeout=120000)
            msg=ev("lab.vars['v状态'].value");assert msg.startswith('成功'),msg
            boot=(base/'out/main.exe').read_bytes();(OUT/'bootstrap.exe').write_bytes(boot)
            report.update(green_seconds=round(time.monotonic()-start,3),bootstrap=sha(boot));save();load(boot,True)
            second=compile_vm(boot,src,'stage2');load(second)
            third=compile_vm(second,src,'stage3');report['fixed_point']=second==third;save();assert second==third
            reference=ROOT/'out/bootstrap77/stage2.exe'
            if reference.exists() and sha(src)==json.loads((reference.parent/'report.json').read_text('utf8'))['source']:
                report['matches_windows']=second==reference.read_bytes();save();assert report['matches_windows']
            load(third);smoke=compile_vm(third,b'int main(){putchar(79);putchar(75);return 0;}','Smoke');load(smoke,ready='exited')
            report['smoke']=dict(state(),output=ev("lab.get('output')"));save();assert report['smoke']['output']=='OK' and report['smoke']['exitCode']==0 and report['smoke']['alloc']==0
            assert src==(ROOT/'bootstrap.cpp').read_bytes();report['passed']=True;save();print('PASS',report,flush=True)
        except Exception as exc:
            report['failure']=str(exc)[:600];save();raise
        finally:
            browser.close();server.shutdown()
if __name__=='__main__': run()
