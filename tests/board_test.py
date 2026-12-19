from tests.workflow import *
import shutil
SRC=ROOT/'examples/four/upstream'
HARNESS="""#include "game.cpp"
using namespace c4;
int main(){
 Board b;
 if(b.moveCount()!=0)return 1;
 if(b.play(-1,Cell::Human))return 2;
 if(!b.play(3,Cell::Human))return 3;
 if(b.at(7,3)!=Cell::Human)return 4;
 if(!b.play(3,Cell::Ai))return 5;
 const auto m=b.lastMove();
 if(!m || m->row!=6 || m->col!=3)return 6;
 b.undo();if(b.at(6,3)!=Cell::Empty || b.moveCount()!=1)return 7;
 const auto prev=b.lastMove(); if(!prev || prev->row!=7 || prev->col!=3)return 16;
 b.undo();b.undo();if(b.moveCount()!=0)return 8;
 const auto none=b.lastMove();if(none)return 17;
 for(int i=0;i<8;++i){if(!b.play(2,Cell::Human))return 9;}
 if(b.play(2,Cell::Ai))return 10;
 if(!b.lastMoveWins())return 11;
 for(int i=0;i<8;++i)b.undo();
 if(b.evaluate(Cell::Ai)!=0)return 12;
 for(int i=0;i<3;++i)b.play(i,Cell::Human);
 if(b.lastMoveWins())return 13;
 if(b.evaluate(Cell::Human)<=0)return 14;
 b.play(3,Cell::Human);if(!b.lastMoveWins())return 15;
 return 0;
}
"""
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'out').mkdir();shutil.copytree(SRC/'src',base/'files');h=json.loads((SRC/'source.json').read_text())['sha256']
  for f in (base/'files').iterdir():assert hashlib.sha256(f.read_bytes()).hexdigest()==h['src/'+f.name]
  (base/'files/main.cpp').write_text(HARNESS,encoding='utf8');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');dest=ROOT/'out/board';dest.mkdir(exist_ok=True)
  try:
   page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');r=run(page,base,'board',None,None,None)
  finally:
   if (base/'out/trace.json').exists():
    trace=(base/'out/trace.json').read_text(encoding='utf8');(dest/'trace.json').write_text(trace,encoding='utf8');v=json.loads(trace);i=v['游标'];print(v['状态'],v['Token'][i-8:i+8]);
   browser.close();s.shutdown()
  exe=base/'out/main.exe';shutil.copyfile(exe,dest/'BoardTest.exe');shutil.copyfile(base/'files/main.s',dest/'board.s');shutil.copyfile(SRC/'LICENSE',dest/'LICENSE');pr=subprocess.run([str(exe)],capture_output=True,timeout=6);print(pr.returncode,pr.stdout[:150]);assert pr.returncode==0;r.update(exit=pr.returncode,source=h);(dest/'report.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':main()
