from pathlib import Path
import os,sys,subprocess,hashlib,json,zipfile,tempfile
root=Path(__file__).resolve().parents[1]
out=root/'out/multi88';out.mkdir(exist_ok=True,parents=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def inspect(p):
 with zipfile.ZipFile(p) as z:
  assert not z.testzip() and len(z.namelist())==len(set(z.namelist()))
  return {'sha256':digest(p.read_bytes()),'members':{n:digest(z.read(n)) for n in z.namelist()}}
old=inspect(root/'ScratchVM.sb3')
results=[]
with tempfile.TemporaryDirectory(dir=out) as tmp:
 for seed in ('173','953'):
  env=dict(os.environ,PYTHONHASHSEED=seed,TEMP=tmp,TMP=tmp,TMPDIR=tmp)
  subprocess.run([sys.executable,'-X','utf8','build_scratch_vm.py'],cwd=root,env=env,check=True)
  results.append(inspect(root/'ScratchVM.sb3'))
report=dict(original=old,builds=results,unchanged_content=old['members']==results[0]['members'],reproducible=results[0]==results[1])
(out/'repro.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('same contents:',report['unchanged_content'],'reproducible:',report['reproducible'],results[0]['sha256'],flush=True)
assert report['reproducible']
