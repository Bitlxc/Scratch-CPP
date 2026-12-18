// DOM transport only: copy EXE bytes and user actions to ordinary Scratch variables.
window.ScratchPanel=class {
 constructor(vm){
  this.vars=vm.runtime.getTargetForStage().variables;
  const panel=document.createElement('div');panel.id='scratch-panel';panel.style.cssText='position:fixed;bottom:8px;right:10px;width:430px;padding:10px;background:#eff7ff;border:1px solid #aad1df;color:#183755;border-radius:12px;z-index:99;font:13px/1.6 Consolas';
  panel.innerHTML='<b>积木 VM · x64</b> <button id="vm-open">打开 EXE 和资源</button> <button id="vm-run">运行</button> <button id="vm-pause">暂停</button> <button id="vm-step">单步</button> <button id="vm-reset">重置</button> <button id="vm-stop">停止</button> <button id="vm-view">看积木</button><br><span id="vm-status"></span><br><input id="vm-input" placeholder="输入后按回车"><button id="vm-eof">EOF</button> 断点 <input id="vm-bp" size="7" placeholder="RVA"><button id="vm-up">↑</button><button id="vm-down">↓</button><span id="vm-files"></span><span id="vm-note"></span><details><summary>寄存器</summary><div id="vm-reg"></div></details>';
  document.body.append(panel);const el=id=>panel.querySelector('#vm-'+id);
  this.note=el('note');this.downloads=el('files');this.rev=0;
  const open=document.createElement('input');open.type='file';open.accept='.exe,.sav,.bmp,.map';open.multiple=true;
  el('open').onclick=()=>open.click();open.onchange=async()=>{
   try{
    const files=[...open.files],executables=files.filter(f=>/\.exe$/i.test(f.name));
    if(executables.length!==1||files.length>65)throw Error('请选择一个 EXE 和最多 64 个资源');
    const hex=async f=>Array.from(new Uint8Array(await f.arrayBuffer()),n=>n.toString(16).padStart(2,'0')).join('');
    const assets={};for(const f of files)if(f!==executables[0]){
     if(!/^[a-z0-9_-]+\.(sav|bmp|map)$/i.test(f.name)||f.size>1048576)throw Error('资源名称或大小不支持');
     assets[f.name]=await hex(f);
    }
    if(executables[0].size>524288)throw Error('EXE 超过 512 KiB');
    await this.start(await hex(executables[0]),assets);
   }catch(e){this.note.textContent=e.message}finally{open.value=''}
  };
  const raw=(t,x,y)=>{const q=this.list('rawEvents');if(q.length<768)q.push(t,x,y)};
  const canvas=vm.runtime.renderer.canvas;
  let drag=false;
  for(const [event,type] of [['pointermove',0],['pointerdown',1],['pointerup',2]])window.addEventListener(event,e=>{
   if(!this.get('win')&&this.get('status')!=='dialog')return;
   const r=canvas.getBoundingClientRect();if(!r.width||panel.contains(e.target)&&!drag)return;
   if(!drag&&(e.clientX<r.left||e.clientX>=r.right||e.clientY<r.top||e.clientY>=r.bottom))return;
   if(type===1){drag=true;document.activeElement?.blur()}if(type===2)drag=false;
   raw(type,Math.floor((e.clientX-r.left)*1280/r.width)-640,360-Math.floor((e.clientY-r.top)*720/r.height));
  },true);
  window.addEventListener('blur',()=>{if(this.get('win'))raw(5,0,0)});
  for(const event of ['keydown','keyup'])window.addEventListener(event,e=>{
   if(event==='keydown'&&(e.ctrlKey||e.altKey||e.metaKey||e.target.matches?.('input,textarea,[contenteditable=true]')))return;
   if(!this.get('win')&&!['running','dialog','key','sleep'].includes(this.get('status')))return;
   raw(event==='keydown'?4:3,e.keyCode,e.key.length===1?e.key.charCodeAt(0):0);
   if(['Escape','Enter',' ','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))e.preventDefault();
  },true);
  for(const id of ['run','pause','step','stop','up','down'])el(id).onclick=()=>this.set('action',id);
  window.addEventListener('pagehide',()=>this.flush());
  el('reset').onclick=()=>this.get('image')&&this.start(this.get('image'),this.files());el('view').onclick=()=>vm.setEditingTarget(vm.runtime.targets.find(t=>t.getName()==='Block VM').id);
  el('bp').onchange=()=>this.set('breakpoint',Number(el('bp').value)||0);
  el('input').onkeydown=e=>{if(e.key==='Enter'){this.feed(e.target.value+'\n');e.target.value=''}};el('eof').onclick=()=>{this.feed(el('input').value,true);el('input').value=''};
  this.startTick=()=>vm.runtime.startHats('event_whenflagclicked',null,vm.runtime.targets.find(t=>t.getName()==='Block VM'));
  setInterval(()=>{this.flush();el('status').textContent=[this.vars['v状态'].value,this.get('status'),this.get('pc'),this.get('steps'),this.get('error')].join('  ');el('reg').textContent=this.list('reg').slice(0,16).map((r,i)=>'R'+i+'='+r).join(' ')},130);
 }
 get(n){return this.vars['vVM.'+n].value}
 set(n,v){this.vars['vVM.'+n].value=v}
 list(n){return this.vars['lVM.'+n].value}
 feed(s,eof=false){for(const n of new TextEncoder().encode(s))this.list('inputBytes').push(n);this.set('eof',+eof)}
 files(){return Object.fromEntries(this.list('files').map((f,i)=>[f,this.list('contents')[i]]))}
 flush(){
  if(!this.prefix||this.get('mounted')!==this.current||this.get('revision')===this.rev)return;
  const files=this.files();this.rev=this.get('revision');this.downloads.replaceChildren();
  const saves={};for(const [name,data] of Object.entries(files)){
   if(!/^[a-z0-9_-]+\.(sav|bmp)$/i.test(name))continue;
   if(/\.sav$/i.test(name))saves[name]=data;
   const link=document.createElement('button');link.textContent='↓ '+name;
   link.onclick=()=>{const bytes=new Uint8Array(data.length/2);for(let i=0;i<bytes.length;i++)bytes[i]=parseInt(data.slice(2*i,2*i+2),16);
    const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(new Blob([bytes]));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)};
   this.downloads.append(link);
  }
  try{localStorage.setItem(this.prefix,JSON.stringify(saves))}catch(e){this.note.textContent='存储空间不足，请下载存档'}
 }
 async mount(hex,assets={}){
  this.flush();this.note.textContent='';this.downloads.replaceChildren();
  const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(hex.toLowerCase()));
  this.prefix='scratch49:'+Array.from(new Uint8Array(hash)).join('-');this.current=hex;
  let saved={};try{saved=JSON.parse(localStorage.getItem(this.prefix)||'{}')||{}}catch(e){this.note.textContent='读取存档失败'}
  const entries=Object.entries({...saved,...assets}).filter(([k,v])=>/^[a-z0-9_-]+\.(sav|bmp|map)$/i.test(k)&&typeof v==='string'&&v.length<=2097152&&v.length%2===0&&/^[a-f0-9]*$/i.test(v)).slice(0,64);
  this.vars['lVM.files'].value=entries.map(e=>e[0]);this.vars['lVM.contents'].value=entries.map(e=>e[1]);this.set('mounted',hex);this.rev=0;this.set('revision',0);
 }
 async start(hex,assets={}){if(!hex)return;await this.mount(hex,assets);this.set('load',hex);this.startTick()}
};