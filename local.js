(() => {
class LocalIO {
  constructor(){this.last=''; this.src='';}
  getInfo(){
    const str=defaultValue=>({type:'string',defaultValue});
    return {id:'localio',name:'本地文件 · x64',color1:'#127867',color2:'#0e6255',color3:'#094b41',blocks:[
      {opcode:'getbytes',blockType:'reporter',text:'读取目标文件 [FILE] 的字节',arguments:{FILE:str('demo.obj')},disableMonitor:true},
      {opcode:'putbytes',blockType:'command',text:'保存目标文件 [FILE] 字节 [HEX]',arguments:{FILE:str('demo.obj'),HEX:str('')}},
      {opcode:'optional',blockType:'reporter',text:'读取可选文件 [FILE]',arguments:{FILE:str('project.txt')},disableMonitor:true},
      {opcode:'read',blockType:'reporter',text:'读取 UTF-8 文件 [FILE]',arguments:{FILE:str('main.cpp')},disableMonitor:true},
      {opcode:'write',blockType:'command',text:'写入 [FILE] 内容 [TEXT]',arguments:{FILE:str('note.txt'),TEXT:str('hello')}},
      {opcode:'error',blockType:'reporter',text:'最近的文件错误'},
      {opcode:'same',blockType:'Boolean',text:'[A] 严格等于 [B]',arguments:{A:str('A'),B:str('a')}},
      {opcode:'utf8',blockType:'reporter',text:'UTF-8 转十六进制 [TEXT]',arguments:{TEXT:str('Hi')}},
      {opcode:'launch',blockType:'command',text:'在舞台 VM 运行 EXE [HEX]',arguments:{HEX:str('')}},
      {opcode:'vmstate',blockType:'reporter',text:'虚拟机状态'},
      {opcode:'binary',blockType:'command',text:'写入 out/main.exe 十六进制 [HEX]',arguments:{HEX:str('')}}
    ]};
  }
  async request(action, data){
    this.last='';
    try {
      const res=await fetch('/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Scratch-IO':'1'},body:JSON.stringify(data)});
      const msg=await res.json(); if(!res.ok || msg.error) throw Error(msg.error||res.statusText);return msg.value;
    }catch(e){this.last=e.message;return ''}
  }
  async getbytes({FILE}){return this.request('getbytes',{file:String(FILE)})}
  async putbytes({FILE,HEX}){await this.request('putbytes',{file:String(FILE),hex:String(HEX)})}
  async optional({FILE}){const text=await this.request('optional',{file:String(FILE)});this.root=text?String(FILE):'main.cpp';this.src=text;return text}
  async read({FILE}){const x=await this.request('read',{file:String(FILE)});if(FILE==='main.cpp'&&this.root!=='project.txt')this.src=x;return x}
  async write({FILE,TEXT}){await this.request('write',{file:String(FILE),text:String(TEXT)})}
  same({A,B}){return String(A)===String(B)}
  error(){return this.last}
  utf8({TEXT}){return Array.from(new TextEncoder().encode(String(TEXT)),n=>n.toString(16).padStart(2,'0')).join('')}
  launch({HEX}){window.lab?.start(String(HEX))}
  vmstate(){return window.ScratchPanel?window.lab?.get('status')||'idle':window.lab?.cpu?.status||'idle'}
  async binary({HEX}){await this.request('binary',{root:this.root||'main.cpp',src:this.src,hex:String(HEX)});if(window.ScratchPanel&&!this.last){try{await window.lab.mount(String(HEX))}catch(e){this.last="VM 未启动："+e.message}}}
}
const lightTheme=document.createElement('style');
lightTheme.textContent=`
 [class*="menu-bar_menu-bar_"]{background:#d6ebf9!important;color:#163b56!important;border-bottom:1px solid #b4d2e5}
 [class*="menu-bar_menu-bar_"] [class*="menu-bar_menu-bar-item_"]{color:#163b56!important}
 [class*="menu-bar_menu-bar_"] [class*="menu-bar_menu-bar-item_"]:hover{background:#bce4e3!important}
 [class*="menu-bar_menu-bar_"] input{background:#f8fcff!important;color:#193d56!important;border-color:#a6c8dc!important}
 [class*="menu-bar_menu-bar_"] img{filter:brightness(.45) saturate(.65)}
 #pen-debug button:focus-visible,#pen-debug input:focus-visible{outline:2px solid #148875;outline-offset:1px}
`;document.head.append(lightTheme);
const badge=document.createElement('div');badge.style.cssText='position:fixed;bottom:8px;right:12px;z-index:80;max-width:46vw;background:#def5ee;color:#164f51;box-shadow:0 2px 10px #31587a22;border-radius:8px;font:14px/1.45 sans-serif;padding:7px 14px;pointer-events:none';document.body.append(badge);
badge.textContent='正在载入 Compiler.sb3';
const init=setInterval(async()=>{
 if(!window.vm || !vm.runtime.getTargetForStage() || !window.ScratchBlocks || !document.querySelector('.blocklyWorkspace'))return;
 clearInterval(init);
 try{
  vm.extensionManager.addBuiltinExtension('localio',LocalIO);
  const data=await (await fetch(window.ScratchPanel?'/ScratchVM.sb3':'/Compiler.sb3')).arrayBuffer();await vm.loadProject(data);
  vm.setStageSize(1280,720);
  const renderer=vm.runtime.renderer;
  renderer.setUseHighQualityRender(true);
  renderer.canvas.dataset.compilerStage='true';
  // Keep the drawing buffer at project resolution while the editor scales its CSS box.
  const resize=renderer.resize.bind(renderer);
  renderer.resize=(w,h)=>{
   if(vm.runtime.stageWidth!==1280||vm.runtime.stageHeight!==720)return resize(w,h);
   const ratio=window.devicePixelRatio||1;
   return resize(1280/ratio,720/ratio);
  };
  renderer.resize(1280,720);
  // The GUI sometimes reserves a minimum width wider than the viewport.
  // Scale the preview and its mouse layer together, leaving the native buffer intact.
  const preview=renderer.canvas.closest('[class*="stage-wrapper_stage-wrapper_"]');
  if(preview){
   const fit=()=>{
    const room=innerWidth-preview.getBoundingClientRect().left-10;
    const scale=room>0&&preview.offsetWidth?Math.min(1,room/preview.offsetWidth):1;
    preview.style.transformOrigin='top left';
    preview.style.transform=scale<1?'scale('+scale+')':'';
   };
   new ResizeObserver(fit).observe(preview);window.addEventListener('resize',fit);fit();
  }
  vm.setEditingTarget(vm.runtime.getTargetForStage().id);vm.emitWorkspaceUpdate();
  await vm.extensionManager.loadExtensionURL('pen');
  window.lab=window.ScratchPanel?new ScratchPanel(vm):new PenDebugger(vm);
  window.compilerReady=true;document.title='Scratch C++ | TurboWarp';
  setInterval(()=>{
   const vars=vm.runtime.getTargetForStage()?.variables;
   const status=vars?.['v状态']?.value||'点击绿旗编译 files/main.cpp';
   const count=vars?.['lToken']?.value?.length||0;
   badge.hidden=!!window.lab?.cpu||!!window.ScratchPanel;
   badge.textContent=status+(count?'  ·  '+count+' tokens':'');
   badge.style.background=status.startsWith('失败')?'#ffe2e4':'#def5ee';badge.style.color=status.startsWith('失败')?'#8c192c':'#164f51';
  },180);
 }catch(e){badge.textContent=String(e);console.error(e)}
},150);
})();
