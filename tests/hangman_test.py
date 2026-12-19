from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import ctypes, hashlib,json,re,shutil,subprocess,tempfile,threading
D=ROOT/'examples/hangman';OUT=ROOT/'out/hangman'
CASES=[('heap','int main(){int *p=new int(12); *p+=5;int x=*p;delete p;return x;}',17),('array-new','int main(){int *p=new int[3];p[2]=27;int v=p[2];delete[] p;return v;}',27),('aliases','int main(){int x=8;int &r=x;int *p=&x; r+=4; *p+=r;return x;}',24),('strings', '''#include <string>
using namespace std; int main(){string a="hello"; string b(a.size(),'x');b[2]='y'; if(b=="xxyxx")return 33;return 1;}''',33),('record-vector','''#include <string>
#include <vector>
using namespace std;struct Item{string text;vector<string> entries;};int main(){vector<Item> v={{"a",{"ab"}},{"b",{"c","def"}}};Item k=v[1];return k.entries[1].length()+v.size();}''',5)]

def play(path,source):
 words={k:re.findall('"([a-z]+)"',w) for k,w in re.findall(r'\{"(\w+)",\s*\{([^}]+)\}',source)}
 log=[]
 with subprocess.Popen([str(path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
  timer=threading.Timer(10,p.kill);timer.start()
  try:
   def turn(key=''):
    if key:p.stdin.write((key+'\n').encode());p.stdin.flush()
    data=bytearray()
    while not data.endswith((b'Enter a letter: ',b'Play Again? (Y/N): ',b'Thanks for playing!')):
     c=p.stdout.read(1)
     if not c:raise RuntimeError((p.poll(),data[-280:],log[-1:]))
     data+=c
    text=data.decode().replace('\r','');log.append(dict(key=key,out=text));return text
   def options(text):
    cat=re.search(r'Category: (\w+)',text)[1];size=len(re.search(r'Word: (.*)',text)[1].split());return [w for w in words[cat] if len(w)==size]
   out=turn();pool=options(out);assert 'valid alphabet' in turn('7')
   assert 'Wrong!' in turn('Q');assert 'already guessed' in turn('q')
   guessed={'q'}
   for _ in range(20):
    letter=max(sorted(set(''.join(pool))-guessed),key=lambda ch:sum(ch in w for w in pool));guessed.add(letter);out=turn(letter)
    if 'Congratulations!' in out:break
    pattern=''.join(re.search(r'Word: (.*)',out)[1].split());pool=[w for w in pool if ''.join(c if c in guessed else '_' for c in w)==pattern]
    assert 'Guessed letters: '+' '.join(sorted(guessed)) in out,(guessed,out)
   assert 'Current Score: 1' in out and 'Congratulations!' in out
   out=turn('y');pool=options(out);assert 'Guessed letters: \n' in out and 'left: 6' in out
   letters=sorted(set('abcdefghijklmnopqrstuvwxyz')-set(''.join(pool)))
   for c in letters[:6]:out=turn(c);assert 'Wrong!' in out
   assert 'Game Over!' in out and 'Current Score: 1' in out and any('word was: '+w in out for w in pool)
   assert 'Final Score: 1' in turn('n');assert p.wait(timeout=2)==0
  finally:timer.cancel()
 return log

def main():
 ctypes.windll.kernel32.SetErrorMode(3);meta=json.loads((D/'source.json').read_text());raw=(D/'hangman.cpp').read_bytes()
 for n,sha in meta['sha256'].items():assert hashlib.sha256((D/n).read_bytes()).hexdigest()==sha
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'out').mkdir();(base/'files').mkdir();s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');checks=[]
  try:
   page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');assert page.evaluate('vm.runtime.compilerOptions.enabled')
   for key,src,rc in CASES:
    print(key,flush=True);checks.append(run(page,base,key,src,'',rc))
   (base/'files/main.cpp').write_bytes(raw);report=run(page,base,'Hangman',None,None,None);print(report)
  finally:browser.close();s.shutdown()
  exe=base/'out/main.exe';report.update(upstream=meta,compiler_enabled=True,checks=checks,game=play(exe,raw.decode()));OUT.mkdir(exist_ok=True)
  for src,name in [(exe,'Hangman.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','hangman.s'),(D/'LICENSE','LICENSE')]:shutil.copyfile(src,OUT/name)
  (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('PASS: win / replay / loss / score')
if __name__=='__main__':main()
