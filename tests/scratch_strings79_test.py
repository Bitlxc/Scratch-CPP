from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/strings79';OUT.mkdir(exist_ok=True)
example=(ROOT/'examples/strings79/main.cpp').read_text(encoding='utf8')
program=example.split('int main()')[0]
cases=[('demo',example,0)]
traces={}
def check(label,body,expected,decl='#include <cstring>',stdout=None):
 cases.append((label,decl+'\nint main(){'+body+'}',expected))
 if stdout is not None:traces[label]=stdout
check('empty','return strlen("");',0)
check('local','const char* word="abc";return std::strlen(word);',3)
check('compare','return strcmp("xy","xy");',0)
check('case','return std::strcmp("ABC","abc")<0;',1)
check('prefix','return strcmp("ab","a")>0;',1)
check('nested','return strlen("first")+strcmp("a","a")+strlen("bc");',7)
check('utf8','return strlen("中文");',6)
check('forward','return f("hello");',5,'#include <cstring>\nint f(const char* s){return strlen(s);}')
check('nul','const char* s="abcd";return s[strlen(s)];',0)
for label,code,rc in [('underflow','2+',1),('overflow','1'*33,2),('bad opcode','25?',3),('extra operands','12',4),('empty program','',4),('dup empty',':',1)]:
 check(label,'return execute("'+code+'","quiet");',rc,program,'')
check('quiet','return execute("82-3*","quiet");',0,program,'18\n')
check('bad type','return strlen(7);','E792')
check('bad pointer','int x=1;return strcmp("1",&x);','E792')
check('missing','return strlen();','E791')
check('arity','return strcmp("one");','E791')
check('extra','return strlen("a","b");','E791')
run_cases(OUT,cases,{},traces,['2 3 + 4 *=20','7 : *=49','3 8 -=-5'],'Postfix')
