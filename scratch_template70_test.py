from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/template70';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/template70/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
unique={'demo':2,'reuse':1,'nested':2,'unused':0,'forward':2}
check('reuse','return convertAndAdd(3,1.5)+convertAndAdd<int,double>(4,2.5);',10)
check('nested','return int(convertAndAdd(1.5,convertAndAdd(2,3.25))*2);',13)
check('unused','return 5;',5)
check('const name','const int x=8;return convertAndAdd(x,-1.75);',7)
check('partial','return int(convertAndAdd<double>(1,2.25)*4);',13)
check('conversion','double x=1.75;return convertAndAdd<int,int>(x,2.75);',3)
check('two temps','return int(convertAndAdd(0.75+1.5,1.25)*4);',14)
check('once','int i=3;int r=convertAndAdd(i++,2);return r*10+i;',54)
check('arrays','int a[2];a[0]=5;a[1]=4;int i=0;int r=convertAndAdd(a[i++],a[1]+2);return r+i;',12)
check('second result','return int(right(1,2.75)*4);',11,'template<class A,typename B> B right(A x,const B& y){return y;}')
check('reverse','return int(rev(2,3.25)*4);',13,'template<class T,class U> T rev(U a,T b){return b;}')
check('repetition','return tri(2,1.5,5);',7,'template<class T,class U> T tri(T a,U b,T c){return a+c;}')
check('char',"return int(readOnly('A'));",65,'template<class T> T readOnly(const T& x){return x;}')
check('bool','return readOnly(true);',1,'template<class T> T readOnly(const T& x){return x;}')
check('forward','int a=7;return wrap(a,1.25);',8,vector+'template<class A,class B> A wrap(const A& a,const B& b){return convertAndAdd<A,B>(a,b);}')
observe='template<class T> T observe(T& a,const T& b){a+=2;return b;}'
check('int alias','int x=3;return observe(x,x);',5,observe)
check('double alias','double x=1.25;return int(observe(x,x)*4);',13,observe)
check('array alias','int a[2];a[0]=3;return observe(a[0],a[0]);',5,observe)
check('mix void','int a=3;change(a,2.75);return a;',5,'template<class A,class B> void change(A& x,const B& y){x+=static_cast<A>(y);}')
check('explicit return only','return int(castTo<double>(2)*2);',4,'template<class T,class U> T castTo(U x){return static_cast<T>(x);}')
check('write int','return bad(2);','E501','template<class T> T bad(const T& x){x=3;return x;}')
check('write double','return int(bad(2.25));','E501','template<class T> T bad(const T& x){x+=1.0;return x;}')
check('discard const','return bad(1);','E686','template<class T> T mut(T& x){x=2;return x;} template<class T> T bad(const T& x){return mut(x);}')
check('duplicate','return 0;','E701','template<class T,class T> T bad(T x){return x;}')
check('undeduced','return bad(1);','E702','template<class T,class U> U bad(T x){return x;}')
check('too many','return convertAndAdd<int,int,int>(1,2);','E685')
check('wrong second','return convertAndAdd<int,long>(1,2);','E685')
check('conflict','return tri(1,2,3.0);','E682','template<class A,class B> A tri(A x,B y,A z){return x;}')
check('arity','return convertAndAdd(1);','E683')
check('no pointers','int a=1;return convertAndAdd(a,&a);','E682')
check('third','return 0;','E681','template<class T,class U,class V> T bad(T x){return x;}')
run_cases(OUT,cases,unique,traces,['9','9.75','9','4.25'],'Dual')
