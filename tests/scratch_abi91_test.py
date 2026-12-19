"""Ensure different C++ calling contracts do not bind to one COFF symbol.
Only inspect object symbol tables for mismatches: never execute invalid calls."""
from tests.scratch_multi88_test import Workspace, ROOT, sha, sync_playwright, inspect_obj
from pathlib import Path
import json,sys,struct,tempfile
OUT=ROOT/'out/abi91'; OUT.mkdir(parents=True,exist_ok=True)
def symbols(raw):
 inspect_obj(raw);at,n=struct.unpack_from('<II',raw,8);pool=at+18*n;result={}
 for i in range(n):
  address=at+18*i;start,offset,_,section,_,storage,aux=struct.unpack_from('<IIIhHBB',raw,address)
  if start or storage!=2:continue
  name=raw[pool+offset:raw.index(b'\0',pool+offset)].decode('ascii')
  if name.startswith('fn:inspect$'):result[name]=section
 return result

def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[],'passed':False};target=OUT/('baseline.json' if '--baseline' in sys.argv else 'report.json')
 if '--baseline' in sys.argv and target.exists():raise RuntimeError('refuse to overwrite baseline')
 with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(tmp)/'abi',[])
  try:
   prefix='#include <string>\n#include <vector>\nusing Rows=std::vector<std::string>;\n'
   inputs=[('text','std::string','std::string s="abc";'),('rows','Rows','Rows s;s.push_back("abc");')]
   for label,typ,local in inputs:
    for mode,sem in [('value',typ),('ref',typ+'&'),('const_ref','const '+typ+'&')]:
     name=label+'_'+mode;decl='int inspect('+sem+' arg)';declared=prefix+decl+';int main(){'+local+'return inspect(s);}'
     defined=prefix+decl+'{return arg.size();}'
     (w.files/'client.cpp').write_text(declared,encoding='utf8');(w.files/'impl.cpp').write_text(defined,encoding='utf8')
     w.build('objcompile client impl');entries=[]
     for module in ('client','impl'):
      raw=(w.files/(module+'.obj')).read_bytes();info=symbols(raw);assert len(info)==1,info;entries.append(next(iter(info)));(OUT/(name+'_'+module+'.obj')).write_bytes(raw)
     report['cases'].append(dict(name=name,client=entries[0],impl=entries[1],matches=entries[0]==entries[1]));print(name,entries,flush=True)
   if '--baseline' not in sys.argv:
    report['links']=[]
    assert len(set(row['impl'] for row in report['cases']))==6
    for label,_,_ in inputs:
     for client in ('value','ref','const_ref'):
      (w.files/'client.obj').write_bytes((OUT/(label+'_'+client+'_client.obj')).read_bytes())
      for impl in ('value','ref','const_ref'):
       (w.files/'impl.obj').write_bytes((OUT/(label+'_'+impl+'_impl.obj')).read_bytes())
       if client==impl:w.build('objlink client impl','',3 if label=='text' else 1)
       else:w.build('objlink client impl',error='未定义符号')
       report['links'].append(dict(label=label,client=client,impl=impl,actual=w.log[-1]))
    (w.files/'bad.cpp').write_text(prefix+'int inspect(std::string s); int inspect(std::string& s){return 0;}')
    w.build('objcompile bad',error='E951');report['conflict']=w.log[-1]
  finally:w.close();browser.close();target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 report['distinct']=len(set(x['impl'] for x in report['cases']));report['passed']=report['distinct']==6 and all(x['matches'] for x in report['cases']);target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('distinct',report['distinct'])
 if not report['passed']:sys.exit(1)
if __name__=='__main__':main()
