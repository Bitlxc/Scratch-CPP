"""Load the upstream program from COFF objects alone; keep each native run isolated."""
from tests.scratch_todo89_test import OUT, ROOT, sha, read_inputs, Workspace, sync_playwright
from pathlib import Path
import tempfile,json,subprocess,ctypes,sys

def scenarios():
 seed=b';general\nread\n'
 yield 'exit',seed,'exit\n',seed,['1. read\n']
 yield 'empty',b'','exit\n',b'',['Nothing much to do in general..']
 yield 'add',seed,'add write\nexit\n',seed+b'write\n',['1. read\n2. write\n']
 yield 'new',None,'\nexit\n',b'',['not found','Nothing much to do in general..']
 yield 'utf8',b'','add 中文任务\nexit\n',';general\n中文任务\n'.encode(),['1. 中文任务\n']
 yield 'history',seed,'add write\nhistory\n\nexit\n',seed+b'write\n',['History','- add write','Press ENTER to go back..']
 yield 'bad-command',seed,'#@!\n\nexit\n',seed,['Invalid Command!']
 yield 'help',seed,'help\n\nexit\n',seed,['Help','End of help.']
 yield 'sections',seed+b';work\none\n','work\nadd two\nexit\n',seed+b';work\none\ntwo\n',['work','1. one','2. two']
 yield 'copy',seed+b';work\none\n','cp work general\nexit\n',seed+b'one\n;work\none\n',['1. read\n2. one\n']
 yield 'remove-section',seed+b';work\none\n','remove work\ny\nexit\n',seed,['Do you really want to remove this section']

def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 inputs=read_inputs();comp=json.loads((OUT/'compile.json').read_bytes());sb3=sha((ROOT/'ScratchVM.sb3').read_bytes())
 assert comp['compiled'] and comp['sb3']==sb3 and comp['source']=={n:sha(b) for n,b in inputs.items()}
 result={'sb3':sb3,'passed':False,'cases':[],'runs':[]}
 def save(): (OUT/'runtime.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 save()
 with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(tmp)/'objects',result['cases'])
  try:
   for module in ['main','todoFn']:
    name=module+'.obj';raw=(OUT/name).read_bytes();assert sha(raw)==comp['units'][module]['sha256'];(w.files/name).write_bytes(raw)
   assert all(p.suffix=='.obj' for p in w.files.iterdir())
   (w.files/'project.txt').write_text('objlink main todoFn\n',encoding='utf8')
   for label,initial,stdin,wanted,markers in scenarios():
    row={'name':label,'passed':False,'input':stdin};result['runs'].append(row);save()
    assets={} if initial is None else {'tasks.txt':initial.hex()}
    if label=='exit':
     w.ev("a=>{lab.pendingAssets=a;lab.vars['v状态'].value='pending';lab.set('status','idle');lab.set('load','');vm.greenFlag()}",assets)
     w.page.wait_for_function("/^(成功|失败)/.test(lab.vars['v状态'].value)",timeout=120000)
     msg,layout,exports=w.ev("[lab.vars['v状态'].value,lab.vars['l链接布局'].value,lab.vars['l外部符号'].value]")
     result['cases'].append(dict(status=msg,layout=layout,exports=exports));print(msg,layout,flush=True);save();assert msg.startswith('成功'),msg
     image=w.exe.read_bytes();assert image.hex()==w.ev("lab.vars['vEXE'].value");result['image']=sha(image);(OUT/'linked.exe').write_bytes(image)
    else:w.ev("async a=>{lab.set('status','idle');await lab.start(lab.get('image'),a)}",assets)
    w.page.wait_for_function("lab.get('load')===''&&['input','fault','exited'].includes(lab.get('status'))",timeout=30000)
    assert w.ev("lab.get('image')")==image.hex()
    base=Path(tmp)/label;base.mkdir();file=base/'tasks.txt'
    if initial is not None:file.write_bytes(initial)
    if w.ev("lab.get('status')==='input'"):w.ev('s=>lab.feed(s,true)',stdin)
    with (base/'stdout.log').open('wb') as log:
     try:
      proc=subprocess.run([str(w.exe)],cwd=base,input=stdin.encode(),stdout=log,stderr=subprocess.PIPE,timeout=3)
      row.update(windows=proc.returncode,stderr=proc.stderr.decode('utf8','replace')[:300])
     except subprocess.TimeoutExpired:row['windows']='timeout'
    with (base/'stdout.log').open('rb') as log:row['stdout']=log.read(20000).decode('utf8','replace').replace('\r\n','\n')
    row['native_file']=file.read_bytes().hex() if file.is_file() else None;save()
    try:w.page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=18000)
    except Exception:w.ev("lab.set('action','stop')")
    row['vm']=w.ev("[lab.get('status'),lab.get('exitCode'),lab.get('output').slice(0,20000),lab.get('error'),lab.list('alloc').length,lab.list('handles').length,lab.get('pc'),lab.get('steps'),lab.get('inputAt')]");row['vm_file']=w.ev("lab.files()['tasks.txt']??null")
    state=row['vm'];row['passed']=state[:2]==['exited',0] and state[2]==row['stdout'] and state[3:6]==['',0,0] and row['windows']==0 and row['stderr']=='' and row['native_file']==row['vm_file']==wanted.hex() and 'cmd>' in row['stdout'] and all(marker in row['stdout'] for marker in markers) and state[8]==len(stdin.encode())
    row['expected_file']=wanted.hex();row['expected_fragments']=markers
    save();print(label,row['passed'],row['windows'],repr(row['stdout'][:330]),state[:2],repr(state[2][:330]),state[3:],row['native_file'],row['vm_file'],flush=True)
    if not row['passed'] and (row['windows']=='timeout' or state[0]!='exited'):break
   result['passed']=len(result['runs'])==len(list(scenarios())) and all(r['passed'] for r in result['runs']);save()
   if result['passed']:(OUT/'TodoPlus.exe').write_bytes(image)
  finally:
   save();w.close();browser.close()
 if not result['passed']:sys.exit(1)
if __name__=='__main__':main()
