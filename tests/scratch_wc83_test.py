from tests.debug import ROOT
from tests.template_test_driver import run_cases
import hashlib,json
OUT=ROOT/'out/wc83';OUT.mkdir(exist_ok=True)
raw=(ROOT/'examples/wc83/wc.cpp').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b4af7e979e8b7918716c0c1a2b4ce1e964a6269efa30648eb80d29a020add29e'
source=raw.decode('utf8')
cases=[];inputs={};traces={}
def wc(label,text):
 data=text.encode('utf8');n=len([w for w in data.replace(b'\t',b' ').replace(b'\n',b' ').split(b' ') if w])
 cases.append((label,source,0));inputs[label]=text;traces[label]=f'{data.count(bytes([10]))} {n} {len(data)}\n'
wc('demo','hello world\nScratch C++\n');wc('empty','');wc('no newline','alpha beta');wc('tabs','   \na\tb  c\n\n');wc('utf8','中文 测试\n');wc('boundary','a'*4095+' b\n');wc('spaces',' \t \n')
def case(name,src,n): cases.append((name,src,n))
case('anonymous','enum { RED, GREEN=4, BLUE }; int main(){return BLUE;}',5)
case('chain','int main(){int a,b,c;a=b=c=7;return a+b+c;}',21)
case('condition','int main(){int a=0;int b=4;while((a=b-1)>0)b=a;return b;}',1)
case('char cast','int main(){int i=321;char c=(char)i;return c;}',65)
case('const assignment','int main(){const int a=0;return (a=5);}','E501')
case('buffer type','int main(){int a=0;cin.rdbuf()->pubsetbuf(a,10);return 0;}','E831')
run_cases(OUT,cases,{},traces,['2 4 24'],'Wc',inputs=inputs)
