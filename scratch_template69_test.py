from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/template69';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/template69/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
unique={'demo':3,'reuse':1,'forward':2,'nested':2,'unused':0}
check('reuse','int a=3,b=9;swapValues(a,b);swapValues<int>(a,b);return 10*a+b;',39)
check('alias','int a=7;swapValues(a,a);return a;',7)
check('unused','return 3;',3)
check('negative','int x=-3,y=4;swapValues<int>(x,y);return x-y;',7)
check('char',"char x='a',y='b';swapValues(x,y);return int(x);",98)
check('bool','bool a=true,b=false;swapValues<bool>(a,b);return 10*a+b;',1)
check('double','double x=1.75,y=-2.5;swapValues(x,y);return int((y-x)*4);',17)
check('forward','double x=1.25,y=3.75;forward(x,y);return int(x*4-y*4);',10,vector+'template<class U> void forward(U& x,U& y){swapValues<U>(x,y);}')
check('reference alias','int a=2,b=5;int& r=a;swapValues(r,b);return a*10+b;',52)
check('arrays once','int v[2];v[0]=2;v[1]=5;int i=0;swapValues(v[i++],v[1]);return v[0]*10+v[1]+i;',53)
check('double arrays','double v[2];v[0]=1.25;v[1]=2.75;swapValues(v[0],v[1]);return int(v[0]*4);',11)
check('nested','int a=2;double x=1.5;addTo<double>(x,addTo<int>(a,3.7));return int(x*2)+a;',18)
check('once','int x=2,y=3;addTo(x,y++);return 10*x+y;',54)
check('explicit int','int x=1;return addTo<int>(x,2.75);',3)
check('explicit double','double x=1.5;return int(addTo<double>(x,2)*2);',7)
check('less than','int x=1;return x<2;',1)
check('by value','return int(maximum<double>(1,1.75)*4);',7,'template<class T> T maximum(T a,T b){if(a>b)return a;return b;}')
check('const','const int a=1;int b=2;swapValues(a,b);','E686')
check('literal','int a=1;swapValues(a,2);','E686')
check('temporary','int a=1;swapValues(a,a+1);','E686')
check('mismatch','int a=1;double b=2.0;swapValues(a,b);','E682')
check('explicit mismatch','int a=1,b=3;swapValues<double>(a,b);','E686')
check('two types','int a=1;swapValues<int,int>(a,a);','E685')
check('unknown type','int a=1;swapValues<long>(a,a);','E685')
check('arity','int a=1;swapValues<int>(a);','E683')
check('const alias','int a=1;const int& x=a;swapValues(x,a);','E686')
check('pointer','int a=3;int* p=&a;swapValues(p,p);','E682')
run_cases(OUT,cases,unique,traces,['7 3','3 7','2.5 1.25','3.5'],'Reference')
