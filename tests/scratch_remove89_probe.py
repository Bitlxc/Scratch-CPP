"""Document a non-dereferenceable erase position in the pinned upstream project.
Run against disposable copies of a tiny data file and never edit upstream inputs."""
from tests.scratch_todo89_test import OUT, ROOT, sha, read_inputs, Workspace, sync_playwright
from pathlib import Path
import json,tempfile,subprocess,ctypes

def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 inputs=read_inputs();source=inputs['todoFn.cpp'].decode('utf8').splitlines()
 line=next(i for i,s in enumerate(source,1) if 'history.erase(history.end())' in s)
 runtime=json.loads((OUT/'runtime.json').read_bytes());image=(OUT/'TodoPlus.exe').read_bytes()
 assert runtime['passed'] and runtime['image']==sha(image) and runtime['sb3']==sha((ROOT/'ScratchVM.sb3').read_bytes())
 seed=b';general\nfirst\nsecond\n';stdin='remove 1\nexit\n'
 result={'sb3':runtime['sb3'],'image':sha(image),'upstream_line':line,'source':source[line-1].strip(),'input':stdin,'original':seed.hex(),'expected_if_removed':b';general\nsecond\n'.hex()}
 with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
  base=Path(tmp);native=base/'native';native.mkdir();exe=native/'TodoPlus.exe';exe.write_bytes(image);file=native/'tasks.txt';file.write_bytes(seed)
  with (native/'stdout.log').open('wb') as dest:
   proc=subprocess.run([str(exe)],cwd=native,input=stdin.encode(),stdout=dest,stderr=subprocess.PIPE,timeout=5)
  result.update(windows=proc.returncode,native_file=file.read_bytes().hex(),stderr=proc.stderr.decode('utf8','replace')[:500])
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,base/'vm',[])
  try:
   w.ev("async a=>{lab.set('status','idle');await lab.start(a[0],{'tasks.txt':a[1]})}",[image.hex(),seed.hex()]);w.page.wait_for_function("lab.get('load')===''&&['input','exited','fault'].includes(lab.get('status'))",timeout=30000)
   assert w.ev("lab.get('image')")==image.hex()
   w.ev('s=>lab.feed(s,true)',stdin);w.page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=25000)
   result.update(vm=w.ev("[lab.get('status'),lab.get('exitCode'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length]"),vm_file=w.ev("lab.files()['tasks.txt']"))
  finally:w.close();browser.close()
 result['functional']=result['native_file']==result['vm_file']==result['expected_if_removed'] and result['windows']==0 and result['vm'][:2]==['exited',0]
 result['original_preserved']=result['native_file']==result['vm_file']==result['original']
 (OUT/'remove-one.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(result,flush=True)
if __name__=='__main__':main()
