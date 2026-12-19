from debug import ROOT
from template_test_driver import run_cases
import hashlib
OUT=ROOT/'out/echo86';OUT.mkdir(exist_ok=True)
raw=(ROOT/'examples/echo86/echo.cpp').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='055d9e7df289e753f92d81ec4fffaeca165f4b4c18d31e8261a59a0099183d03'
source=raw.decode('utf8');cases=[];arguments={};traces={};fixtures={}
def case(label,data,expected,src=source,code=0):
 cases.append((label,src,code));arguments[label]=['in file.txt'];fixtures[label]=data;traces[label]=expected
case('demo','one\r\n\nthree','one\n\nthree\n')
case('empty','','');case('missing',None,'');case('blank','\n\n','\n\n');case('utf8','中文 Test\n','中文 Test\n')
case('long','x'*1025+'\na','x'*1025+'\na\n')
case('loop','x'*777+'\n\nABC','777\n0\n3\n','int main(int n,char** v){ifstream f(v[1]); string s;while(getline(f,s)){cout<<s.size()<<endl;}return 0;}')
case('autoclose',None,'','int main(){ofstream f("done.txt"); f.put(65);return 7;}',7)
case('block',None,'','int main(){{ofstream f("done.txt");f.put(65);}ifstream r("done.txt");char x=0;r.get(x);return x;}',65)
case('closed','test','','int main(int n,char** v){ifstream f(v[1]);f.close();string s; if(getline(f,s))return 1;return 0;}')
case('fields','a'*300+',tail','300\ntail\n',"""int main(int n,char** v){std::ifstream f(v[1]);std::string line;std::getline(f,line);std::stringstream ss(line);std::string field;std::getline(ss,field,',');cout<<field.size()<<endl;std::getline(ss,field);cout<<field<<endl;return 0;}""")
case('stdin',None,'330\n','int main(){std::string s;std::getline(std::cin,s);cout<<s.length()<<endl;return 0;}')
case('wrong stream',None,'','int main(){ofstream f("done.txt");string s;getline(f,s);return 0;}','E861')
case('wrong type',None,'','int main(){ifstream f("in.txt");int s=0;getline(f,s);return 0;}','E862')
def prepare(label,page,base):
 path=base/'in file.txt';path.unlink(missing_ok=True);(base/'done.txt').unlink(missing_ok=True)
 page.evaluate('()=>{lab.pendingAssets={};lab.note.textContent=""}')
 if fixtures[label] is not None:
  path.write_bytes(fixtures[label].encode())
  with page.expect_file_chooser(timeout=5000) as chooser:page.locator('#vm-open').click()
  chooser.value.set_files(str(path));page.wait_for_function('lab.note.textContent.includes("待挂载")',timeout=5000)
def verify(label,page,base):
 assert page.evaluate('lab.list("handles").length')==0,label
 if label in ('autoclose','block'):assert (base/'done.txt').read_bytes()==bytes.fromhex(page.evaluate('lab.files()["done.txt"]'))==b'A'
 return {'handles':0}
run_cases(OUT,cases,{},traces,traces['demo'].splitlines(),'Echo86',inputs={'stdin':'x'*330+'\n'},arguments=arguments,prepare_files=prepare,verify_files=verify)
