from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/buffer80';OUT.mkdir(exist_ok=True)
example=(ROOT/'examples/buffer80/main.cpp').read_text(encoding='utf8')
cases=[];inputs={};traces={}
def live(name,data,result):
 cases.append((name,example,0));inputs[name]=data;traces[name]=result
def check(name,body,expected,decl=''):
 cases.append((name,'#include <cstring>\n'+decl+'\nint main(){'+body+'}',expected))
live('demo','help\n  2 3 + 4 *\n2+\n7:*\n3 8 -\nquit\n9\n','ops: + - * : | quit\n20\nerror 1\n49\n-5\n')
live('eof','\n\n2?\n82-3*','error 3\n18\n')
live('long','9'*256+'\n'+' '*254+'3\n5','line too long\n3\n5\n')
live('empty','','')
check('packed','char a[4];a[0]=65;a[1]=66;a[2]=0;return strcmp(a,"AB");',0)
check('init','char a[4]="abc";return strlen(a);',3)
check('empty copy','char a[3];strcpy(a,"xy");strcpy(a,"");return strlen(a);',0)
check('append base','char a[5];strcpy(a,"ab");char* p=strcat(a,"cd");p[0]=90;return strcmp(a,"Zbcd");',0)
check('step','char a[5]="abc";char* p=a;p++;p[0]=88;p--;return strcmp(p,"aXc");',0)
check('once','char a[3];int i=0;a[i++]=65;a[i]=0;return i+strlen(a);',2)
check('nested','char a[10];char b[5];return strlen(strcpy(a,strcpy(b,"test")));',4)
check('parameter','char s[6];fill(s);return strcmp(s,"hello");',0,'void fill(char* p){strcpy(p,"hello");}')
check('utf8','char a[7]="中文";return strlen(a);',6)
check('literal destination','strcpy("a","b");','E801')
check('const destination','const char* s="abc";strcat(s,"b");','E801')
check('readonly argument','fill("a");','E801','void fill(char* p){p[0]=0;}')
check('small','char a[3]="abc";','E803')
check('bad source','char a[8];strcpy(a,7);','E792')
check('fractional index','char a[2];a[0.5]=65;','E775')
check('array assignment','char a[3];a="ok";','E805')
run_cases(OUT,cases,{},traces,traces['demo'].splitlines(),'Console',inputs=inputs)
