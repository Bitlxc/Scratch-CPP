from tests.debug import ROOT
from tests.template_test_driver import run_cases
OUT=ROOT/'out/index75';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/index75/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2}
init='Vector<double> v;v.push_back(1.25);v.push_back(2.5);'
view=init+'const Vector<double>& read=v;'
check('direct',init+'v[0]=4.25;v[0]-=0.5;v[0]*=2.0;v[0]/=1.5;return int(v[0]*4);',20)
check('index once',init+'int i=0;v[i++]+=v[1];return int(v[0]*4)+i;',16)
check('binding once',init+'int i=0;double& r=v[i++];r=2.25;return int(v[0]*4)+i;',10)
check('alias chain',init+'double& r=v[0];double& s=r;const double& t=s;r+=1.0;s+=2.0;return int(t*4);',17)
check('observe',view+'const double& r=read[1];v[1]=3.25;return int(r*4);',13)
check('move',init+'double& r=v[1];Vector<double> b=std::move(v);r+=1.0;return int(b[1]*4);',14)
check('copy',init+'Vector<double> b=v;double& r=b[1];r+=1.0;return int((b[1]-v[1])*4);',4)
check('plain','double x=1.25;double& r=x;r*=2.0;return int(x*4);',10,'')
check('array','double a[2];a[1]=1.5;double& r=a[1];r+=1.25;return int(a[1]*4);',11,'')
check('heap','double* a=new double[2];a[1]=1.5;double& r=a[1];r+=1.25;int n=int(a[1]*4);delete[] a;return n;',11,'')
check('readonly write',view+'read[0]=1.0;','E501')
check('readonly bind',view+'double& x=read[0];','E505')
check('readonly local',view+'const double& x=read[0];x+=1.0;','E501')
check('readonly escape',view+'const double& x=read[0];double& y=x;','E505')
check('wrong element','Vector<int> a;a.push_back(3);double& r=a[0];','E751')
check('temporary','double& r=1.25;','E751','')
check('expression',init+'double& r=v[0]+1.0;','E751')
check('by value',init+'double& r=v[0];','E751',vector.replace('    T& operator[]','    T operator[]'))
check('bad self','double& x=x;','E751','')
for label in ['plain','array','heap']:counts[label]=0
run_cases(OUT,cases,{},traces,['10.28','1.25','1.75','7'],'Index',counts)
