/* The compiler's PE32+ subset. All pointers are guest addresses, rebased to zero.
 * No native calls, generated JS, or host file access. Instruction decoding is cached.
 */
(function(root){
'use strict';
const names=['rax','rcx','rdx','rbx','rsp','rbp','rsi','rdi','r8','r9','r10','r11'];
const encoder=new TextEncoder(),decoder=new TextDecoder();
const wait=Symbol('input');
class BlockCPU {
 constructor(image,storage=null){
  this.bytes=new Uint8Array(8*1024*1024);this.mem=new DataView(this.bytes.buffer);
  this.xmm=new Float64Array(16);this.r=new Float64Array(16);this.r[4]=this.bytes.length-8;this.allocs=new Map();this.peakLive=0;this.growths=0;this.free=[];
  this.status='paused';this.input=[];this.eof=false;this.output='';this.steps=0;this.error='';
  this.decodeCache=[];this.imports=new Map();this.seed=1;this.flags=0;
  if(typeof image==='string'){
   if(image.length>1048576||!/^([a-fA-F0-9]{2})+$/.test(image))throw Error('无效的 EXE 十六进制');
   image=Uint8Array.from(image.match(/../g),v=>parseInt(v,16));
  }
  // No host filesystem access. Persistence is namespaced by the complete guest image.
  this.bmpOutputs=new Map();this.assets=new Map();this.files=new Map();this.handles=new Map();this.storage=storage;
  let h=2166136261,h2=5381;for(const v of image){h=Math.imul(h^v,16777619);h2=Math.imul(h2,33)^v}
  this.prefix='blockvm:save:'+image.length+':'+(h>>>0).toString(16)+':'+(h2>>>0).toString(16)+':';
  const pe=new DataView(image.buffer,image.byteOffset,image.length),d=i=>pe.getUint32(i,true),w=i=>pe.getUint16(i,true);
  const p=d(60),o=p+24;
  if(w(0)!==0x5a4d||d(p)!==0x4550||w(p+4)!==0x8664||w(o)!==523||w(p+6)!==2)throw Error('仅支持本项目的 Win64 EXE');
  for(let i=o+w(p+20);i<o+w(p+20)+80;i+=40){
   const base=d(i+12),size=d(i+16),offset=d(i+20);
   if(![4096,8192].includes(base)||size+offset>image.length||base+size>1048576)throw Error('节表越界');
   this.bytes.set(image.subarray(offset,offset+size),base);
   if(base===8192)this.end=base+d(i+8);
  }
  if(!(this.end>8192&&this.end<=1048576))throw Error('代码区错误');
  this.pc=d(o+16);const imp=d(o+120);this.heap=1048576;
  this.keys=[];this.delay=0;this.rawMode=false;this.frames=0;
  for(let i=0;i<Math.min(8,Math.floor(d(o+124)/20));i++){
   const entry=imp+20*i,table=this.get(entry+16,4);if(!table)break;
   const dll=this.str(this.get(entry+12,4)).toLowerCase();
   if(!['msvcrt.dll','kernel32.dll','user32.dll','gdi32.dll'].includes(dll))throw Error('运行库不匹配');
   for(let n=0;n<64;n++){
    const a=table+8*n,v=this.get(a,4);if(!v)break;this.imports.set(a,this.str(v+2));
   }
  }
 }
 // Deliver messages in guest memory; the callback itself always runs as x64 code.
 deliverMessage(code,key=0,data=0){
  if(this.status!=='window'||!this.window?.visible)return false;
  const p=this.pendingMsg;this.pendingMsg=0;
  this.set(p,8,1);this.set(p+8,4,code);this.set(p+16,8,key);this.set(p+24,8,data);
  this.r[0]=1;this.status='paused';return true;
 }
 callback(code,key=0,data=0,result=null){
  const w=this.window;
  if(!w||w.proc<8192||w.proc>=this.end)throw Error('窗口回调无效');
  this.callbackFrames??=[];
  if(this.callbackFrames.length>=32)throw Error('窗口回调过深');
  this.callbackFrames.push({sp:this.r[4],pc:this.returnPC,result});
  this.r[4]-=32;this.push(0);this.r[1]=1;this.r[2]=code;this.r[8]=key;this.r[9]=data;
  this.callPC=w.proc;return 0;
 }
 answerDialog(id){
  if(this.status!=='dialog'||!this.dialog.buttons.some(b=>b.id===id))return false;
  this.r[0]=id;this.dialog=null;this.status='paused';return true;
 }
 key(code){if(this.keys.length<32)this.keys.push(code);if(this.status==='key')this.status='paused'}
 bounds(a,n){if(!(a>=4096&&a+n<=this.bytes.length))throw Error('地址越界 0x'+a.toString(16))}
 get(a,n){this.bounds(a,n);return n===1?this.bytes[a]:this.mem.getUint32(a,true)+(n===8?this.mem.getInt32(a+4,true)*4294967296:0)}
 set(a,n,x){this.bounds(a,n);if(a>=8192&&a<this.end)throw Error('代码区不可写');if(n===1)this.bytes[a]=x;else{this.mem.setUint32(a,x,true);if(n===8)this.mem.setInt32(a+4,Math.floor(x/4294967296),true)}}
 str(a){this.bounds(a,1);const e=this.bytes.indexOf(0,a);if(e<0||e-a>524288)throw Error('字符串没有结束符');return decoder.decode(this.bytes.subarray(a,e))}
 push(v){if(this.r[4]<4194312)throw Error('调用栈溢出');this.set(this.r[4]-=8,8,v)}
 pop(){const a=this.r[4];const x=this.get(a,8);this.r[4]+=8;return x}
 feed(s,eof=false){for(const v of encoder.encode(s))this.input.push(v);this.eof=eof;if(this.status==='input')this.status='paused'}
 // A pipe can consume every write without retaining the entire stream in the pen terminal.
 write(s){
  if(this.stdoutSink)this.stdoutSink(s);
  this.output+=s;
  if(this.output.length>131072)this.output=this.output.slice(-114688);
 }
 formatDouble(v){
  if(!Number.isFinite(v))return String(v).toLowerCase();if(Object.is(v,-0))return '-0';
  const rounded=Number(v.toPrecision(6));if(!rounded)return '0';
  const exp=Math.floor(Math.log10(Math.abs(rounded)));if(exp>=-4&&exp<6)return String(rounded);
  return rounded.toExponential().replace(/e([+-])(\d+)$/,(_,sign,num)=>'e'+sign+num.padStart(3,'0'));
 }
 crt(name){
  const r=this.r,a=r[1],b=r[2],lo=a&255;
  switch(name){
   case 'fopen':{
    const file=this.str(a),mode=this.str(b);
    if(mode==='wb'&&/^[A-Za-z0-9_-]{1,48}\.bmp$/.test(file)&&this.handles.size<32){
     let id=0x1800;while(this.handles.has(id))id+=8;
     this.handles.set(id,{bmp:file.toLowerCase(),chunks:[],pos:0,mode});return id;
    }
    if(mode==='rb'&&/^[A-Za-z0-9_-]{1,48}\.(bmp|map)$/.test(file)&&this.handles.size<32){
     const bytes=this.bmpOutputs.get(file.toLowerCase())||this.assets.get(file.toLowerCase());if(!bytes)return 0;
     let id=0x1800;while(this.handles.has(id))id+=8;
     this.handles.set(id,{bytes,pos:0,mode});return id;
    }
    if(!/^[A-Za-z0-9_-]{1,48}\.sav$/.test(file)||!['rb','wb'].includes(mode)||this.handles.size>=32)return 0;
    try{const key=this.prefix+file;const text=mode==='wb'?'':this.storage?this.storage.getItem(key):this.files.get(key);
     if(text==null||text.length>65536)return 0;
     let id=0x1800;while(this.handles.has(id))id+=8;
     this.handles.set(id,{key,text,bytes:mode==='rb'?Uint8Array.from(text,c=>c.charCodeAt(0)):null,pos:0,mode});return id;
    }catch{return 0}
   }
   case 'fwrite':{
    const h=this.handles.get(r[9]),size=b>>>0,count=r[8]>>>0;
    if(!h||h.mode!=='wb'||!size||!count||h.invalid)return 0;
    const n=size*count;
    if(h.bmp){
     if(n>1048576-h.pos||h.chunks.length>=8192){h.invalid=true;return 0}
     this.bounds(a,n);h.chunks.push(this.bytes.slice(a,a+n));h.pos+=n;return count;
    }
    if(n>65536-h.text.length){h.invalid=true;return 0}
    this.bounds(a,n);
    for(let pos=0;pos<n;pos+=4096)h.text+=String.fromCharCode(...this.bytes.subarray(a+pos,a+Math.min(n,pos+4096)));
    return count;
   }
   case 'fread':{
    const h=this.handles.get(r[9]),size=b>>>0,count=r[8]>>>0;
    if(!h?.bytes||!size||!count)return 0;
    const n=Math.min(h.bytes.length-h.pos,size*count);
    if(a<0x1c00||(a<0x2000&&a+n>0x2000)||(a>=0x2000&&a<this.end))throw Error('资源目标地址无效');
    this.bounds(a,n);this.bytes.set(h.bytes.subarray(h.pos,h.pos+n),a);h.pos+=n;return Math.floor(n/size);
   }
   case 'fprintf':{const f=this.handles.get(a);if(!f||f.mode!=='wb'||this.str(b)!=='%d ')return -1;
    const word=String(r[8]|0)+' ';if(f.text.length+word.length>65536){f.invalid=true;return -1}f.text+=word;return word.length}
   case 'fscanf':{const f=this.handles.get(a);if(!f||f.mode!=='rb'||this.str(b)!=='%d')return -1;
    const m=/^\s*([+-]?\d+)/.exec(f.text.slice(f.pos));if(!m)return 0;f.pos+=m[0].length;this.set(r[8],4,Number(m[1]));return 1}
   case 'fclose':{const f=this.handles.get(a);if(!f)return -1;this.handles.delete(a);if(f.invalid)return -1;
    if(f.bmp){
     if(!this.bmpOutputs.has(f.bmp)&&this.bmpOutputs.size>=8)return -1;
     const data=new Uint8Array(f.pos);let off=0;
     for(const chunk of f.chunks){data.set(chunk,off);off+=chunk.length}
     this.bmpOutputs.set(f.bmp,data);return 0;
    }
    if(f.mode==='wb'){try{if(this.storage)this.storage.setItem(f.key,f.text);else this.files.set(f.key,f.text)}catch{return -1}}return 0}
   case 'exit':this.exit=a|0;this.status='exited';return 0;
   case 'printf':{const f=this.str(a),s=f==='%s'?this.str(b):f==='%d'?String(b|0):f==='%g'?this.formatDouble(this.xmm[1]):f;this.write(s);return s.length}
   case 'putchar':this.write(String.fromCharCode(lo));return lo;
   case '__iob_func':return 0x17f0;
   case 'fflush':if(a===0x17f0){while([9,10,13,32].includes(this.input[0]))this.input.shift();this.keys.length=0}return 0;
   case '_kbhit':this.rawMode=true;return this.keys.length?1:0;
   case '_getch':this.rawMode=true;if(!this.keys.length){this.status='key';throw wait}return this.keys.shift();
   case 'GetModuleHandleA':return a?0:4096;
   case 'RegisterClassA':{
    const proc=this.get(a+8,8),name=this.str(this.get(a+64,8));
    if(!name||proc<8192||proc>=this.end)return 0;
    this.windowClass={proc,name};return 1;
   }
   case 'CreateWindowExA':{
    const stack=i=>this.get(r[4]+8*i,4)|0;
    if(r[9]&0x40000000){
     const parent=this.window,type=this.str(b).toUpperCase(),id=stack(9);
     if(!parent||stack(8)!==1||!['BUTTON','STATIC','EDIT'].includes(type)||parent.children.length>=128)return 0;
     const handle=parent.children.length+2;
     parent.children.push({handle,id,type,text:r[8]?this.str(r[8]):'',x:stack(4),y:stack(5),w:stack(6),h:stack(7),style:r[9],visible:!!(r[9]&0x10000000)});
     return handle;
    }
    if(this.window||this.windowClass?.name!==this.str(b))return 0;
    this.window={children:[],focus:0,proc:this.windowClass.proc,title:this.str(r[8]),width:stack(6),height:stack(7),visible:!!(r[9]&0x10000000)};
    return this.callback(1,0,0,1);
   }
   case 'GetDlgItemInt':{
    const field=a===1&&this.window?.children.find(c=>c.id===b);
    const match=field&&field.text.match(r[9]?/^\s*-?\d+/:/^\s*\d+/);
    const n=match?Number(match[0]):NaN,ok=r[9]?n>=-2147483648&&n<=2147483647:n>=0&&n<=4294967295;
    if(r[8])this.set(r[8],4,+ok);return ok?n:0;
   }
   case 'SetDlgItemInt':case 'SetDlgItemTextA':{
    const field=a===1&&this.window?.children.find(c=>c.id===b);if(!field)return 0;
    field.text=name==='SetDlgItemInt'?String(r[9]?r[8]|0:r[8]>>>0):this.str(r[8]);return 1;
   }
   case 'ShowWindow':{if(a!==1||!this.window)return 0;const prev=this.window.visible;this.window.visible=!!b;return +prev}
   case 'SetWindowTextA':{if(!this.window)return 0;if(a===1)this.window.title=this.str(b);else{const field=this.window.children.find(c=>c.handle===a);if(!field)return 0;field.text=this.str(b)}return 1}
   case 'UpdateWindow':if(this.window?.dirty){this.window.dirty=false;return this.callback(15,0,0,1)}return 1;
   case 'TranslateMessage':return 1;
   case 'InvalidateRect':if(!this.window||a!==1)return 0;this.window.dirty=true;return 1;
   case 'SetCapture':this.window.capture=true;return 0;
   case 'ReleaseCapture':this.window.capture=false;return 1;
   case 'SetTimer':{
    if(a!==1||!this.window||!b||r[9])throw Error('仅支持有窗口、非零 ID 的消息定时器');
    const ms=Math.min(2147483647,Math.max(10,r[8]>>>0));
    this.timers??=new Map();this.timers.set(b,{ms,next:performance.now()+ms});return b;
   }
   case 'KillTimer':return +(a===1&&!!this.timers?.delete(b));
   case 'CreateCompatibleDC':{
    if(!this.dc||a!==99||this.back)return 0;
    this.back={pen:107,brush:100,bitmap:108,x:0,y:0,ops:[]};return 98;
   }
   case 'CreateCompatibleBitmap':{
    if(!this.dc||a!==99||b<=0||r[8]<=0||this.objects.size>=1024)return 0;
    let h=128;while(this.objects.has(h))h++;
    this.objects.set(h,{bitmap:true,width:b,height:r[8],ops:[]});return h;
   }
   case 'SetPixel':case 'StretchDIBits':{
    const dc=a===98?this.back:a===99?this.dc:null;
    if(!dc||dc.ops.length>=4096)return name==='SetPixel'?-1:0;
    const x=b|0,y=r[8]|0;
    if(name==='SetPixel'){
     const target=a===98?this.objects.get(dc.bitmap):this.window;
     if(!target||x<0||y<0||x>=target.width||y>=target.height)return -1;
     const fill=r[9]&0xffffff;dc.ops.push({name,x,y,fill});return fill;
    }
    const arg=i=>this.get(r[4]+i*8,4)|0,info=arg(10),addr=arg(9);
    const w=this.get(info+4,4)|0,h=this.get(info+8,4)|0,rows=Math.abs(h),dw=r[9]|0,dh=arg(4);
    if(this.get(info,4)!==40||this.get(info+12,4)!==0x200001||this.get(info+16,4)!==0||arg(11)!==0||![0xcc0020,0x8800c6,0xee0086].includes(arg(12)))throw Error('需要 32 位 BI_RGB 与受支持的光栅操作');
    if(w<1||rows<1||w*rows>65536||dw<1||dh<1||dw>1280||dh>720||arg(5)||arg(6)||arg(7)!==w||arg(8)!==rows)throw Error('需要完整的 32 位 DIB 源图');
    this.bounds(addr,w*rows*4);
    // Capture the pixels now: the guest may immediately reuse its source array.
    const pixels=new Uint32Array(w*rows);
    for(let j=0;j<rows;j++)for(let i=0;i<w;i++){
     const p=this.get(addr+4*((h<0?j:rows-j-1)*w+i),4);
     pixels[j*w+i]=((p&255)<<16)|(p&65280)|((p>>>16)&255);
    }
    // Binary sprite pair: preserve the destination in white mask pixels and copy ink elsewhere.
    const op={name,x,y,w,rows,dw,dh,pixels};
    if(arg(12)===0x8800c6){
     if(dc.mask||pixels.some(v=>v!==0&&v!==0xffffff))throw Error('SRCAND 需要黑白遮罩');
     dc.mask=op;return rows;
    }
    if(arg(12)===0xee0086){
     const m=dc.mask;
     if(!m||['x','y','w','rows','dw','dh'].some(k=>op[k]!==m[k]))throw Error('SRCPAINT 需要匹配的 SRCAND');
     for(let i=0;i<pixels.length;i++)if(m.pixels[i]){
      if(pixels[i])throw Error('透明位置必须为黑色');pixels[i]=0x1000000;
     }
     dc.mask=null;
    }else if(dc.mask)throw Error('SRCAND 后需要 SRCPAINT');
    dc.ops.push(op);return rows;
   }
   case 'BitBlt':{
    if(this.back?.mask)throw Error('未完成的遮罩绘制');
    const arg=i=>this.get(r[4]+8*i,4),bitmap=this.objects?.get(this.back?.bitmap);
    if(a!==99||!this.dc||!bitmap||arg(5)!==98||arg(8)!==0xcc0020||b||r[8]||arg(6)||arg(7)||r[9]!==bitmap.width||arg(4)!==bitmap.height)throw Error('BitBlt 仅支持整帧 SRCCOPY');
    this.dc.ops=bitmap.ops.slice();this.blits=(this.blits||0)+1;return 1;
   }
   case 'DeleteDC':if(a!==98||!this.back)return 0;this.back=null;return 1;
   case 'BeginPaint':{
    if(!this.window||a!==1)return 0;
    this.objects??=new Map([[100,{brush:true,color:16777215}],[105,{brush:true,color:null}],[107,{color:0,width:1}]]);
    this.dc={pen:107,brush:100,x:0,y:0,ops:[]};this.set(b,8,99);this.window.dirty=false;return 99;
   }
   case 'EndPaint':if(!this.dc)return 0;this.window.paint=this.dc.ops;this.dc=null;return 1;
   case 'GetStockObject':return 100+a;
   case 'CreatePen':case 'CreateSolidBrush':{
    if(!this.objects||this.objects.size>=1024)return 0;
    let id=128;while(this.objects.has(id))id++;
    this.objects.set(id,name==='CreatePen'?{color:r[8]&0xffffff,width:Math.min(64,Math.max(1,b|0))}:{brush:true,color:a&0xffffff});return id;
   }
   case 'DeleteObject':return +(a>=128&&![this.dc,this.back].some(d=>d&&(d.pen===a||d.brush===a||d.bitmap===a))&&this.objects.delete(a));
   case 'SelectObject':{
    const dc=a===98?this.back:a===99?this.dc:null;if(!dc)return 0;
    const o=b===108?{bitmap:true,ops:[]}:this.objects?.get(b);if(!o)return 0;
    const key=o.bitmap?'bitmap':o.brush?'brush':'pen',old=dc[key];
    if(o.bitmap){if(a!==98)return 0;dc.ops=o.ops}
    dc[key]=b;return old;
   }
   case 'MoveToEx':case 'LineTo':case 'Ellipse':case 'Rectangle':case 'TextOutA':{
    const dc=a===98?this.back:a===99?this.dc:null;if(!dc||dc.ops.length>=2048)return 0;
    let x=b|0,y=r[8]|0,x2=r[9]|0,y2=this.get(r[4]+32,4)|0;
    if(name==='MoveToEx'){dc.x=x;dc.y=y;return 1}
    if(name==='LineTo'){x2=dc.x;y2=dc.y;dc.x=x;dc.y=y}
    const text=name==='TextOutA'?this.str(r[9]).slice(0,Math.max(0,Math.min(y2,90))):'';
    dc.ops.push({name,x,y,x2,y2,text,pen:this.objects.get(dc.pen),fill:this.objects.get(dc.brush).color});return 1;
   }
   case 'GetMessageA':{
    this.bounds(a,48);
    if(this.quitCode!==undefined){this.set(a+8,4,18);this.set(a+16,8,this.quitCode);this.quitCode=undefined;return 0}
    if(!this.window?.visible||b||r[8]||r[9])throw Error('需要可见窗口和无筛选的消息循环');
    if(this.window.dirty){this.window.dirty=false;this.set(a,8,1);this.set(a+8,4,15);this.set(a+16,8,0);this.set(a+24,8,0);return 1}
    if(this.events?.length){const [m,k,v]=this.events.shift();this.set(a,8,1);this.set(a+8,4,m);this.set(a+16,8,k);this.set(a+24,8,v);return 1}
    this.pendingMsg=a;this.status='window';return 0;
   }
   case 'DispatchMessageA':return this.callback(this.get(a+8,4),this.get(a+16,8),this.get(a+24,8));
   case 'DefWindowProcA':if(b!==16)return 0;
   case 'DestroyWindow':if(a!==1||!this.window)return 0;this.window.visible=false;this.timers?.clear();return this.callback(2,0,0,1);
   case 'PostQuitMessage':this.quitCode=a|0;return 0;
   case 'MessageBoxA':{
    const flags=r[9]>>>0,ids=({0:[1],1:[1,2],3:[6,7,2],4:[6,7]})[flags&15];
    if(a||!ids||(flags&~0x7f)||(flags&0x70)>64)throw Error('不支持的 MessageBoxA 参数');
    const labels={1:'OK',2:'Cancel',6:'Yes',7:'No'};
    this.dialog={title:this.str(r[8]),body:this.str(b),icon:flags&0x70,buttons:ids.map(id=>({id,label:labels[id]})),focus:0};
    this.status='dialog';return 0;
   }
   case 'Sleep':this.frames++;this.delay=a>>>0;this.status='sleep';return 0;
   case 'getchar':if(this.input.length)return this.input.shift();if(this.eof)return -1;throw wait;
   case 'scanf':{this.rawMode=false;
    const fmt=this.str(a).trim();const buf=this.input;while(buf.length&&[9,10,11,12,13,32].includes(buf[0]))buf.shift();
    if(!buf.length){if(this.eof)return -1;throw wait}
    if(fmt==='%c'){this.set(b,1,buf.shift());return 1}
    if(fmt!=='%d')throw Error('输入格式 '+fmt);
    const m=/^[+-]?\d+/.exec(decoder.decode(Uint8Array.from(buf.slice(0,256))));if(!m)return 0;
    buf.splice(0,m[0].length);this.set(b,4,Number(m[0]));return 1;
   }
   case '_time64':return Math.floor(Date.now()/1000);
   case 'srand':this.seed=a|0;return 0;
   case 'rand':this.seed=(Math.imul(214013,this.seed)+2531011)|0;return this.seed>>>16&32767;
   case 'strlen':return encoder.encode(this.str(a)).length;
   case 'strcmp':{const x=this.str(a),y=this.str(b);return x===y?0:x<y?-1:1}
   case 'sin':this.xmm[0]=Math.sin(this.xmm[0]);return 0;
   case 'tan':this.xmm[0]=Math.tan(this.xmm[0]);return 0;
   case 'cos':this.xmm[0]=Math.cos(this.xmm[0]);return 0;
   case 'tolower':return lo>=65&&lo<=90?lo+32:lo;
   case 'toupper':return lo>=97&&lo<=122?lo-32:lo;
   case 'isalpha':return lo>=65&&lo<=90||lo>=97&&lo<=122?1:0;
   case 'malloc':{const n=Math.max(16,Math.ceil(a/16)*16);if(n>3145728||n<0)return 0;
    const idx=this.free.findIndex(f=>f.size>=n);let p;
    if(idx>=0){const f=this.free[idx];p=f.p;f.p+=n;f.size-=n;if(!f.size)this.free.splice(idx,1)}else{if(this.heap+n>4194304)return 0;p=this.heap;this.heap+=n}
    this.allocs.set(p,n);this.peakLive=Math.max(this.peakLive,this.allocs.size);return p}
   case 'memmove':{const len=r[8];if(len){this.bounds(a,len);this.bounds(b,len);if(a<this.end)throw Error('invalid copy destination');this.bytes.copyWithin(a,b,b+len)}return a}
   case 'realloc':{
    if(a&&!this.allocs.has(a))throw Error('invalid realloc');
    const old=this.allocs.get(a)||0;this.growths++;r[1]=b;
    const p=this.crt('malloc');r[1]=a;if(!p)return 0;
    if(a){this.bytes.copyWithin(p,a,a+Math.min(old,b));this.crt('free')}return p
   }
   case 'free':if(a){if(!this.allocs.has(a))throw Error('无效释放');this.free.push({p:a,size:this.allocs.get(a)});this.allocs.delete(a)}return 0;
   default:throw Error('未实现的运行库函数 '+name);
  }
 }
 // Decode the small set of ModRM, SIB and immediate forms emitted by the SB3 backend.
 decode(ip){
  if(ip<8192||ip>=this.end)throw Error('指令地址超出 .text');
  let pos=ip;const byte=()=>this.bytes[pos++],i8=()=>byte()<<24>>24,i32=()=>{const n=this.mem.getInt32(pos,true);pos+=4;return n};
  let code=byte(),rex=0,prefix=0;if(code===0xf2||code===0x66){prefix=code;code=byte()}if((code&240)===64){rex=code;code=byte()}
  if(code===15)code=256+byte();
  const x={code,prefix,w:rex&8?8:4,base:-1,index:-1,scale:1,offset:0,reg:0,rm:-1,imm:0};
  if((code>=80&&code<=95)||(code>=184&&code<=191)){
   x.reg=(code&7)+(rex&1?8:0);if(code>=184)x.imm=i32();
  }else if(code===232||code===233||(code>=384&&code<=399))x.imm=i32();
  else if(code===235||code===226||(code>=112&&code<=127))x.imm=i8();
  else if(code===61||code===5)x.imm=i32();
  else if(![153,195,201].includes(code)){
   const m=byte(),mode=m>>6,rm=m&7;x.group=m>>3&7;x.reg=x.group+(rex&4?8:0);
   if(mode===3)x.rm=rm+(rex&1?8:0);
   else{
    if(rm===4){const sib=byte(),idx=sib>>3&7,b=sib&7;x.scale=1<<(sib>>6);if(idx!==4||rex&2)x.index=idx+(rex&2?8:0);if(b===5&&!mode)x.offset=i32();else x.base=b+(rex&1?8:0)}
    else if(rm===5&&!mode){x.rip=true;x.offset=i32()}else x.base=rm+(rex&1?8:0);
    if(mode===1)x.offset+=i8();else if(mode===2)x.offset+=i32();
   }
   if([0x80,0x88,0x8a,0xc6,0x38,0x84,0x1b6].includes(code)||(code>=400&&code<=415))x.w=1;
   if([0x81,0xc7,0x69].includes(code))x.imm=i32();else if([0x80,0x83,0xc1,0xc6,0x6b].includes(code))x.imm=i8();
  }
  if(pos>this.end)throw Error('指令不完整');x.next=pos;if(x.rip)x.offset+=pos;
  x.label=Array.from(this.bytes.subarray(ip,pos),v=>v.toString(16).padStart(2,'0')).join(' ');
  this.decodeCache[ip]=x;return x;
 }
 cmp(a,b,w){const x=w===1?a<<24>>24:w===4?a|0:a,y=w===1?b<<24>>24:w===4?b|0:b;
  this.flags=x===y?0:x<y?-1:1;this.carry=x<0&&y>=0?false:x>=0&&y<0?true:x<y;this.ov=false}
 cond(c){switch(c){case 0:return this.ov;case 2:return this.carry;case 3:return !this.carry;case 4:return !this.flags;case 5:return !!this.flags;case 6:return this.carry||!this.flags;case 7:return !this.carry&&!!this.flags;case 12:return this.flags<0;case 13:return this.flags>=0;case 14:return this.flags<=0;case 15:return this.flags>0;default:throw Error('未知条件 '+c)}}
 step(){
  const ip=this.pc,x=this.decodeCache[ip]||this.decode(ip),r=this.r,c=x.code,g=x.reg,w=x.w,k=x.imm;
  let next=x.next;
  const addr=x.offset+(x.base<0?0:r[x.base])+(x.index<0?0:r[x.index]*x.scale);
  const trunc=v=>w===1?v&255:w===4?v>>>0:v;
  const wr=(i,v)=>{r[i]=w===1?r[i]-(r[i]&255)+(v&255):trunc(v)};
  const read=()=>x.rm<0?this.get(addr,w):trunc(r[x.rm]);
  const put=v=>x.rm<0?this.set(addr,w,v):wr(x.rm,v);
  const calc=v=>{put(v);this.cmp(v,0,w)};
  if(x.prefix){
   const xmm=this.xmm;
   if(x.rm<0)this.bounds(addr,c===0x12a?4:8);
   const rhs=()=>x.rm<0?this.mem.getFloat64(addr,true):xmm[x.rm];
   switch(c){
    case 0x110:xmm[g]=rhs();break;
    case 0x111:if(x.rm<0){if(addr<this.end&&addr>=8192)throw Error('代码区不可写');this.mem.setFloat64(addr,xmm[g],true)}else xmm[x.rm]=xmm[g];break;
    case 0x12a:xmm[g]=read()|0;break;
    case 0x12c:{const n=Math.trunc(rhs());r[g]=n>=-2147483648&&n<=2147483647?n>>>0:0x80000000;break}
    case 0x151:xmm[g]=Math.sqrt(rhs());break;
    case 0x158:xmm[g]+=rhs();break;
    case 0x15c:xmm[g]-=rhs();break;
    case 0x159:xmm[g]*=rhs();break;
    case 0x15e:xmm[g]/=rhs();break;
    case 0x12e:{const left=xmm[g],right=rhs(),nan=Number.isNaN(left)||Number.isNaN(right);this.flags=nan||left===right?0:left<right?-1:1;this.carry=nan||left<right;this.ov=false;break}
    default:throw Error('未知浮点指令 '+x.label);
   }
  }
  else if(c>=80&&c<=87)this.push(r[g]);
  else if(c>=88&&c<=95)r[g]=this.pop();
  else if(c>=184&&c<=191)wr(g,k);
  else if((c>=112&&c<=127)||(c>=384&&c<=399)){if(this.cond(c&15))next+=k}
  else if(c>=400&&c<=415)put(+this.cond(c&15));
  else if(c>=320&&c<=335){if(this.cond(c&15))wr(g,read())}
  else switch(c){
   case 0x88:case 0x89:put(r[g]);break;
   case 0x8b:case 0x8a:wr(g,read());break;
   case 0x1b6:r[g]=read()&255;break;
   case 0x63:wr(g,read()|0);break; // MOVSXD: signed int index to address width
   case 0x8d:wr(g,addr);break;
   case 0x87:{const v=read();put(r[g]);wr(g,v);break}
   case 0xc6:case 0xc7:put(k);break;
   case 0x05:wr(0,r[0]+k);break;
   case 0x01:calc(read()+r[g]);break;
   case 0x29:calc(read()-r[g]);break;
   case 0x21:calc(read() & r[g]);break;
   case 0x09:calc(read() | r[g]);break;
   case 0xd3:{const n=r[1]&31;if(w!==4||![4,7].includes(x.group))throw Error('unsupported shift');if(n)calc(x.group===4?read()<<n:read()>>n);break}
   case 0x31:calc(read()^r[g]);break;
   case 0x38:case 0x39:this.cmp(read(),r[g],w);break;
   case 0x3b:this.cmp(r[g],read(),w);break;
   case 0x3d:this.cmp(r[0],k,w);break;
   case 0x84:case 0x85:this.cmp(w===8&&x.rm===g?r[g]:read()&r[g],0,w);break;
   case 0x80:case 0x81:case 0x83:
    switch(x.group){case 0:calc(read()+k);break;case 4:calc(read()&k);break;case 5:calc(read()-k);break;case 6:calc(read()^k);break;case 7:this.cmp(read(),k,w);break;default:throw Error('未实现的立即数运算')}break;
   case 0x99:r[2]=r[0]>>31>>>0;break;
   case 0xc1:if(x.group!==4)throw Error('移位类型');calc(read()*2**k);break;
   case 0x1af:case 0x69:case 0x6b:{const a=c!==0x1af?k:r[g],b=read();wr(g,w===8?a*b:Math.imul(a,b));break}
   case 0xf7:{const divisor=read();if(x.group===2){put(~divisor);break}if(x.group===3){calc(-divisor);break}
    if(![6,7].includes(x.group))throw Error('算术指令');const signed=x.group===7,d=signed?divisor|0:divisor;
    if(!d)throw Error('除数为零');const n=(signed?r[2]|0:r[2])*4294967296+(r[0]>>>0),q=Math.trunc(n/d);
    if(signed&&(q>2147483647||q< -2147483648))throw Error('除法溢出');r[0]=q>>>0;r[2]=(n%d)>>>0;break}
   case 0xe2:if(--r[1]!==0)next+=k;break;
   case 0xe9:case 0xeb:next+=k;break;
   case 0xe8:this.push(next);next+=k;break;
   case 0xc9:r[4]=r[5];r[5]=this.pop();break;
   case 0xc3:next=this.pop();if(!next&&this.callbackFrames?.length){
    const f=this.callbackFrames.pop();r[4]=f.sp;next=f.pc;if(f.result!==null)r[0]=f.result;
    
   }break;
   case 0xff:switch(x.group){case 0:calc(read()+1);break;case 1:calc(read()-1);break;case 2:this.returnPC=next;this.callPC=0;r[0]=this.crt(this.imports.get(addr))>>>0;if(this.callPC)next=this.callPC;break;case 6:this.push(this.get(addr,8));break;default:throw Error('间接指令')}break;
   default:throw Error('未知指令 '+x.label);
  }
  this.pc=next;this.steps++;
 }
 run(budget=30000,breakpoint=-1,skip=false){
  if(['exited','fault','input','key','sleep','dialog','window'].includes(this.status))return;
  this.status='running';
  try{for(let i=0;i<budget&&this.status==='running';i++){
   if(this.pc===breakpoint&&(!skip||i)){this.status='paused';break}this.step();
  }}catch(e){if(e===wait){if(this.status!=='key')this.status='input'}else{this.status='fault';this.error='RVA 0x'+this.pc.toString(16)+' '+e.message}}
 }
 registers(){return names.map((n,i)=>n.toUpperCase()+' '+this.r[i].toString(16).padStart(8,'0')).join('   ')+'   '+Array.from(this.xmm.slice(0,4),(v,i)=>'XMM'+i+' '+v).join('   ')}
}
if(typeof module!=='undefined')module.exports=BlockCPU;else root.BlockCPU=BlockCPU;
})(globalThis);
