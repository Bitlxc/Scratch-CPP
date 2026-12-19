/* Stage renderer: make a glyph mask once, convert each horizontal run into an
 * actual stroke on the same pen skin used by Scratch's pen blocks. */
class PenTerminal {
 constructor(rt){
  this.rt=rt;this.renderer=rt.renderer;this.pen=rt.ext_pen;
  if(!this.pen?._getPenLayerID)throw Error('画笔扩展未就绪');
  this.id=this.pen._getPenLayerID();this.font=new Map();this.drawn=0;this.scroll=0;
  const c=document.createElement('canvas');c.width=36;c.height=30;this.mask=c.getContext('2d',{willReadFrequently:true});
 }
 stroke(x,y,u,v,d,color){this.renderer.penLine(this.id,{diameter:2*d,color4f:color},2*x-640,360-2*y,2*u-640,360-2*v);this.drawn++}
 glyph(ch){
  if(this.font.has(ch))return this.font.get(ch);
  const ctx=this.mask,w=ch.codePointAt(0)>255?16:8;
  ctx.clearRect(0,0,36,30);ctx.font='bold 25px Consolas, monospace';ctx.fillStyle='#fff';ctx.fillText(ch,0,23,w*2-1);
  const bits=ctx.getImageData(0,0,36,30).data,runs=[];
  for(let y=0;y<15;y++){
   let begin=-1;
   for(let x=0;x<=w;x++){
    const k=(y*72+2*x)*4+3;
    const on=x<w&&(bits[k]+bits[k+4]+bits[k+144]+bits[k+148]>385);
    if(on&&begin<0)begin=x;
    if(!on&&begin>=0){runs.push([begin,y,x-1]);begin=-1}
   }
  }
  this.font.set(ch,runs);return runs;
 }
 text(x,y,s,color,scale=1){for(const ch of s){if(ch!==' ')for(const [a,b,c] of this.glyph(ch))this.stroke(x+a+.5,y+b*scale+.5,x+c+.51,y+b*scale+.5,scale+.1,color);x+=ch.codePointAt(0)>255?16:8}}
 clear(){this.renderer.penClear(this.id);this.rt.requestRedraw();this.last=''}
 // Coordinates use the terminal's 640 x 360 logical grid (2 pen pixels per unit).
 panelBox(x,y,w,h,r,color){
  for(let j=0;j<h;j++){
   const d=Math.max(0,r-j-.5,j+.5-h+r),cut=r-Math.sqrt(r*r-d*d);
   this.stroke(x+cut+.5,y+j+.5,x+w-cut-.5,y+j+.5,1.15,color);
  }
 }
 paintWindow(win){
  const w=Math.max(150,Math.min(608,Math.round(win.width/2))),h=Math.max(60,Math.min(292,Math.round(win.height/2)));
  const x=Math.round((640-w)/2),y=Math.round((388-h)/2);
  this.frame={x,y,w,h};
  this.panelBox(x-1,y+4,w+2,h,9,[.81,.86,.91,1]);
  this.panelBox(x,y,w,h,8,[.57,.7,.8,1]);
  this.panelBox(x+1,y+1,w-2,h-2,7,[.84,.92,.99,1]);
  this.panelBox(x+2,y+29,w-4,h-31,4,[.995,.998,1,1]);
  this.panelBox(x+10,y+9,10,10,2,[.52,.89,.8,1]);
  this.text(x+27,y+7,Array.from(win.title).slice(0,Math.floor((w-65)/8)).join(''),[.09,.21,.33,1]);
  this.stroke(x+w-20,y+10,x+w-12,y+18,1.4,[.64,.17,.22,1]);
  this.stroke(x+w-20,y+18,x+w-12,y+10,1.4,[.64,.17,.22,1]);
 }
 paintGDI(ops){
  const f=this.frame,ox=f.x,oy=f.y+29,W=2*f.w-6,H=2*f.h-64;
  const color=v=>[(v&255)/255,((v>>8)&255)/255,((v>>16)&255)/255,1];
  const linePixel=(x,y,end,v)=>this.stroke(ox+x/2,oy+(y+1)/2,ox+(end-.99)/2,oy+(y+1)/2,.5,color(v));
  for(const op of ops||[]){
   let {x,y,x2,y2,pen,fill,name,text}=op;
   const line=(a,b,c,d)=>this.stroke(ox+a/2,oy+b/2,ox+c/2,oy+d/2,pen.width/2,color(pen.color));
   if(name==='SetPixel'){
    if(x>=0&&x<W&&y>=0&&y<H)linePixel(x,y,x+1,fill);
    continue;
   }
   if(name==='StretchDIBits'){
    const {w,rows,dw,dh,pixels}=op;
    for(let j=Math.max(0,-y);j<Math.min(dh,H-y);j++){
     const row=Math.floor(j*rows/dh)*w;
     for(let i=0;i<w;){const value=pixels[row+i],start=i++;
      while(i<w&&pixels[row+i]===value)i++;
      const left=Math.max(0,x+Math.ceil(start*dw/w)),right=Math.min(W,x+Math.ceil(i*dw/w));
      if(value!==0x1000000&&right>left)linePixel(left,y+j,right,value);
     }
    }
    continue;
   }
   if(x<3||x>W||y<2||y>H)continue;
   if(name==='TextOutA'){this.text(ox+x/2,oy+y/2,text.slice(0,Math.max(0,Math.floor((W-x)/16))),[.1,.23,.32,1]);continue}
   if(x2<3||y2<2||x2>W||y2>H)continue;
   if(name==='LineTo'){line(x,y,x2,y2);continue}
   const rx=(x2-x)/2,ry=(y2-y)/2;if(rx<=0||ry<=0)continue;
   if(name==='Rectangle'){
    if(fill!==null)this.panelBox(ox+x/2,oy+y/2,rx,ry,0,color(fill));
    line(x,y,x2,y);line(x2,y,x2,y2);line(x2,y2,x,y2);line(x,y2,x,y);
   }else{
    if(fill!==null)for(let j=1;j<2*ry;j+=2){const span=rx*Math.sqrt(1-((j-ry)/ry)**2);this.stroke(ox+(x+rx-span)/2,oy+(y+j)/2,ox+(x+rx+span)/2,oy+(y+j)/2,1.1,color(fill))}
    let a=x2,b=y+ry;for(let i=1;i<=96;i++){const t=i*Math.PI/48,c=x+rx+rx*Math.cos(t),d=y+ry+ry*Math.sin(t);line(a,b,c,d);a=c;b=d}
   }
  }
 }
 paintControls(win){
  const f=this.frame,ink=[.09,.22,.35,1],teal=[.02,.39,.35,1];this.controls=[];
  for(const c of win.children){
   if(!c.visible||c.w<=0||c.h<=0||c.x<0||c.y<0)continue;
   const x=f.x+c.x/2,y=f.y+29+c.y/2,w=Math.min(c.w/2,f.w-c.x/2-3),h=Math.min(c.h/2,f.h-32-c.y/2);
   if(w<8||h<8)continue;
   const active=c.handle===win.focus,button=c.type==='BUTTON',edit=c.type==='EDIT';
   if(button||edit)this.controls.push({x,y,w,h,c});
   if(edit){this.panelBox(x,y,w,h,5,active?teal:[.62,.75,.87,1]);this.panelBox(x+1,y+1,w-2,h-2,4,[.965,.982,1,1])}
   if(button)this.panelBox(x,y,w,h,5,active?[.65,.91,.85,1]:[.85,.92,.995,1]);
   const len=Math.max(1,Math.floor((w-10)/8)),s=edit?c.text.slice(-len):c.text.slice(0,len);
   const center=button||(!edit&&(c.style&1)),tx=center?x+(w-s.length*8)/2:x+5;
   this.text(tx,y+(h-14)/2,s,edit?ink:teal);
   if(edit&&active)this.stroke(tx+s.length*8,y+6,tx+s.length*8,y+h-6,1,teal);
  }
 }
 paintDialog(d){
  const fg=[.08,.2,.31,1],sub=[.16,.28,.4,1],mint=[.52,.89,.8,1],ink=[.035,.11,.16,1];
  const lines=[];let line='',w=0;
  for(const ch of d.body.replace(/\r/g,'').slice(0,4096)){
   const step=ch.codePointAt(0)>255?2:1;
   if(ch==='\n'||w+step>44){lines.push(line);line='';w=0;if(ch==='\n')continue}
   line+=ch;w+=step;
  }
  lines.push(line);if(lines.length>8){lines.length=8;lines[7]='...'}
  const h=136+Math.max(2,lines.length)*18,y=Math.floor((378-h)/2),by=y+h-48;
  this.panelBox(91,y+5,458,h,10,[.79,.85,.9,1]);
  this.panelBox(90,y,460,h,10,[.54,.68,.8,1]);
  this.panelBox(91,y+1,458,h-2,9,[1,1,1,1]);
  this.panelBox(110,y+15,6,15,2,mint);
  this.text(127,y+15,Array.from(d.title.replace(/[\r\n]/g,' ')).slice(0,47).join(''),fg);
  this.stroke(110,y+43,530,y+43,1,[.79,.86,.91,1]);
  if(d.icon){const iconColor=d.icon===16?[1,.48,.45,1]:d.icon===48?[1,.79,.35,1]:mint;
   this.stroke(129,y+76,129.01,y+76,32,iconColor);this.text(125,y+69,({16:'X',32:'?',48:'!',64:'i'})[d.icon],ink)}
  lines.forEach((s,i)=>this.text(d.icon?160:110,y+60+18*i,s,sub));
  this.hitBoxes=d.buttons.map((b,i)=>{
   const x=538-(d.buttons.length-i)*96,active=i===d.focus;
   this.panelBox(x,by,88,30,5,active?mint:[.89,.93,.98,1]);
   this.text(x+44-b.label.length*4,by+8,b.label,active?ink:fg);
   return {x,y:by,id:b.id};
  });
 }
 render(cpu){
  const title={window:'WINDOW',dialog:'DIALOG',sleep:'WAIT '+cpu.delay+' ms',key:'KEY',running:'RUN',paused:'PAUSED',input:'INPUT',fault:'ERROR',exited:'EXIT '+cpu.exit,stopped:'STOP'}[cpu.status];
  const screen=cpu.output.slice(Math.max(0,cpu.output.lastIndexOf('\x1b[2J')));const key=title+'|'+this.scroll+'|'+screen+'|'+cpu.error;if(this.last===key&&cpu.status!=='dialog'&&cpu.status!=='window')return;
  const lines=[''];let width=0;
  const log=screen.split('\x1b[2J').pop().replace(/\x1b\[H/g,'').replace(/\r\n/g,'\n')+(cpu.error?'\n'+cpu.error:'');
  for(let ch of log){if(ch==='\r'){lines[lines.length-1]='';width=0;continue}
   if(ch==='\n'){lines.push('');width=0;continue}
   if(ch==='\t')ch=' '.repeat(4-width%4);
   const w=ch.codePointAt(0)>255?2:ch.length;if(width+w>77){lines.push('');width=0}lines[lines.length-1]+=ch;width+=w;
  }
  const compact=cpu.rawMode&&lines.length>20,rows=compact?26:20;this.scroll=Math.max(0,Math.min(this.scroll,lines.length-rows));const end=lines.length-this.scroll;
  this.clear();this.last=key;this.drawn=0;
  const bg=[.953,.972,.994,1],mint=[.02,.37,.34,1],light=[.1,.19,.29,1],muted=[.22,.34,.46,1];
  this.stroke(0,180,640,180,362,bg);this.stroke(0,16,640,16,32,[.87,.95,.96,1]);
  this.text(12,8,'BLOCK VM  /  X64',mint);this.text(627-title.length*8,8,title,cpu.status==='fault'?[.69,.12,.19,1]:mint);
  this.stroke(12,32,626,32,1,[.67,.8,.86,1]);
  const visible=lines.slice(Math.max(0,end-rows),end);this.visible=visible;
  if(!cpu.window?.visible||cpu.status==='fault')visible.forEach((s,i)=>this.text(12,36+(compact?12:16)*i,s,i===visible.length-1&&cpu.status==='input'?mint:light,compact?.78:1));
  if(this.scroll)this.text(290,8,'UP '+this.scroll,muted);
  this.hitBoxes=[];
  if(cpu.window?.visible&&!['exited','stopped','fault'].includes(cpu.status)){this.paintWindow(cpu.window);this.paintGDI(cpu.window.paint);this.paintControls(cpu.window)}
  if(cpu.status==='dialog')this.paintDialog(cpu.dialog);
  this.rt.requestRedraw();
 }
}
class PenDebugger {
 constructor(vm){
  this.vm=vm;this.terminal=new PenTerminal(vm.runtime);this.tick=0;this.bp=-1;
  const ui=document.createElement('section');this.panel=ui;ui.id='pen-debug';ui.innerHTML=`<style>
  #pen-debug{position:fixed;z-index:75;right:12px;bottom:12px;width:min(465px,96vw);border-radius:11px;background:#f7fbff;color:#19344c;box-shadow:0 3px 16px #31587a30;font:13px/1.45 system-ui;padding:10px;box-sizing:border-box}
  #pen-debug *{box-sizing:border-box}#pen-debug .line{display:flex;align-items:center;gap:5px;flex-wrap:wrap}#pen-debug button,#pen-debug input{font:inherit;padding:5px 8px;background:#e7effa;color:#1e3c56;border:1px solid #b7cce2;border-radius:6px;min-width:0}#pen-debug button{cursor:pointer}#pen-debug button:hover{border-color:#198979}#pen-debug .primary{background:#aaeddd;color:#0e2732;font-weight:650;border-color:transparent}#pen-debug input{background:#fff}#pen-debug input::placeholder{color:#516880}#pen-debug #vm-input{flex:1}#pen-debug #vm-info{font:12px/1.5 Consolas,monospace;color:#304967;white-space:pre-wrap;overflow-wrap:anywhere;max-height:104px;overflow:auto;margin:5px 0}#pen-debug summary{cursor:pointer;margin-top:6px}#pen-debug #vm-status{flex:1;color:#08695f}#pen-debug.fold{width:auto;padding:4px}#pen-debug.fold .body,#pen-debug.fold #vm-status{display:none}#pen-debug .gap{margin-top:7px}</style>
  <div class="line"><strong id="vm-status">绿旗编译后自动运行</strong><button id="vm-fold">收起</button></div>
  <div class="body"><div class="line gap"><button class="primary" id="vm-run">运行</button><button id="vm-pause">暂停</button><button id="vm-step">单步</button><button id="vm-restart">重置</button><button id="vm-stop">停止</button><button id="vm-up">↑</button><button id="vm-down">↓</button><span id="vm-bmp-files" hidden></span><button id="vm-open" title="可同时选择 BMP 和 MAP 资源">打开 EXE</button></div>
  <div class="line gap"><input id="vm-input" placeholder="标准输入 · 回车发送" aria-label="标准输入" autocomplete="off"><button id="vm-send">发送</button><button id="vm-eof">EOF</button></div>
  <details><summary>调试 · 指令与寄存器</summary><div class="line gap">RVA <input id="vm-bp" size="10" placeholder="0x2000"><button id="vm-set">设置断点</button><button id="vm-clear">清除</button><span id="vm-break"></span></div><div id="vm-info"></div></details></div>`;
  document.body.append(ui);const el=id=>ui.querySelector('#vm-'+id);this.el=el;
  const results=el('bmp-files');
  this.renderBmpFiles=()=>{
   const cpu=this.cpu;
   if(!cpu?.bmpOutputs?.size||cpu.status!=='exited'){
    if(!results.hidden){results.replaceChildren();results.hidden=true}
    return;
   }
   if(!results.hidden)return;
   for(const [name,bytes] of cpu.bmpOutputs){
    const save=document.createElement('button');save.textContent=name;save.title='保存 BMP';
    save.onclick=()=>{
     const url=URL.createObjectURL(new Blob([bytes],{type:'image/bmp'}));
     const a=document.createElement('a');a.href=url;a.download=name;a.click();
     setTimeout(()=>URL.revokeObjectURL(url),30000);
    };
    results.appendChild(save);
   }
   results.hidden=false;
  };
  const open=document.createElement('input');open.type='file';open.accept='.exe,.bmp,.map';open.multiple=true;
  open.onchange=async()=>{
   const files=Array.from(open.files);open.value='';if(!files.length)return;
   try{
    const exes=files.filter(file=>/\.exe$/i.test(file.name));
    if(exes.length!==1||files.length>17)throw Error('请选择一个 EXE 和最多 16 个资源文件');
    const assets=new Map();let image;
    for(const file of files){
     if(file.size>524288)throw Error('单个文件超过 512 KiB');
     const name=file.name.toLowerCase();
     if(file===exes[0])image=new Uint8Array(await file.arrayBuffer());
     else if(/^[a-z0-9_-]{1,48}\.(bmp|map)$/.test(name)&&!assets.has(name))assets.set(name,new Uint8Array(await file.arrayBuffer()));
     else throw Error('资源文件名无效或重复');
    }
    this.start(image,false,assets);this.note('已加载 '+assets.size+' 个资源 · 点击运行');
   }catch(e){this.note(e.message)}
  };
  const actions={run:()=>this.resume(),pause:()=>this.pause(),step:()=>this.step(),restart:()=>this.reset(),stop:()=>this.stop(),up:()=>this.scroll(12),down:()=>this.scroll(-12),open:()=>open.click(),send:()=>this.send(),eof:()=>this.send(true),fold:()=>{el('fold').textContent=ui.classList.toggle('fold')?'VM 调试':'收起'},set:()=>{const n=Number(el('bp').value.trim());if(!(Number.isInteger(n)&&n>=8192&&n<1048576))return this.note('请输入有效 RVA，例如 0x2000');this.bp=n;el('break').textContent='0x'+n.toString(16)},clear:()=>{this.bp=-1;el('break').textContent=''}};
  for(const [k,fn] of Object.entries(actions))el(k).onclick=fn;
  for(const event of ['keydown','keyup','keypress'])ui.addEventListener(event,e=>{e.stopPropagation();if(event==='keydown'&&e.key==='Enter'&&!e.isComposing){if(e.target===el('input'))this.send();else if(e.target===el('bp'))actions.set()}});
  const position=()=>{const canvas=this.terminal.renderer.canvas;if(!canvas)return;const box=canvas.getBoundingClientRect();
   if(box.bottom>innerHeight-ui.offsetHeight-16&&box.left>ui.offsetWidth+12){ui.style.right=(innerWidth-box.left+8)+'px'}else ui.style.right='12px'};
  new ResizeObserver(position).observe(ui);window.addEventListener('resize',position);
  const canvas=this.terminal.renderer.canvas;
  const answer=id=>{if(this.cpu?.answerDialog(id)){this.terminal.scroll=0;this.resume(false)}};
  let drag=null;
  const point=e=>{const r=canvas.getBoundingClientRect(),f=this.terminal.frame;return [Math.round(2*((e.clientX-r.left)*640/r.width-f.x)),Math.round(2*((e.clientY-r.top)*360/r.height-f.y-29))]};
  const pointer=(code,e)=>{
   const cpu=this.cpu,[x,y]=point(e),data=((y&65535)<<16)|(x&65535),key=code===514?0:1;
   if(cpu.deliverMessage(code,key,data))this.resume(false);
   else if(cpu.status==='running'){const q=cpu.events??=[];if(q.length>64&&code===512)q.pop();q.push([code,key,data])}
  };
  canvas.addEventListener('pointerdown',e=>{
   if(e.button!==0||this.cpu?.status!=='window'||!this.cpu.window.paint)return;
   const [x,y]=point(e);if(y<0||x<0||this.terminal.controls.some(b=>x>=2*(b.x-this.terminal.frame.x)&&x<2*(b.x-this.terminal.frame.x+b.w)&&y>=2*(b.y-this.terminal.frame.y-29)&&y<2*(b.y-this.terminal.frame.y-29+b.h)))return;
   drag=this.cpu;canvas.setPointerCapture(e.pointerId);pointer(513,e);
  },true);
  canvas.addEventListener('pointermove',e=>{if(drag&&drag===this.cpu)pointer(512,e)},true);
  for(const type of ['pointerup','pointercancel'])canvas.addEventListener(type,e=>{if(drag&&drag===this.cpu)pointer(514,e);drag=null},true);
  canvas.addEventListener('click',event=>{
   if(!['window','dialog'].includes(this.cpu?.status))return;
   const rect=canvas.getBoundingClientRect(),x=(event.clientX-rect.left)*640/rect.width,y=(event.clientY-rect.top)*360/rect.height;
   if(this.cpu.status==='window'){
    const f=this.terminal.frame,dx=x-f.x,dy=y-f.y;
    if(dx<0||dx>=f.w||dy<0||dy>=f.h)return;
    const close=dy<29&&dx>=f.w-32;
    if(!close&&dy<29)return;
    const win=this.cpu.window,hit=this.terminal.controls?.find(v=>x>=v.x&&x<v.x+v.w&&y>=v.y&&y<v.y+v.h);
    win.focus=hit?.c.handle||0;win.selected=false;
    if(hit){event.preventDefault();event.stopPropagation();
     if(hit.c.type==='BUTTON'&&this.cpu.deliverMessage(273,hit.c.id&65535,hit.c.handle))this.resume(false);else this.refresh();return;
    }
    if(win.paint&&!close)return;
    const pos=(Math.floor(2*(dy-29))<<16)|Math.floor(2*dx);
    if(this.cpu.deliverMessage(close?16:513,close?0:1,close?0:pos))this.resume(false);
    event.preventDefault();event.stopPropagation();return;
   }
   const b=this.terminal.hitBoxes.find(b=>x>=b.x&&x<b.x+88&&y>=b.y&&y<b.y+30);
   if(b){event.preventDefault();event.stopPropagation();answer(b.id)}
  },true);
  const dispatchKey=(code,key)=>{
   const v=this.cpu;if(!v?.timers?.size&&!v?.blits)return;
   if(v.deliverMessage(code,key))this.resume(false);
   else if(['running','paused'].includes(v.status))(v.events??=[]).push([code,key,0]);
  };
  const keys={ArrowLeft:37,ArrowRight:39,' ':32,KeyA:65,KeyD:68,KeyR:82,KeyP:80,KeyE:69};
  for(const type of ['keydown','keyup'])window.addEventListener(type,e=>{
   if((!this.cpu?.timers?.size&&!this.cpu?.blits)||e.altKey||e.ctrlKey||e.metaKey||e.target.matches?.('input,textarea,[contenteditable=true]'))return;
   const key=keys[e.code]||keys[e.key];if(!key)return;
   e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)dispatchKey(type==='keydown'?256:257,key);
  },true);
  window.addEventListener('blur',()=>dispatchKey(8,0));
  window.addEventListener('keydown',event=>{
   if(this.cpu?.status==='window'&&!event.target.matches?.('input,textarea,[contenteditable=true]')&&!event.altKey){
    const win=this.cpu.window,k=event.key,controls=this.terminal.controls||[],i=controls.findIndex(v=>v.c.handle===win.focus),c=controls[i]?.c;
    const handled=()=>{event.preventDefault();event.stopPropagation()};
    if(k==='Tab'&&controls.length){handled();win.focus=controls[(i+(event.shiftKey?controls.length-1:1))%controls.length].c.handle;win.selected=false;this.refresh();return}
    if(c?.type==='BUTTON'&&(k==='Enter'||k===' ')){handled();if(!event.repeat&&this.cpu.deliverMessage(273,c.id&65535,c.handle))this.resume(false);return}
    if(c?.type==='EDIT'){
     if((event.ctrlKey||event.metaKey)&&k.toLowerCase()==='a'){handled();win.selected=true;return}
     if(!event.ctrlKey&&!event.metaKey&&(k==='Backspace'||k==='Delete'||k.length===1)){
      handled();if(win.selected)c.text='';win.selected=false;
      if(k==='Backspace')c.text=c.text.slice(0,-1);else if(k.length===1&&c.text.length<128)c.text+=k;
      this.refresh();return;
     }
    }
   }
   if(this.cpu?.status==='window'&&event.key==='Escape'&&!event.repeat){event.preventDefault();event.stopPropagation();if(this.cpu.deliverMessage(256,27))this.resume(false);return}
   if(this.cpu?.status==='dialog'&&!event.ctrlKey&&!event.altKey&&!event.metaKey&&!event.target.matches?.('input,textarea,[contenteditable=true]')){
    const d=this.cpu.dialog,n=d.buttons.length,k=event.key;
    if(!['Enter',' ','Escape','ArrowLeft','ArrowRight','Tab'].includes(k))return;
    event.preventDefault();event.stopPropagation();if(event.repeat)return;
    if(k==='Enter'||k===' ')answer(d.buttons[d.focus].id);
    else if(k==='Escape')answer(n===1?1:2);
    else{d.focus=(d.focus+(k==='ArrowLeft'||(k==='Tab'&&event.shiftKey)?n-1:1))%n;this.refresh()}
    return;
   }
   const v=this.cpu;if(!v?.rawMode||!['key','running','sleep'].includes(v.status)||event.altKey||event.ctrlKey||event.metaKey||event.isComposing)return;
   if(event.target===el('bp')||event.target.isContentEditable||event.target.matches?.('input:not(#vm-input),textarea'))return;
   const key=({ArrowLeft:'a',ArrowRight:'d',ArrowUp:'w',ArrowDown:'s',Escape:'x',Enter:'\r'})[event.key]||event.key;
   if(key.length!==1)return;event.preventDefault();event.stopPropagation();if(event.repeat)return;
   const blocked=v.status==='key';v.key(key.charCodeAt(0));if(blocked)this.resume(false);
  },true);
  vm.runtime.on('PROJECT_STOP_ALL',()=>this.stop());
  vm.runtime.on('PROJECT_START',()=>{this.stop();this.cpu=null;this.image=null;this.terminal.clear();this.note('正在编译…')});
 }
 note(s){this.el('status').textContent=s}
 start(image,run=true,assets=new Map()){
  this.assets=assets;
  clearTimeout(this.tick);this.terminal.scroll=0;this.image=image;this.cpu=null;this.renderBmpFiles?.();
  try{this.cpu=new BlockCPU(image,window.localStorage);this.cpu.assets=assets;this.el('input').value='';this.lastUpdate=0;
   const vars=this.vm.runtime.getTargetForStage()?.variables;this.listing=new Map();
   if(typeof image==='string'&&image===vars?.vEXE?.value)for(const line of vars.v汇编.value.split('\n')){const m=/^(\d+)\s+(.*)$/.exec(line);if(m)this.listing.set(+m[1],m[2])}
   if(run)this.resume(false);else this.refresh();
  }catch(e){this.note(e.message);this.terminal.clear()}
 }
 reset(){if(this.image)this.start(this.image,false,this.assets)}
 schedule(v){
  clearTimeout(this.tick);if(!v.timers?.size||v.status!=='window')return;
  let earliest=Infinity,id;
  for(const [k,t] of v.timers)if(t.next<earliest){earliest=t.next;id=k}
  this.tick=setTimeout(()=>{
   if(v!==this.cpu||v.status!=='window'||!v.timers.has(id))return;
   const timer=v.timers.get(id),now=performance.now();
   if(now<timer.next){this.schedule(v);return}
   timer.next=now+timer.ms;
   if(v.deliverMessage(275,id))this.resume(false);
  },Math.max(0,Math.ceil(earliest-performance.now())));
 }
 pause(){clearTimeout(this.tick);if(this.cpu?.status==='window'&&this.cpu.timers?.size){this.cpu.frozen=true;this.cpu.status='paused'}if(['running','sleep'].includes(this.cpu?.status))this.cpu.status='paused';this.refresh()}
 stop(){clearTimeout(this.tick);if(this.cpu){this.cpu.status='stopped';this.refresh()}}
 scroll(n){this.terminal.scroll+=n;this.refresh()}
 resume(skip=true){const v=this.cpu;if(!v)return this.note('请先点绿旗或打开 EXE');if(v.frozen&&v.status==='paused'){v.frozen=false;v.status='window';for(const t of v.timers.values())t.next=performance.now()+t.ms;this.schedule(v);this.refresh();return}
  if(['running','key','sleep','dialog','window'].includes(v.status))return;if(v.status==='input')return this.el('input').focus();if(v.status!=='paused'){if(v.status!=='running')this.start(this.image,true,this.assets);return}
  const pump=()=>{if(v!==this.cpu)return;const until=performance.now()+10;
   do{v.run(12000,this.bp,skip&&this.bp===v.pc);skip=false}while(v.status==='running'&&performance.now()<until);
   if(v.status!=='running'||performance.now()-this.lastUpdate>100)this.refresh();
   if(v.status==='running')this.tick=setTimeout(pump,0);
   else if(v.status==='window')this.schedule(v);
   else if(v.status==='sleep')this.tick=setTimeout(()=>{if(this.cpu===v&&v.status==='sleep'){v.status='paused';pump()}},Math.min(v.delay,2147483647));
  };pump();
 }
 step(){this.pause();if(this.cpu?.frozen)return;if(this.cpu?.status==='paused'){this.cpu.run(1);this.pause()}}
 send(eof=false){const v=this.cpu;if(!v||!['paused','input','running'].includes(v.status))return;const input=this.el('input'),str=input.value+(eof?'':'\n');const blocked=v.status==='input';if(str)v.write(str);v.feed(str,eof);input.value='';this.terminal.scroll=0;if(blocked)this.resume(false);else this.refresh()}
 refresh(){
  this.renderBmpFiles?.();const v=this.cpu;if(!v)return;this.lastUpdate=performance.now();this.terminal.render(v);
  const loc='0x'+v.pc.toString(16),phase={window:'等待窗口消息',dialog:'等待选择',sleep:'实时 · '+v.delay+' ms',key:'等待按键',paused:'暂停',running:'运行中',exited:'退出 '+v.exit,input:'等待输入',stopped:'已停止',fault:'异常'}[v.status];
  this.el('input').placeholder=v.rawMode?'即时按键 · 无需回车':'标准输入 · 回车发送';this.note(phase+'  ·  '+loc+'  ·  '+v.steps.toLocaleString()+' 条指令');
  let next='';try{if(v.status!=='exited')next=(v.decodeCache[v.pc]||v.decode(v.pc)).label}catch{}
  this.el('info').textContent=(v.error||[loc,next,this.listing.get(v.pc)].filter(Boolean).join('   '))+'\n'+v.registers();
  if((v.rawMode||v.status==='dialog'||v.status==='window')&&v.status!=='paused'&&document.activeElement===this.el('input'))this.el('input').blur();
  if(v.status==='input'&&!this.panel.classList.contains('fold')&&document.activeElement!==this.el('bp'))this.el('input').focus({preventScroll:true});
 }
}
