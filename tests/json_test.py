"""JsonPress: raw byte fixtures, native/guest agreement and independent output checks."""
import base64,collections,re,json,tempfile,shutil,os,subprocess,hashlib
from pathlib import Path
from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
SOURCE=ROOT/'examples/json43'
OUT=ROOT/'out/json43'


def verify(page,exe,report):
    raw=json.loads((SOURCE/'suite.json').read_text(encoding='utf8'))
    assert len(raw)==318
    items={k:base64.b64decode(v) for k,v in raw.items()}
    local={'too_large':(b' '*255001,3),'sample':((SOURCE/'sample.json').read_bytes(),0), 'depth128':(b'['*128+b'0'+b']'*128,0), 'depth129':(b'['*129+b'0'+b']'*129,2),'line_error':(b'{\n  "x": [0,]\n}',2),'duplicate':(b'{ "x":1,"x":1.00e+2 }',0),'small_utf8':('"中😀"'.encode(),0)}
    items.update({k:v[0] for k,v in local.items()})
    # Feed bytes directly: invalid UTF-8 must not be repaired by JavaScript TextEncoder.
    script='''([hex,batch])=>batch.map(data=>{
      const v=new BlockCPU(hex),s=atob(data);let output='';v.stdoutSink=x=>{output+=x};
      function drive(){do{v.run(50000)}while(v.status==='running'&&v.steps<125000000)}
      for(let i=0;i<s.length;i+=512){
        for(let j=i;j<Math.min(i+512,s.length);j++)v.input.push(s.charCodeAt(j));
        v.feed('',false);drive();if(v.status!=='input')break;
      }
      v.feed('',true);drive();
      if(v.status!=='exited'||v.allocs.size||v.handles.size)throw Error(v.status+' '+v.error+' live='+v.allocs.size+' steps='+v.steps);
      return [v.exit,btoa(output),v.steps];
    })'''
    report['cases']={};stats=collections.Counter();errors=[]
    keys=list(items);heximage=exe.read_bytes().hex()
    for start in range(0,len(keys),12):
        group=keys[start:start+12];payload=[base64.b64encode(items[k]).decode() for k in group]
        responses=page.evaluate(script,[heximage,payload])
        for name,(rc,encoded,steps) in zip(group,responses,strict=True):
            data=items[name];guest=base64.b64decode(encoded)
            native=subprocess.run([str(exe)],cwd=exe.parent,input=data,capture_output=True,timeout=6)
            actual=native.stdout.replace(b'\r\n',b'\n')
            expected=local[name][1] if name in local else {'y':0,'n':2,'i':None}[name[0]]
            same=actual==guest and native.returncode==rc
            if not same or (expected is not None and rc!=expected) or rc not in (0,2,3):errors.append((name,expected,rc,native.returncode,actual[:60],guest[:60]))
            if rc==0:
                compact=re.sub(rb'"(?:[^"\\]|\\.)*"|[ \t\r\n]+',lambda m:m[0] if m[0].startswith(b'"') else b'',data)
                if guest!=compact+b'\n':errors.append((name,'not compact',guest[:60]))
                if name=='sample':(OUT/'sample.min.json').write_bytes(actual)
            elif name=='too_large':assert guest==b'LIMIT 255000\n'
            elif not re.fullmatch(rb'INVALID \d+:\d+\n',guest):errors.append((name,'diagnostic',guest[:60]))
            if name=='line_error':assert guest==b'INVALID 2:11\n',guest
            groupid='local' if name in local else name[0];stats[groupid+('_accept' if rc==0 else '_reject')]+=1
            report['cases'][name]=dict(exit=rc,steps=steps,equal=same,sha256=hashlib.sha256(guest).hexdigest())
    print(stats,errors[:8],flush=True);assert not errors,len(errors)
    report['stats']=dict(stats);report['vm_live_after_exit']=0

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    report={}
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        edge=Path(os.getenv('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe'
        browser=pw.chromium.launch(executable_path=str(edge)) if edge.is_file() else pw.chromium.launch()
        try:
            page=open_editor(browser,server);page.evaluate('vm.setCompilerOptions({enabled:true})')
            exe=base/'out/main.exe';src=base/'files/main.cpp'
            shutil.copyfile(SOURCE/'main.cpp',src)
            try:report=run(page,base,'json43',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            verify(page,exe,report)
            for path,name in [(exe,'JsonPress.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','json.s')]:shutil.copyfile(path,OUT/name)
            assert hashlib.sha256((OUT/'JsonPress.exe').read_bytes()).hexdigest()==report['sha256']
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print(report['bytes'],report['code'])
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
