from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/vector73';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/vector73/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2}
check('empty','Vector<int> a;return a.size()+a.capacity();',1)
check('exact','Vector<int> a;for(int i=0;i<16;i++)a.push_back(i);return a.capacity()+a.get(15);',31)
check('next','Vector<double> a;for(int i=0;i<17;i++)a.push_back(i*0.5);return a.capacity()+int(a.get(16));',40)
check('independent','Vector<int> a;Vector<int> b;a.push_back(5);b.push_back(6);a.push_back(1);return a.get(0)*10+b.get(0);',56)
check('self value','Vector<double> a;a.push_back(1.75);a.push_back(a.get(0));return int(a.get(1)*4);',7)
check('scoped','int sum=0;for(int i=0;i<8;i++){Vector<int> v;v.push_back(i);v.push_back(i+1);sum+=v.get(1);}return sum;',36)
check('early return','Vector<double> v;v.push_back(2.25);if(v.size()==1)return int(v.get(0)*4);return 0;',9)
field='template<class T> class Buffer {public: T* data;int pos;Buffer(){data=new T[4];pos=3;} ~Buffer(){delete[] data;} };'
check('public int','Buffer<int> a;a.data[0]=4;a.data[3]=7;a.data[3]+=2;return a.data[0]*10+a.data[3];',49,field)
check('public double','Buffer<double> a;a.data[0]=1.5;a.data[a.pos]=2.25;a.data[3]+=a.data[0];return int(a.data[a.pos]*4);',15,field)
check('once','Buffer<int> a;int i=0;a.data[i++]=7;return a.data[0]*10+i;',71,field)
check('nested','Buffer<int> a;a.data[0]=3;a.data[3]=8;return a.data[a.data[0]];',8,field)
check('bad index','Buffer<double> a;a.data[1.5]=2.0;','E731',field)
check('bad read','Buffer<int> a;return a.data[0.5];','E731',field)
check('bad length','Buffer<int> a;return 0;','E732',field.replace('new T[4]','new T[2.5]'))
check('bad field','Buffer<double> a;a.data=new int[2];','E572',field)
run_cases(OUT,cases,{},traces,['513 1024','-7 1529','-0.125 127.875'],'Vector',counts)
