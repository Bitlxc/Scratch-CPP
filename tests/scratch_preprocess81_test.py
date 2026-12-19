from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/preprocess81';OUT.mkdir(exist_ok=True)
ex=ROOT/'examples/preprocess81'
cases=[('demo',(ex/'main.cpp').read_text('utf8'),0)]
def check(label,defs,expr,result):cases.append((label,defs+'\nint main(){return '+expr+';}',result))
check('object','#define SIZE 7','SIZE+1',8)
check('nested','#define INC(x) ((x)+1)\n#define DOUBLE(x) (2*(x))','DOUBLE(INC(3))',8)
check('paren','#define ADD(a,b) ((a)+(b))\nint f(int a,int b){return a*b;}','ADD(f(2,3),4)',10)
check('case','#define A 2\n#define a 7','A*10+a',27)
check('zero','#define Z() 5','Z()',5)
check('spaced','#define N (3+4)','N',7)
check('undef','#define X 4\nint f(){return X;}\n#undef X\n#define X 5','f()+X',9)
check('branch','#ifdef NEVER\n#include "absent.h"\n#ifdef DISABLED\ninvalid\n#else\ninvalid\n#endif\n#else\n#define R 6\n#endif','R',6)
check('literal','#include <cstring>\n#define ABC 9','strlen("ABC")',3)
check('extra endif','#endif','0','E811')
check('missing endif','#ifdef HIDE','0','E811')
check('bad args','#define M(a,b) a+b','M(1)','E813')
check('repeat arg','#define M(x,x) x','0','E812')
check('cycle','#define X Y\n#define Y X','X','E814')
check('duplicate else','#ifdef A\n#else\n#else\n#endif','0','E811')
check('bad directive','#unsupported X','0','E816')
run_cases(OUT,cases,{}, {},['30','60'],'Macros',headers={'math81.hpp':(ex/'math81.hpp').read_text('utf8')})
