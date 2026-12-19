"""Block definitions for the native backend. All offsets and PE bytes are built by the running SB3."""
from compiler.sb3 import *
C=call
codes={'pop rax':'58','push rax':'50','pop rcx':'59','pop rdx':'5a','xor eax, eax':'31c0','neg eax':'f7d8','test eax, eax':'85c0','movzx eax, al':'0fb6c0','add eax, ecx':'01c8','sub eax, ecx':'29c8','imul eax, ecx':'0fafc1','cdq':'99','idiv ecx':'f7f9','mov eax, edx':'89d0','cmp eax, ecx':'39c8','mov ecx, 10':'b90a000000','sub rsp, 40':'4883ec28','mov ecx, eax':'89c1'}
for cc,byte in zip(['l','le','g','ge','e','ne'],['c','e','f','d','4','5']):codes['set'+cc+' al']='0f9'+byte+'c0'
# Unbound imports: OriginalFirstThunk=0. The loader reads names from the IAT
# and replaces each entry in place. Leave 0x1200 and above for program data.
imports=['fwrite','fread','printf','putchar','exit','scanf','rand','srand','_time64','fflush','getchar','strlen','strcmp','malloc','free','tolower','toupper','isalpha','_kbhit','_getch','__iob_func','fopen','fclose','fprintf','fscanf','realloc','memmove','sin','cos','tan']
IAT=0x1030  # prepend fwrite and fread without moving any existing import
refs={'lea rcx, [rip+'+key+']':('488d0d',0x16e8+4*i) for i,key in enumerate(['fmtstr','fmtint','fmtchar','clear'])}
refs.update({'call '+name:('ff15',IAT+8*i) for i,name in enumerate(imports)})
refs['call __getmainargs']=('ff15',0x16d0)
refs['call Sleep']=('ff15',IAT+8*(len(imports)+1))
user32=['MessageBoxA','RegisterClassA','CreateWindowExA','ShowWindow','UpdateWindow','GetMessageA','TranslateMessage','DispatchMessageA','DefWindowProcA','DestroyWindow','PostQuitMessage','SetWindowTextA','GetDlgItemInt','SetDlgItemInt','SetDlgItemTextA']
for j,symbol in enumerate(user32):refs['call '+symbol]=('ff15',IAT+8*(len(imports)+3+j))
refs['call GetModuleHandleA']=('ff15',IAT+8*(len(imports)+4+len(user32)))
# Extension thunks are outside the original import area to keep old object RVAs stable.
paint_user={'BeginPaint':2,'EndPaint':2,'InvalidateRect':3,'SetCapture':1,'ReleaseCapture':0}
paint_gdi={'CreatePen':3,'CreateSolidBrush':1,'SelectObject':2,'DeleteObject':1,'MoveToEx':4,'LineTo':3,'Rectangle':5,'Ellipse':5,'GetStockObject':1,'TextOutA':5}
timer_user={'SetTimer':4,'KillTimer':2}
# Append the new thunk after the timer pair, retaining every existing IAT address.
user_ext138={**timer_user,'CharUpperW':1}
# Keep phase 23's imported addresses stable. Extra USER32 imports follow GDI.
paint_gdi.update(CreateCompatibleDC=1,CreateCompatibleBitmap=3,DeleteDC=1,BitBlt=9)
paint_tables=[(0x1020,0x1a00,paint_user),(0x11e8,0x1a00+8*(len(paint_user)+1),paint_gdi)]
paint_tables.append((0x1020,paint_tables[-1][1]+8*(1+len(paint_gdi)),user_ext138))
pixel_gdi={'SetPixel':4,'StretchDIBits':13}
for i,name in enumerate(pixel_gdi):refs['call '+name]=('ff15',0x11d0+8*i)
for _,base,group in paint_tables:
 for j,name in enumerate(group):refs['call '+name]=('ff15',base+8*j)
codes.update({'and eax, ecx':'21c8','or eax, ecx':'09c8','xor eax, ecx':'31c8','shl eax, cl':'d3e0','sar eax, cl':'d3f8','not eax':'f7d0'})
codes['mov rcx, rax']='4889c1'
codes.update({'xor ecx, ecx':'31c9','cmp eax, 1':'83f801','setne al':'0f95c0',
 'save and align stack':'4989e34883e4f04883ec304c895c2420','restore stack':'488b642420'})
def E(*lines):
 out=[]
 for x in lines:
  if isinstance(x,tuple):out.append(x)
  elif x in refs:out.append(C('相对寻址',x,*refs[x]))
  elif x=='jmp done':out.append(C('分支','jmp ','e9','done'))
  elif x=='done:':out.append(C('定位','done'))
  else:out.append(C('指令',x,codes[x]))
 return out
def access(mode,i):
 return C('帧访问',mode,i)
def backend():
 div=math('divide');mod=math('mod');floor=lambda x:node('operator_mathop',{'NUM':x},{'OPERATOR':['floor',None]})
 ceil=lambda x:node('operator_mathop',{'NUM':x},{'OPERATOR':['ceiling',None]})
 def repeat(n,*body):return node('control_repeat',{'TIMES':n,'SUBSTACK':list(body)})
 def ap(n,x):return setv(n,cat(V(n),x))
 def nth(n,x):return node('data_itemnumoflist',dict(ITEM=x),L(n))
 def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 x=arg('数');s=arg('说明');h=arg('编码');dst=arg('目标');pc=V('RVA');le=V('小端');image=V('EXE');n=V('整数');i=V('序号');chunks='机器码';text=arg('字面量')
 proc('小端32',[setv('整数',mod(x,4294967296)),setv('小端',''),repeat(4,ap('小端',cat(char('0123456789abcdef',plus(1,mod(floor(div(n,16)),16))),char('0123456789abcdef',plus(1,mod(n,16))))),setv('整数',floor(div(n,256))))],'数')
 proc('追加机器码',[add(chunks,h),inc('RVA',div(length(h),2))],'编码')
 # A single-file peephole only rewrites compiler-emitted operations, never raw code or linked objects.
 state=V('栈窗口');enabled=And(eq(V('模式'),'single'),Not(eq(V('关闭优化'),1)))
 def isop(text):return And(eq(s,text),eq(cat('#',h),'#'+codes[text]))
 def emit(desc,data):return [ap('汇编',cat(pc,'  ',desc,'\n')),C('追加机器码',data)]
 def rewind(count,delta):return [*[pop(chunks) for _ in range(count)],inc('RVA',-delta),setv('汇编',V('窗口前缀')),setv('栈窗口',0),inc('栈消除')]
 # A second operand held in an ordinary int stack slot can go straight to ECX.
 # Keep the load at its original evaluation point. Never rewrite a pointer or a call.
 proc('整型局部加载',[
  setv('帧前缀',V('汇编')),setv('帧位移',h),setv('帧名称',s),
  C('保存操作数'),C('指令',s,cat('8b85',h)),setv('帧末端',pc),
  If(And(enabled,eq(V('前序压栈'),1)),[setv('寄存源',s),setv('寄存位移',h),setv('栈窗口',5)])],'说明','编码')
 proc('指令',[
  If(enabled,[*choose(
   And(eq(state,7),isop('pop rax')),[*rewind(4,9),*emit(cat('ecx <- ',V('寄存源')),cat('8b8d',V('寄存位移'))),inc('寄存消除')],
   And(eq(state,4),isop('pop rax')),[*rewind(4,8),*emit(cat('mov ecx, ',V('窗口常量')),cat('b9',V('窗口小端')))],
   And(Or(eq(state,1),Or(eq(state,3),eq(state,6))),isop('pop rax')),[pop(chunks),inc('RVA',-1),setv('汇编',V('压栈前缀')),setv('栈窗口',0),inc('栈消除')],
   [*choose(isop('push rax'),[setv('压栈前缀',V('汇编')),If(eq(state,5),[setv('栈窗口',6)],[If(eq(state,2),[setv('栈窗口',3)],[setv('窗口前缀',V('汇编')),setv('栈窗口',1)])])],
     And(eq(state,6),isop('pop rcx')),[setv('栈窗口',7)],
     And(eq(state,3),isop('pop rcx')),[setv('栈窗口',4)],
     [setv('栈窗口',0)]),*emit(s,h)])],emit(s,h))],'说明','编码')
 proc('保存操作数',[setv('前序压栈',state),If(Or(eq(state,3),eq(state,6)),[setv('窗口前缀',V('压栈前缀')),setv('前序压栈',1)])])
 proc('立即数',[C('小端32',x),C('保存操作数'),C('指令',cat('mov eax, ',x),cat('b8',le)),If(eq(V('前序压栈'),1),[setv('窗口常量',x),setv('窗口小端',le),setv('栈窗口',2)])],'数')
 # Fold the last pushed RHS into a 32-bit ALU operand. Keep noncommutative operands ordered.
 # Window 3: push rax; mov eax,imm; push rax. Window 6: the same with a frame load.
 op=arg('操作');cmp_ops=['<','>','<=','>=','==','!=']
 def match(keys):
  result=eq(op,keys[0])
  for key in keys[1:]:result=Or(result,eq(op,key))
  return result
 def arithmetic(table,bytes_removed,rhs,caption):
  return [*rewind(3,bytes_removed),inc('直接操作数'),setv('已运算',1),
   *([If(And(match(cmp_ops),And(eq(pc,V('帧末端')),eq(cat('#',item(chunks)),cat('#8b85',V('帧位移'))))),[
     setv('帧比较位置',pc),setv('比较常量',V('窗口常量')),setv('比较编码',V('窗口小端'))])] if bytes_removed==7 else []),
   *choose(*[el for sym,mnem,code in table for el in (eq(op,sym),emit(cat(mnem,' eax, ',caption),cat(code,rhs)))],emit(cat('cmp eax, ',caption),cat(table[-1][2],rhs)))]
 imm_ops=[('+','add','05'),('-','sub','81e8'),('*','imul','69c0'),('&','and','81e0'),('^','xor','81f0'),('==','cmp','3d')]
 mem_ops=[('+','add','0385'),('-','sub','2b85'),('*','imul','0faf85'),('==','cmp','3b85')]
 def eligible(window,table):return And(eq(state,window),match([x[0] for x in table[:-1]]+cmp_ops))
 proc('直接整数运算',[setv('已运算',0),If(enabled,choose(
  eligible(3,imm_ops),arithmetic(imm_ops,7,V('窗口小端'),V('窗口常量')),
  eligible(6,mem_ops),arithmetic(mem_ops,8,V('寄存位移'),V('寄存源')),[]))],'操作')
 proc('相对寻址',[If(And(eq(V('模式'),'object'),lt(dst,8192)),[C('分支',s,h,dst)],[C('小端32',minus(dst,plus(pc,plus(4,div(length(h),2))))),C('指令',s,cat(h,le))])],'说明','编码','目标')
 proc('定位',[setv('帧比较位置',0),setv('帧末端',0),setv('比较末端',0),setv('栈窗口',0),add('标签',dst),add('地址',pc),ap('汇编',cat(pc,'  ',dst,':\n'))],'目标')
 # Preserve the original CMP flags only when the boolean dies in the next JZ/JNZ.
 # Labels invalidate the window; the relocation is created after shortening the code.
 proc('比较结果',[setv('比较前缀',V('汇编')),setv('跳真',arg('真码')),setv('跳假',arg('假码')),
  C('指令',s,h),*E('movzx eax, al'),setv('比较末端',pc)],'说明','编码','真码','假码')
 direct=And(enabled,And(eq(pc,plus(V('比较末端'),2)),And(eq(item(chunks),'85c0'),Or(eq(h,'0f84'),eq(h,'0f85')))))
 # A branch consumes the comparison flags only. A materialized boolean keeps its EAX load.
 # Only a real frame load immediately before cmp eax,imm32 qualifies, never across a label.
 frame_cmp=And(eq(pc,plus(V('帧比较位置'),5)),And(eq(cat('#',item(chunks)),cat('#3d',V('比较编码'))),eq(V('帧末端'),V('帧比较位置'))))
 signed8=And(gt(V('比较常量'),-129),lt(V('比较常量'),128))
 proc('帧内比较',[If(frame_cmp,[pop(chunks),pop(chunks),inc('RVA',-11),setv('汇编',V('帧前缀')),inc('帧比较'),
  If(signed8,emit(cat('cmp dword ',V('帧名称'),', ',V('比较常量')),cat('83bd',V('帧位移'),char(V('比较编码'),1),char(V('比较编码'),2))),
     emit(cat('cmp dword ',V('帧名称'),', ',V('比较常量')),cat('81bd',V('帧位移'),V('比较编码'))))]),setv('帧比较位置',0)])
 proc('分支',[If(direct,[pop(chunks),pop(chunks),pop(chunks),inc('RVA',-8),setv('汇编',V('比较前缀')),inc('直接分支'),C('帧内比较'),
  If(eq(h,'0f84'),[setv('短跳码',V('跳假'))],[setv('短跳码',V('跳真'))]),C('指令',cat('jcc ',V('短跳码'),' ',dst),V('短跳码'))],
  [C('指令',cat(s,dst),h)]),setv('比较末端',0),add('待定标签',dst),add('待定位置',plus(size(chunks),1)),add('下一地址',plus(pc,4)),C('追加机器码','00000000')],'说明','编码','目标')
 proc('回填',[setv('序号',1),repeat(size('待定位置'),C('符号地址',item('待定标签',i)),C('小端32',minus(V('目标地址'),item('下一地址',i))),replace(chunks,item('待定位置',i),le),inc('序号'))])
 # Literal data follows a jump, and is referenced with a negative RIP displacement.
 j=V('字位');c=char(text,j);lit=V('字符串');u=V('串编码')
 proc('字符串常量',[C('连接相邻字面量',text),C('小端32',div(length(u),2)),C('指令',cat('jmp over ',V('相邻字面串')),cat('e9',le)),setv('串地址',pc),C('追加机器码',u),C('相对寻址','lea rdx, [rip+literal]','488d15',V('串地址'))],'字面量')
 def raw(x):return ap('EXE',x)
 def dw(x):return C('写DWORD',x)
 def pad(x):return C('补零到',x)
 proc('写DWORD',[C('小端32',x),raw(le)],'数')
 proc('补零到',[If(gt(length(image),mul(x,2)),[C('报错',cat('PE 字段越界: 当前位置 ',div(length(image),2),' 目标 ',x))]),repeat(minus(x,div(length(image),2)),raw('00'))],'数')
 z=V('代码长度');rawsize=V('文件对齐长度')
 proc('PE文件头',[setv('EXE','4d5a'),pad(60),dw(64),raw('50450000'),raw('64860200'),pad(84),raw('f0002300'),raw('0b020100'),dw(rawsize),dw(3072),dw(0),dw(8192),dw(8192),dw(1073741824),dw(1),dw(4096),dw(512),dw(6),dw(0),dw(6),dw(0),dw(plus(8192,mul(ceil(div(z,4096)),4096))),dw(512),dw(0),raw('03000081'),dw(1048576),dw(0),dw(4096),dw(0),dw(1048576),dw(0),dw(4096),dw(0),dw(0),dw(16),pad(208),dw(0x1800),dw(200),pad(296),dw(IAT),dw(8*(len(imports)+6+len(user32))),pad(328)])
 proc('节表',[raw('2e69646174610000'),dw(4096),dw(4096),dw(3072),dw(512),pad(364),raw('400000c0'),raw('2e74657874000000'),dw(z),dw(8192),dw(rawsize),dw(3584),pad(404),raw('20000060'),pad(512)])
 # Separate CRT and Windows import descriptors. 1200..15ff remain reserved for globals.
 win=IAT+8*(len(imports)+1)
 dll=0x1580
 names=[];thunks=[];offset=dll+32
 for symbol in imports+['Sleep']:
  data=b'\x00\x00'+symbol.encode('ascii')+b'\x00'
  if len(data)%2:data+=b'\x00'
  if symbol=='Sleep':thunks.extend([dw(0),dw(0)])
  thunks.extend([dw(offset),dw(0)]);names.append(raw(data.hex()));offset+=len(data)
 # Keep existing import slots stable; descriptors live past global storage.
 kernel2=win+16+8*(len(user32)+1)
 argname=b'\0\0__getmainargs\0'
 assert offset+len(argname)<=0x16d0 and kernel2+16<=0x11d0
 thunks.extend([dw(0),dw(0)])  # terminator for the Sleep import
 extra=[];pos=0x18c8
 for api in user32+['GetModuleHandleA']:
  if api=='GetModuleHandleA':thunks.extend([dw(0),dw(0)])
  data=b'\0\0'+api.encode('ascii')+b'\0'
  if len(data)%2:data+=b'\0'
  thunks.extend([dw(pos),dw(0)]);extra.append(raw(data.hex()));pos+=len(data)
 ext138=pos
 extra.append(raw(b'\0\0CharUpperW\0\0'.hex()));pos+=14
 assert pos<=0x1a00
 descriptors=[]
 for lib,table in [(dll,IAT),(dll+16,win),(0x1020,win+16),(dll+16,kernel2)]:
  descriptors.extend([dw(0),dw(0),dw(0),dw(lib),dw(table)])
 more=[];api_names=[];pos=0x1ac8
 for lib,base,group in paint_tables:
  descriptors.extend([dw(0),dw(0),dw(0),dw(lib),dw(base)])
  for name in group:
   if name=='CharUpperW':
    more.extend([dw(ext138),dw(0)])
    continue
   data=b'\0\0'+name.encode('ascii')+b'\0';data+=b'\0'*(len(data)%2)
   more.extend([dw(pos),dw(0)]);api_names.append(raw(data.hex()));pos+=len(data)
  more.extend([dw(0),dw(0)])
 assert base+8*(len(group)+1)<=0x1ac8 and pos<=0x1c00,hex(pos)
 # Keep existing COFF import RVAs unchanged. Pixel import names fit below the CRT IAT.
 pxnames=[];pxthunks=[];pxpos=0x1000
 for name in pixel_gdi:
  data=b'\0\0'+name.encode('ascii')+b'\0';data+=b'\0'*(len(data)%2)
  pxnames.append(raw(data.hex()));pxthunks.extend([dw(pxpos),dw(0)]);pxpos+=len(data)
 assert pxpos<=0x1020 and 0x11d0+8*(len(pixel_gdi)+1)<=0x11e8
 descriptors.extend([dw(0),dw(0),dw(0),dw(0x11e8),dw(0x11d0)])
 # Additional CRT descriptor keeps existing import addresses stable.
 descriptors.extend([dw(0),dw(0),dw(0),dw(dll),dw(0x16d0)])
 assert len(descriptors)==9*5
 proc('导入表',[*pxnames,pad(544),raw(b'USER32.dll\0'.hex()),pad(560),*thunks,dw(0),dw(0),pad(976),*pxthunks,dw(0),dw(0),pad(1000),raw(b'GDI32.dll\0'.hex()),pad(1920),raw('6d73766372742e646c6c00'),pad(1936),raw('4b45524e454c33322e646c6c00'),pad(1952),*names,raw(argname.hex()),pad(512+0x6d0),dw(offset),dw(0),dw(0),dw(0),pad(512+0x6e8),raw('2573000025640000202563001b5b324a1b5b4800'),pad(2304),raw('72620000776200002564200025670000'),pad(2320),raw(V('全局数据')),pad(2560),*descriptors,pad(2760),*extra,pad(3072),C('附加导入数据')])
 proc('附加导入数据',[*more,pad(3272),*api_names,pad(3584)])
 proc('生成PE',[C('回填'),setv('代码长度',minus(pc,8192)),setv('文件对齐长度',mul(512,ceil(div(z,512)))),C('PE文件头'),C('节表'),C('导入表'),setv('序号',1),repeat(size(chunks),raw(item(chunks,i)),inc('序号')),pad(plus(3584,rawsize))])

