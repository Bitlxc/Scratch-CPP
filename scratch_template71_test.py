from debug import ROOT
from template_test_driver import run_cases
OUT=ROOT/'out/template71';OUT.mkdir(exist_ok=True)
cases=[]
example=(ROOT/'examples/template71/main.cpp').read_text(encoding='utf8')
cases.append(('demo',example,0))
vector=example.split('int main()')[0]
def check(label,body,expected,decl=vector):
 cases.append((label,decl+'\nint main(){\n'+body+'\n}',expected))
traces={}
counts={'demo':2,'unused':0,'different':2,'two names':2}
check('unused','return 7;',7)
check('getters','Pair<int,double> a(5,1.75);return a.getFirst()+int(a.getSecond()*4);',12)
check('direct','Pair<int,int> a(5,2);a.first=7;return a.first+a.second;',9)
check('direct double','Pair<double,int> a(1.25,3);a.first=2.5;return int(a.first*4)+a.second;',13)
check('different','Pair<int,int> a(2,3);Pair<double,double> b(2.5,1.25);return a.getSecond()+int(b.getFirst()*4);',13)
check('reuse','Pair<int,int> a(1,2);Pair<int,int> b(3,4);a.setFirst(7);return a.getFirst()+b.getFirst();',10)
check('char bool',"Pair<char,bool> a('A',true);return int(a.getFirst())+a.getSecond();",66)
box='template<class V> class Box {public: V value; Box(V x){value=x;} V get() const {return value;} };'
check('one','Box<double> b(2.25);return int(b.get()*4);',9,box)
check('two names','Box<int> b(3);Pair<int,int> p(5,2);return b.get()+p.getFirst();',8,box+vector.replace('#include <iostream>',''))
check('no ctor','Cell<int> c;c.n=8;return c.n;',8,'template<class X> class Cell {public: X n;};')
check('local','Box<int> b(4);return b.get();',8,box.replace('return value;','V y=value+value;return y;'))
check('function','Pair<int,int> a(4,8);return sum(a.getFirst(),a.getSecond());',12,vector+'template<class V> V sum(V x,V y){return x+y;}')
check('too few','Pair<int> p(1,2);','E713')
check('too many','Box<int,int> b(1);','E713',box)
check('unsupported','Pair<int,long> p(1,2);','E712')
check('duplicate','return 0;','E711',box+box)
check('const method','Box<int> b(2);return b.get();','E501',box.replace('return value;','value=1;return value;'))
check('unknown','Box<int> b(2);return missing;','missing',box)
run_cases(OUT,cases,{},traces,['9 2.75','1.25 4','8 3.5'],'Pair',counts)
