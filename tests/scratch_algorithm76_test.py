from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/algorithm76';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/algorithm76/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2,'unused':0,'wrong class':1}
unique={'demo':4,'unused':0,'reuse':1,'forward':2}
a='Vector<int> a;a.push_back(2);a.push_back(5);'
b='Vector<double> b;b.push_back(1.25);b.push_back(2.5);'
check('unused','return 3;',3)
check('empty','Vector<int> v;return sum(v);',0)
check('reuse',a+'return sum(a)+sum<int>(a);',14)
check('double',b+'return int(sum(b)*4);',15)
check('readonly',b+'const Vector<double>& v=b;return int(sum(v)*4);',15)
check('write back',a+'scale(a,3);return a[0]+a[1];',21)
check('alias',b+'const Vector<double>& v=b;scale(b,2.0);return int(sum(v)*4);',30)
check('forward',a+'return twice(a);',14,vector+'template<class X> X twice(const Vector<X>& v){return sum(v)+sum<X>(v);}')
check('mixed slots',a+'return int(combine(a,1.25)*4);',13,vector+'template<class A,class B> B combine(const Vector<A>& v,B n){return static_cast<B>(v[0])+n;}')
check('reverse',b+'return int(join(2,b)*4);',13,vector+'template<class A,class B> B join(A x,const Vector<B>& v){return static_cast<B>(x)+v[0];}')
check('two inputs',a+'Vector<int> c;c.push_back(9);return pairSum(a,c);',16,vector+'template<class T> T pairSum(const Vector<T>& a,const Vector<T>& b){return sum(a)+sum(b);}')
box='template<class V> class Box {public: V x; Box(V y){x=y;} V get() const {return x;} };'
check('other family','Box<int> b(9);return extract(b);',9,box+'template<class U> U extract(const Box<U>& b){return b.get();}')
check('wrong class','Box<int> b(9);return sum(b);','E762',vector+box)
check('scalar','int x=3;return sum(x);','E762')
check('explicit mismatch',a+'return int(sum<double>(a));','E764')
check('mixed deduction',a+'scale(a,2.5);','E682')
check('const bind',a+'const Vector<int>& v=a;scale(v,2);','E763')
check('const write',a+'return bad(a);','E501',vector+'template<class T> T bad(const Vector<T>& v){v[0]=4;return v[0];}')
check('by value','return 0;','E761',vector+'template<class T> T bad(Vector<T> v){return v[0];}')
run_cases(OUT,cases,unique,traces,['10 2.5','30 1.25'],'Algorithm',counts)
