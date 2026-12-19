from debug import ROOT
from template_test_driver import run_cases
import json
OUT=ROOT/'out/argv84';OUT.mkdir(exist_ok=True)
source=(ROOT/'examples/argv84/main.cpp').read_text(encoding='utf8')
cases=[];arguments={};traces={};inputs={}
def case(label,src,args,code,stdout=''):
 cases.append((label,src,code));arguments[label]=args
 if isinstance(code,int):traces[label]=stdout
for name,args in [('demo',['-n','a b','']),('none',[]),('escaped',['"quoted"','C:\\dir name\\','a\\"b','*','-10']),('many',['x']*65)]:
 case(name,source,args,len(args),''.join(f'{i}:{len(s)}:{s}\n' for i,s in enumerate(args,1)))
case('option',source,['--help'],0,'usage: Argv [words...]\n')
def main(body):return 'int main(int n, char** v){'+body+'}'
case('double index',main('return v[n-1][1];'),['aB'],66)
case('write',main("char* s=v[1]; v[1][0]='Z'; v[2]=s; cout<<v[2];return 0;"),['cat','dog'],0,'Zat')
case('offset',main('char** p=v+1; p++; return **p;'),['a','b'],98)
case('sentinel',main('if(v[n]==nullptr)return n; return 99;'),['a',''],3)
case('helper','int first(char* a[]){return a[1][0];}'+main('return first(v);'),['D'],68)
case('stdin',main('int x=0;cin>>x;cout<<v[1];return x+n;'),['42'],9,'42');inputs['stdin']='7\n'
case('wrong rank','int main(int n,char* v){return 0;}',[],'E840')
case('bad index',main('return v["abc"][0];'),[],'E842')
case('bad pointer',main('char** a=v[1];return 0;'),[],'E841')
case('wrong helper','int first(char** p){return 0;}'+main('return first(v[0]);'),[],'E841')
case('bad write',main('v[1]=42;return 0;'),[],'E801')
def check_panel(page):
 ev=page.evaluate;field=page.locator('#vm-args');reset=page.locator('#vm-reset');note=page.locator('#vm-note')
 old=ev("lab.get('image')")
 for raw in ['[','[1]',r'["\u0000"]',json.dumps(['x']*129),json.dumps(['y'*16384])]:
  field.fill(raw);reset.click()
  assert '启动参数' in note.text_content() and ev("lab.get('output')")==traces['demo'] and ev("lab.get('load')")==''
 field.fill('["--help"]');reset.click()
 page.wait_for_function("lab.get('status')==='exited' && lab.get('output').includes('usage:')",timeout=10000)
 assert ev("lab.get('image')")==old and ev("lab.get('exitCode')")==0
 field.fill('[');ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';lab.set('status','idle');vm.greenFlag()}")
 page.wait_for_function("String(lab.vars['v状态'].value).includes('VM 未启动')",timeout=20000)
 assert ev("lab.get('load')")=='' and ev("lab.get('status')")== 'idle'
 return dict(rejected=5,resetSameImage=True,invalidGreenFlagStopped=True)
run_cases(OUT,cases,{},traces,traces['demo'].splitlines(),'Argv',inputs=inputs,arguments=arguments,check_panel=check_panel)
