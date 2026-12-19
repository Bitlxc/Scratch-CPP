from debug import ROOT
from template_test_driver import run_cases
import json,hashlib,sys
from pathlib import Path
root=ROOT/'examples/text87';out=ROOT/'out/text87';out.mkdir(exist_ok=True)
meta=json.loads((root/'sources.json').read_text());sources={}
for key,m in meta.items():
 raw=(root/m['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==m['sha256'] and (root/m['license']).is_file() and m['commit'] in m['source'];sources[key]=raw.decode()
sources['grep']=(root/'grep.cpp').read_text(encoding='utf8')
cases=[];args={};data={};traces={};saved={};errors={};filename='test data.txt'
def case(key,name,text,stdout,code=0,flags=None,stderr='',src=None):
 label=key+'-'+name;cases.append((label,src or sources[key],code));args[label]=[filename] if flags is None else flags
 data[label]=text;traces[label]=stdout;errors[label]=stderr
 if name=='main':saved[label]=key
case('rightmost','main','banana,a\nabc,z\nalpha,a\n,x\n','5\n-1\n4\n-1\n')
case('lowercase','main','Hello, WORLD!\r\n\nABC 123','hello, world!\n\nabc 123\n')
case('soiff','main','100\n -7\n+3\n\n99xyz\n','195\n')
text='Alpha\nBeta\nAlpha again\n';case('grep','main',text,'1:Alpha\n3:Alpha again\n',flags=['-n','Alpha',filename])
case('grep','count',text,'2\n',flags=['-c','Alpha',filename])
case('grep','zero',text,'0\n',1,['-c','zzz',filename])
case('grep','absent',None,'',2,['-n','x',filename])
case('grep','empty needle','\nX\n','1:\n2:X\n',flags=['-n','',filename])
case('grep','both','aaaa\nxxaa\n','2\n',flags=['-n','-c','aa',filename])
case('grep','unknown',text,'',2,['-q','a',filename])
case('grep','long','ab'*192+'abc\n','1\n',flags=['-c','ababc',filename])
case('grep','no args',None,'',2,[])
case('lowercase','usage',None,'',1,[],'usage: ./bitpos <filename>\n')
case('soiff','missing',None,'',1,[filename],'could not open file: '+filename+'\n')
case('soiff','empty','','0\n')
case('soiff','signs','\t-12\r\n +8x\nnone\n-1','-5\n')
case('rightmost','edge','a,a\nzzz,a\n'+('x'*300)+',x','0\n-1\n299\n')
case('lowercase','long','AZ09!'*75,'az09!'*75+'\n')
case('test','offset',None,'',src='int main(){string s="ababa";if(s.find("aba",1)!=2)return 1;if(s.find("",5)!=5)return 2;if(s.find("x",6)!=std::string::npos)return 3;return 0;}')
case('test','slice',None,'',src='int main(){string s="ABCDE";if(s.substr(2,99).length()!=3)return 1;if(s.substr(1,2).find_last_of(\'C\')!=1)return 2;return 0;}')
case('test','wrong find',None,'','E874',src='int main(){string s;return s.find(12);}')
case('test','wrong at',None,'','E871',src='int main(){string s;return s.at("x");}')
case('test','wrong atoi',None,'','E875',src='int main(){return atoi(15);}')
def prepare(label,page,base):
 path=base/filename;path.unlink(missing_ok=True);page.evaluate('()=>{lab.pendingAssets={};lab.note.textContent=""}')
 if data[label] is not None:
  path.write_bytes(data[label].encode())
  with page.expect_file_chooser(timeout=5000) as chooser:page.locator('#vm-open').click()
  chooser.value.set_files(str(path));page.wait_for_function('lab.note.textContent.includes("待挂载")',timeout=5000)
def verify(label,page,base):
 assert page.evaluate('lab.list("handles").length')==0,label
 raw=(base/'out/main.exe').read_bytes();assert raw[:2]==b'MZ'
 if label in saved:
  (out/(saved[label]+'.exe')).write_bytes(raw);(out/(saved[label]+'.s')).write_bytes((base/'files/main.s').read_bytes())
 return {'handles':0,'exe_sha256':hashlib.sha256(raw).hexdigest(),'source_sha256':hashlib.sha256((base/'files/main.cpp').read_bytes()).hexdigest()}
run_cases(out,cases,{},traces,[],'Text87',arguments=args,prepare_files=prepare,verify_files=verify,expected_stderr=errors)
