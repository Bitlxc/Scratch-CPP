from tests.workflow import *
import shutil
SRC=ROOT/'examples/four/upstream'
HARNESS="""#include "game.cpp"
#include "ai.cpp"
using namespace c4;
int main(){
 Board b;
 int opening=chooseMove(b,Cell::Ai,3);
 if(opening!=3 && opening!=4)return 1;
 for(int i=0;i<3;++i)b.play(i,Cell::Ai);
 b.play(7,Cell::Human);
 if(chooseMove(b,Cell::Ai,4)!=3)return 2;
 if(b.moveCount()!=4 || b.at(7,7)!=Cell::Human)return 3;
 if(chooseMove(b,Cell::Human,4)!=3)return 4;
 const auto last=b.lastMove();if(!last || last->col!=7 || last->row!=7)return 5;
 for(int c=0;c<8;++c)for(int r=0;r<8;++r){
  int expected=r==7?(c<3?2:(c==7?1:0)):0;
  if(b.at(r,c)!=expected)return 6;
 }
 return 0;
}
"""
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'out').mkdir();shutil.copytree(SRC/'src',base/'files');h=json.loads((SRC/'source.json').read_text())['sha256']
  for f in (base/'files').iterdir():assert hashlib.sha256(f.read_bytes()).hexdigest()==h['src/'+f.name]
  (base/'files/main.cpp').write_text(HARNESS,encoding='utf8');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');dest=ROOT/'out/ai';dest.mkdir(exist_ok=True)
  try:
   page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');r=run(page,base,'ai',None,None,None)
  finally:
   if (base/'out/trace.json').exists():
    trace=(base/'out/trace.json').read_text(encoding='utf8');(dest/'trace.json').write_text(trace,encoding='utf8');v=json.loads(trace);i=v['游标'];print(v['状态'],v['Token'][i-8:i+8]);
   browser.close();s.shutdown()
  exe=base/'out/main.exe';shutil.copyfile(exe,dest/'AiTest.exe');shutil.copyfile(base/'files/main.s',dest/'ai.s');shutil.copyfile(SRC/'LICENSE',dest/'LICENSE');pr=subprocess.run([str(exe)],capture_output=True,timeout=6);print(pr.returncode,pr.stdout[:150]);assert pr.returncode==0;r.update(exit=pr.returncode,source=h);(dest/'report.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':main()
