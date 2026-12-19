from tests.debug import *
from pathlib import Path
import tempfile,shutil,subprocess,json,io
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
cases={'main':'','ttt/TicTacToe':'1 1 4 2 5 3 n\n\n2\n','board/BoardTest':'','ai/AiTest':'','original-four/ConnectFour':'abc\n1\ny\n4\n','guess/Guess':'0\n','four/Four':'1\n4\n0\n','reversi/Reversi':'1\ne3\nu\nq\n'}
def native(k):
 exe=Path('out',k+'.exe');r=subprocess.run([str(exe.resolve())],input=cases[k].encode(),capture_output=True,timeout=12);return k,(exe.read_bytes().hex(),r.stdout.decode().replace('\r\n','\n'),r.returncode)
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 base=Path(td).resolve();(base/'files').mkdir();(base/'out').mkdir();src=base/'files/main.cpp';shutil.copyfile('examples/demo.cpp',src);s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');results=[]
 try:
  page=open_editor(browser,s);page.set_default_timeout(12000);page.on('pageerror',lambda e:print('ERROR',e))
  def button(name):page.locator('#vm-'+name).click()
  def state(v):page.wait_for_function('lab.cpu?.status==="'+v+'"')
  def key(text):page.locator('#vm-input').fill(text);page.locator('#vm-input').press('Enter')
  def snap(n):
   page.wait_for_timeout(250);page.screenshot(path='out/vm-screen.png');stage=page.locator('canvas[data-compiler-stage]').first;img=Image.open(io.BytesIO(stage.screenshot())).convert('RGB');img.save('out/'+n+'.png');print(n,img.size,img.getpixel((100,190)),len([1 for r,g,b in img.crop((8,36,125,107)).getdata() if min(r,g,b)>160]),flush=True)
  page.evaluate('vm.greenFlag()');state('exited');snap('vm-demo');assert 'helloworld' in page.evaluate('lab.cpu.output');assert page.evaluate('lab.terminal.drawn')>100
  page.locator('#pen-debug summary').click();page.locator('#vm-bp').fill('0x2004');button('set');button('restart');button('run');state('paused');print('debug',page.evaluate('[lab.cpu.pc,lab.cpu.steps]'));assert page.evaluate('lab.cpu.pc===8196');button('step');assert page.evaluate('lab.cpu.steps===2');button('clear');button('run');state('exited');page.locator('#pen-debug summary').click()
  src.write_text('#include <iostream>\nusing namespace std; int main(){int x; cout<<"Enter number: ";cin>>x;cout<<"square="<<x*x<<endl;return 7;}',encoding='utf8');page.evaluate('vm.greenFlag()');state('input');key('12');state('exited');assert page.evaluate('lab.cpu.exit===7 && lab.cpu.output.includes("square=144")')
  with page.expect_file_chooser() as event:button('open')
  event.value.set_files(str(Path('out/ttt/TicTacToe.exe').resolve()));state('paused');button('run');state('input');key('1');state('input');key('5');state('input');snap('vm-game');assert 'Player O' in page.evaluate('lab.cpu.output');button('stop');state('stopped')
  src.write_text('int main(){int n=0;while(1){n++;}}',encoding='utf8');page.evaluate('vm.greenFlag()');state('running');button('pause');state('paused');steps=page.evaluate('lab.cpu.steps');button('step');assert page.evaluate('lab.cpu.steps')==steps+1;button('stop');state('stopped')
  src.write_text('int main(){int x=0;return 4/x;}',encoding='utf8');page.evaluate('vm.greenFlag()');state('fault');assert '除数为零' in page.evaluate('lab.cpu.error')
  with page.expect_file_chooser() as event:button('open')
  event.value.set_files(str(Path('out/hangman/Hangman.exe').resolve()));state('paused');button('run');state('input');key('7');state('input');assert 'valid alphabet' in page.evaluate('lab.cpu.output')
  for c in 'qzxwvfkbhj':
   key(c);state('input')
   if page.evaluate('lab.cpu.output.endsWith("(Y/N): ")'):break
  assert page.evaluate('lab.cpu.output.includes("Game Over!")');key('y');state('input');assert page.evaluate('lab.cpu.output.split("ADVANCED HANGMAN").length===3');button('eof');state('exited')
  print('PASS pause / single-step / divide error / hangman replay / EOF')
  with ThreadPoolExecutor() as pool:refs=dict(pool.map(native,cases))
  for k,(hexdata,text,rc) in refs.items():
   result=page.evaluate('([hex,input])=>{const m=new BlockCPU(hex);m.feed(input,true);m.run(80000000);return {exit:m.exit,state:m.status,output:m.output,error:m.error,count:m.steps}}',[hexdata,cases[k]])
   passed=result['state']=='exited' and result['exit']==rc and result['output']==text;print(k,passed,result['state'],result['error'],result['count'],result['output'][-75:] if not passed else '',flush=True);results.append(dict(case=k,match=passed,steps=result['count'],error=result['error']))
  assert all(d['match'] for d in results)
  Path('out/vm-tests.json').write_text(json.dumps(dict(ui=['green flag','stage pen','breakpoint','single step','stdin','open EXE','pause loop','divide fault','hangman replay','EOF'],native_comparisons=results),indent=2),encoding='utf8')
 finally:browser.close();s.shutdown()
