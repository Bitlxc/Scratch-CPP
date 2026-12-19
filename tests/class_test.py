from tests.workflow import *
CASES=[('two','''class Counter {int value=0; public: Counter(int v){this->value=v;} void add(int x){value+=x;} int read() const {return value;} }; int main(){Counter a(7);Counter b(12);a.add(3);return a.read()+b.read();}''',22),('scoped','''namespace play{ enum class Side : signed char {Empty=0, Red=1, Blue=2}; constexpr Side other(Side p){return p==Side::Red?Side::Blue:Side::Red;} class Grid {public:Grid(){clear();} void clear(){for(int i=0;i<3;i++) cells[i]=Side::Empty;}void put(int i,Side p){cells[i]=p;}int at(int i)const{return cells[i];} private: Side cells[3];};}using namespace play; int main(){Grid b;b.put(2,other(Side::Red));return b.at(2)+b.at(0);}''',2)]
CASES.append(('undo','''#include "disc.hpp"
#include "disc.hpp"
class Position {
    Disc grid[4][4]; int heights[4]; int history[16]; int used=0;
public:
    Position(){for(int i=0;i<4;++i){heights[i]=0;for(int c=0;c<4;++c)grid[i][c]=Disc::Empty;}}
    bool play(int col,Disc p){if(col<0 || col>=4 || heights[col]>=4)return false;
        int row=heights[col];grid[row][col]=p;heights[col]++;history[used]=col;++used;return true;}
    void undo(){if(used==0)return;--used;int col=history[used];heights[col]--;grid[heights[col]][col]=Disc::Empty;}
    int at(int row,int col)const{return grid[row][col];}
    int size()const{return used;}
};
int main(){Position b;Position other;b.undo();for(int i=0;i<4;++i)b.play(2,Disc::Human);
 if(b.play(2,Disc::Ai))return 70;b.undo();if(b.at(3,2)!=Disc::Empty)return 71;
 b.play(2,Disc::Ai);return 10*b.size()+b.at(3,2)+other.size();}''',42))
CASES.append(('escapes',r"""int main(){return '\n'+'\t'+'\r'+'\0';}""",32))
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'files').mkdir();(base/'out').mkdir();s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');report=[]
  try:
   page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})')
   (base/'files/disc.hpp').write_text('#pragma once\nenum class Disc {Empty,Human,Ai};\n')
   for name,src,rc in CASES:
    result=run(page,base,name,src,'',rc);report.append(result);print(result)
   (ROOT/'out/classes.json').write_text(json.dumps(report,indent=2))
  finally:browser.close();s.shutdown()
if __name__=='__main__':main()
