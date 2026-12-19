from debug import ROOT
from template_test_driver import run_cases
import hashlib
OUT=ROOT/'out/file85';OUT.mkdir(exist_ok=True)
example=ROOT/'examples/file85'
source=(example/'main.cpp').read_text(encoding='utf8')
cases=[];arguments={};traces={};fixtures={};outputs={}
def case(label,args,code,stdin=None,result=None,src=source,trace=''):
 cases.append((label,src,code));arguments[label]=args;fixtures[label]=stdin;outputs[label]=result
 if isinstance(code,int):traces[label]=str(len(result))+'\n' if result is not None and src==source else trace
for label,mode,data in [('demo','upper',(example/'sample.txt').read_bytes()),('empty','copy',b''),('binary','copy',bytes(range(256))),('utf8','lower','中文 Test A-Z\r\n'.encode()),('boundary','upper',b'aZ0_\0\xff'*80)]:
 case(label,[mode,'in file.txt','out.bin'],0,data,{'upper':data.upper(),'lower':data.lower(),'copy':data}[mode])
case('usage',[],1,trace='File85 copy|upper|lower input output\n')
case('missing',['copy','missing.txt','out.bin'],4)
case('option',['bad','in file.txt','out.bin'],2,b'no')
case('same',['copy','in file.txt','in file.txt'],3,b'safe')
case('failed output',['copy','in file.txt','missing/out.bin'],5,b'ok')
case('eof',[],0,b'Q',src='int main(){ifstream f("data.txt");char c=0;f.get(c);f.get(c);if(!f.fail())return 1;if(!f.is_open())return 2;f.close();if(f.is_open())return 3;return c-81;}')
case('closed read',[],0,b'A',src='int main(){ifstream f("data.txt");char c=42;f.close();if(f.get(c))return 1;if(!f.fail())return 2;return c-42;}')
case('closed write',[],0,src='int main(){ofstream f("closed.bin");f.close();f.put(65);if(!f.fail())return 1;return 0;}')
case('integer',[],0,src='int main(){ofstream f("num.sav"); f<<17<<23;f.close();ifstream g("num.sav");int x=0;int y=0;g>>x>>y;g.close();return x+y-40;}')
for label,body,err in [('name','ifstream f(17);','E851'),('read int','ifstream f("a.txt");int c=0;f.get(c);','E854'),('direction','ofstream f("a.txt");char c=0;f.get(c);','E853'),('write string','ofstream f("a.txt");f.put("abc");','E855'),('dot path','ifstream f("../x.txt");','E852')]:
 case(label,[],err,src='int main(){'+body+'return 0;}')
def prepare(label,page,base):
 for n in ('out.bin','data.txt','in file.txt','num.sav'):(base/n).unlink(missing_ok=True)
 page.evaluate('()=>{lab.pendingAssets={};lab.note.textContent=""}')
 if fixtures[label] is not None:
  path=base/('data.txt' if label in ('eof','closed read') else 'in file.txt');path.write_bytes(fixtures[label])
  with page.expect_file_chooser(timeout=5000) as chooser:page.locator('#vm-open').click()
  chooser.value.set_files(str(path));page.wait_for_function('lab.note.textContent.includes("待挂载")',timeout=5000)
def verify(label,page,base):
 files=page.evaluate('lab.files()');expected=outputs[label]
 assert page.evaluate('lab.list("handles").length')==0,label
 if expected is None:
  assert not (base/'out.bin').exists() and 'out.bin' not in files,label
  if label=='same':assert (base/'in file.txt').read_bytes()==bytes.fromhex(files['in file.txt'])==b'safe'
  return {'handles':0}
 native=(base/'out.bin').read_bytes();virtual=bytes.fromhex(files['out.bin']);assert native==virtual==expected,(label,native[:20],virtual[:20])
 if label=='demo':
  with page.expect_download(timeout=5000) as d:page.get_by_text('↓ out.bin',exact=True).click()
  d.value.save_as(OUT/'out.bin');assert (OUT/'out.bin').read_bytes()==expected
 return {'bytes':len(expected),'sha256':hashlib.sha256(native).hexdigest(),'handles':0}
run_cases(OUT,cases,{},traces,traces['demo'].splitlines(),'File85',arguments=arguments,prepare_files=prepare,verify_files=verify)
