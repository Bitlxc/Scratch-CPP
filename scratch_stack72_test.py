from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/stack72';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/stack72/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2,'typed':2}
check('full','Stack<int> s;for(int i=0;i<4;i++)s.push(i);if(s.push(99))return 1;return s.size()*10+s.top();',43)
check('empty','Stack<int> s;if(s.pop())return 2;return s.size();',0)
check('reuse','Stack<int> s;s.push(3);s.push(2);s.pop();s.push(5);return s.top()*10+s.size();',52)
check('separate','Stack<int> a;Stack<int> b;a.push(7);b.push(4);a.push(8);a.pop();return a.top()*10+b.top();',74)
check('precision','Stack<double> s;s.push(-2.125);s.push(1.5);s.pop();return int(s.top()*8)+20;',3)
check('typed',"Stack<char> a;Stack<bool> b;a.push('A');b.push(true);return int(a.top())+b.top();",66)
check('repeat','Stack<double> s;int sum=0;for(int i=0;i<30;i++){s.push(1.5);sum+=int(s.top()*2);s.pop();}return sum;',90)
field='template<class T> class Data { public: T v[4]; int pos; };'
check('direct','Data<int> d;d.v[0]=3;d.v[3]=5;d.v[3]+=2;return d.v[0]*10+d.v[3];',37,field)
check('index once','Data<int> d;int i=0;d.v[i++]=6;return d.v[0]*10+i;',61,field)
check('nested index','Data<double> d;d.pos=3;d.v[d.pos]=2.75;return int(d.v[d.pos]*4);',11,field)
check('two dimensions','Data<int> d;d.v[1][0]=3;d.v[0][1]=8;return d.v[1][0]*10+d.v[0][1];',38,field.replace('[4]','[2][2]'))
check('adjacent','Data<double> d;d.pos=7;d.v[2]=2.25;d.v[3]=1.75;return d.pos+int(d.v[2]*4);',16,'#include <array>\n'+field.replace('T v[4]','std::array<T, 4> v'))
check('missing','Data<int> d;return d.v;','E662',field)
check('fraction index','Data<int> d;d.v[1.5]=2;','E662',field)
check('extra','Data<int> d;return d.v[0][1];','E662',field)
check('method index','Stack<double> s;return 0;','E662',vector.replace('values[count]','values[0.5]'))
check('readonly','Stack<int> s;return 0;','E501',vector.replace('return values[count - 1];','values[0]=1;return values[0];'))
run_cases(OUT,cases,{},traces,['40 1','30 0.75','20 0.5','10 0.25'],'Stack',counts)
