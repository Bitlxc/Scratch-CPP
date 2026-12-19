from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/ownership74';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/ownership74/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2}
# Expose storage only in the identity probes, not in the sample API.
visible=vector.replace('    T* data = nullptr;', 'public: T* data = nullptr;')
for ty,v,w,scale in [('int','5','9','1'),('double','1.25','2.25','4')]:
 V='Vector<'+ty+'>'
 init=f'{V} a;a.push_back({v});'
 for op,copy,move in [('ctor',f'{V} b=a;',f'{V} b=std::move(a);'),('assign',f'{V} b;b.push_back({w});b=a;',f'{V} b;b.push_back({w});b=std::move(a);')]:
  check(ty+' copy '+op,init+copy+f'b.set(0,{w});return int(a.get(0)*{scale})*10+int(b.get(0)*{scale});',59)
  check(ty+' move identity '+op,init+f'{ty}* saved=a.data;'+move+f'if(a.size()!=0 || a.capacity()!=0)return 1;saved[0]={w};a.push_back({v});return int(a.get(0)*{scale})*10+int(b.get(0)*{scale});',59,visible)
 check(ty+' self copy',init+f'a=a;return int(a.get(0)*{scale})+a.size();',6)
 check(ty+' self move',init+f'a=std::move(a);return int(a.get(0)*{scale})+a.size();',6)
 check(ty+' const fallback',init+f'const {V}& view=a;{V} b=std::move(view);b.set(0,{w});return int(a.get(0)*{scale});',5)
 check(ty+' empty',f'{V} a;{V} b=a;b.push_back({v});b=std::move(a);return b.size()+b.capacity();',0)
 check(ty+' source dies',f'{V} b;{{'+init+'b=std::move(a);}'+f'return int(b.get(0)*{scale});',5)
check('copy after growth','Vector<int> a;for(int i=0;i<65;i++)a.push_back(i);Vector<int> b=a;b.push_back(99);for(int i=0;i<65;i++){if(b.get(i)!=i)return 1;}return a.size()+b.size();',131)
check('chain','Vector<int> a;a.push_back(3);Vector<int> b;Vector<int> c;c=b=std::move(a);b.set(0,8);return c.get(0)*10+b.get(0);',38)
check('null local','double* p=nullptr;p=new double[2];delete[] p;p=nullptr;delete[] p;return 0;',0,'')
counts['null local']=0
check('wrong type','Vector<int> a;Vector<double> b;b=std::move(a);','E582')
check('const target','Vector<int> a;Vector<int> b;const Vector<int>& view=a;view=b;','E501')
check('self init','Vector<double> a=std::move(a);','E582')
check('wrong pointer','double* p=nullptr;int* q=nullptr;p=q;','指针赋值类型不符','')
check('wrong field','Vector<double> a;int* p=nullptr;a.data=p;','E572',visible)
run_cases(OUT,cases,{},traces,['7 99 10','0 2.75 1.25'],'Ownership',counts)
