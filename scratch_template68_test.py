from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/template68';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/template68/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
unique={'demo':2,'repeat':1,'nested':2,'unused':0,'recursive':1,'dependency':2,'two names':2}
check('repeat','return maximum(2,5)+maximum(4,3);',9)
check('nested','return int(maximum(1.5,2.5)*2)+maximum(2,maximum(4,6));',11)
check('unused','return 7;',7)
check('negative','return maximum(-4,-2)+8;',6)
check('expressions','int x=3;return maximum(x*2, x+4);',7)
check('once','int x=2;int y=maximum(x++,1);return x*10+y;',32)
check('locals','return int(square(1.5)*4);',9,'template<class U> U square(U x){U y=x*x;return y;}')
check('recursive','return fact(5);',120,'template<typename V> V fact(V x){if(x<=1)return 1;return x*fact(x-1);}')
check('dependency','return twice(7);',14,'template<typename T> T plusone(T x){return x+1;} template<class X> X twice(X a){return plusone(a)+a-1;}')
check('two names','return minimum(5,2)+maximum(3,4);',6,vector+'template<class T> T minimum(T a,T b){if(a<b)return a;return b;}')
check('branch doubles','return int(maximum(-1.75,-2.0)*4)+10;',3)
check('three args','return sum(1,2,3);',6,'template<typename Number> Number sum(Number a,Number b,Number c){return a+b+c;}')
check('ordinary caller','return f(2);',8,vector+'int f(int x){return maximum(x,8);}')
check('char','return int(maximum(\'A\',\'B\'));',66)
check('bool','return maximum(false,true);',1)
check('mixed types','return maximum(1,2.0);','E682')
check('wrong arity','return maximum(3);','E683')
check('no arguments','return maximum();','E683')
check('pointer','int x=3;return maximum(&x,&x);','E682')
check('duplicate','return 0;','E684',vector+'template<class U> U maximum(U a,U b){return a;}')
check('bad parameter','return 0;','E681','template<class T> T bad(T&& x){return x;}')
check('bad body','return bad(1);','missing','template<class T> T bad(T x){return missing;}')
run_cases(OUT,cases,unique,traces,['7','3.14','5'],'Template')
