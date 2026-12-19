from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from pathlib import Path
import tempfile,shutil,json,subprocess,ctypes,hashlib
OUT=ROOT/'out/caravan';SRC=ROOT/'examples/caravan'
def main():
 ctypes.windll.kernel32.SetErrorMode(3);OUT.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'files').mkdir();(base/'out').mkdir();s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})')
  def compile_case(name):
   shutil.copyfile(SRC/(name+'.cpp'),base/'files/main.cpp')
   try:result=run(page,base,name,None,None,None)
   finally:
    state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));i=state['游标'];print(state['状态'],state['Token'][max(0,i-7):i+7],flush=True)
   return result
  def play(keys,rc=0):
   exe=base/'out/main.exe';vm=page.evaluate("""([hex,keys])=>{const c=new BlockCPU(hex);c.feed(keys,true);c.run(30000000);return {error:c.error,pc:c.pc,output:c.output,exit:c.exit,live:c.allocs.size,peak:c.peakLive,growths:c.growths,steps:c.steps}}""",[exe.read_bytes().hex(),keys]);print(vm['error'],vm['exit'],vm['live'],vm['output'][-150:],flush=True)
   r=subprocess.run([str(exe)],input=keys.encode(),capture_output=True,timeout=6,cwd=base/'out');out=r.stdout.decode(errors='replace').replace('\r\n','\n');print('Windows',r.returncode,repr(out[-145:]),flush=True)
   assert out==vm['output'] and r.returncode==vm['exit']==rc and (rc or vm['live']==0)
   return vm
  try:
   inv=compile_case('inventory');report=play('');assert report['output']=='129:13:Xronze:Bronze\n128:Ash:7:381:Reused\nAsh:128:1\n'
   shutil.copyfile(SRC/'route.hpp',base/'files/route.hpp');game=compile_case('main');game['inventory']={**inv,**report};game['sessions']=[]
   for name,keys,marks in [
       ('win','baahaahaa',['New spear equipped','Star lance','CARAVAN SAFE  HP 10  Gold 6']),
       ('repair','naaraq',['Weapon broken','Moon axe  ATK 8  Uses 2','Camp closed']),
       ('shop','hbbnq',['Already at full health','Not enough gold','Inventory (3)']),
       ('defeat','aaanraan',['Rewind?','CARAVAN LOST']),
       ('rewind','aaanraayq',['Checkpoint restored.','Camp closed'])]:
    result=play(keys+'\n');text=result['output'];assert all(m in text for m in marks),(name,text[-650:]);
    if name=='rewind':
     last=text.split('\x1b[2J')[-1];assert all(m in last for m in ['HP 10    Gold 8    Rewind 0','Ember bow  ATK 8  Uses 2','Moon axe  ATK 8  Uses 1','Copper pike  ATK 4  Uses 0','Ash rider   HP 16']),last
    if name=='rewind':assert 'Inventory (3)' in last and 'Gold 8' in last
    game['sessions'].append(dict(case=name,keys=keys,**result))
   page.wait_for_function("lab.cpu.status==='input'");page.locator('#vm-input').fill('baa');page.locator('#vm-input').press('Enter');page.wait_for_function("lab.cpu.status==='input'&&lab.cpu.output.includes('Ash rider')");page.wait_for_timeout(200);page.locator('canvas[data-compiler-stage]').first.screenshot(path=str(OUT/'stage.png'))
   for f,n in [(base/'out/main.exe','Caravan.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','caravan.s')]:shutil.copyfile(f,OUT/n)
   (OUT/'report.json').write_text(json.dumps(game,indent=2,ensure_ascii=False),encoding='utf8');print('PASS',game['bytes'],len(game['sessions']),game['inventory']['peak'])
  finally:browser.close();s.shutdown()
if __name__=='__main__':main()
