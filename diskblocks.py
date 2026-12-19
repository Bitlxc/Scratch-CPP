"""Emit real Win64 CRT calls for a integer streams and binary-safe character I/O."""
def install_disk(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def load(i):return access('reference',i)
 def flag(i):return access('load',plus(i,1))
 def storeflag(i):return access('store',plus(i,1))
 def rdx(addr):return C('相对寻址','lea rdx, [format]','488d15',addr)
 def addflag():return [add(sym,'@io'),add('类型','int'),add('引用',0),add('行数',1),add('维数',0),add('列宽',1),inc('占用',8),add('偏移',used),If(gt(used,plus(2048,mul(4096,V('大入口帧')))),[fail('文件句柄空间不足')])]
 proc('文件声明',[If(isT('std'),eat('std','::')),C('打开流',t)])
 # Handle, stream state and one byte of I/O scratch storage occupy separate slots.
 proc('打开流',[adv,add('文件名表',cat(V('函数标记'),':',t)),C('绑定',typ,0),*addflag(),*addflag(),
  If(isT(';'),[*E('xor eax, eax'),access('wide',minus(size(sym),2)),storeflag(minus(size(sym),2))],[C('开启文件',minus(size(sym),2))]),take(';')],'类型名')
 proc('开启文件',[C('流构造参数',t),If(eq(item('类型',a),'ifstream'),[rdx(0x1700)],[rdx(0x1704)]),*E('call fopen'),access('wide',a),
  ins('file opened','4885c00f95c00fb6c0'),storeflag(a)],'值')
 proc('流构造参数',[If(Not(anyof(t,['(','{'])),[fail('E856 需要流构造参数')]),adv,C('流路径'),
  If(isT(','),[adv,If(isT('std'),eat('std','::')),*eat('ios','::','binary')]),If(eq(a,'{'),[take('}')],[take(')')])],'值')
 proc('流路径',[If(eq(char(t),quote),[C('流文件名',t),C('字符串常量',t),ins('filename to rcx','4889d1'),adv],
  [C('表达式'),If(Not(anyof(kind,['cp80','cstr'])),[fail('E851 文件名需要字符指针')]),*E('pop rcx')])])
 proc('流文件名',[setv('字位',2),If(Or(lt(length(a),7),gt(length(a),54)),[fail('E852 需要短文件名')]),
  loop(Not(lt(V('字位'),minus(length(a),4))),If(Not(one(char(a,V('字位')),letter+digit+'- ')),[fail('E852 需要不含目录的文件名')]),inc('字位')),
  If(Not(anyof(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),['.sav','.txt','.bin','.csv'])),[fail('E852 不支持的文件扩展名')])],'值')
 proc('路径检查',[setv('字位',2),If(Or(lt(length(a),7),gt(length(a),54)),[fail('需要短文件名和 .sav 后缀')]),loop(Not(lt(V('字位'),minus(length(a),4))),If(Not(one(char(a,V('字位')),letter+digit+'-')),[fail('存档名只允许字母数字和下划线')]),inc('字位')),If(Not(exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.sav')),[fail('只允许 .sav 文件')])],'值')
 proc('资源路径',[setv('字位',2),If(Or(lt(length(a),7),gt(length(a),54)),[fail('需要短资源文件名')]),loop(Not(lt(V('字位'),minus(length(a),4))),If(Not(one(char(a,V('字位')),letter+digit+'-')),[fail('存档名只允许字母数字和下划线')]),inc('字位')),If(Not(Or(exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.bmp'),exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.map'))),[fail('只允许 .bmp 和 .map')])],'值')
 def byteio():return [fresh,C('流字节',a,label)]
 proc('文件状态',[*choose(And(isT('.'),anyof(nextT,['get','put'])),byteio(),
  And(isT('.'),eq(nextT,'is_open')),[*eat('.','is_open','(',')'),load(a),ins('stream has handle','4885c00f95c00fb6c0')],
  And(isT('.'),eq(nextT,'fail')),[*eat('.','fail','(',')'),flag(a),*E('test eax, eax','sete al','movzx eax, al')],
  [If(isT('.'),eat('.','good','(',')')),flag(a)]),*E('push rax'),setv('结果类型','bool')],'值')
 proc('文件动作',[adv,If(isT('.'),[*choose(eq(nextT,'open'),[*eat('.','open'),fresh,C('重开流',a,label)],anyof(nextT,['get','put']),byteio(),[*eat('.','close','(',')'),fresh,C('关流',a,label)])],
  [loop(isT(';'),fresh,C('文件一项',a,label))]),take(';')],'值')
 scratch=plus(a,2)
 reading=eq(item('类型',a),'ifstream')
 proc('流字节',[take('.'),If(reading,[If(Not(isT('get')),[fail('E853 输入流只支持 get')]),adv,take('('),C('查变量',t),C('检查写入',slot),
  If(Or(Not(eq(item('类型',slot),'char')),gt(item('维数',slot),0)),[fail('E854 get 需要可写 char 变量')]),adv,*E('xor eax, eax'),access('store',scratch)],
  [If(Not(isT('put')),[fail('E853 输出流只支持 put')]),adv,take('('),C('表达式'),If(Not(anyof(kind,['int','bool','char'])),[fail('E855 put 需要字符或整数')]),*E('pop rax'),access('store',scratch)]),take(')'),
  flag(a),*E('test eax, eax'),jump('E','jz '),load(a),ins('guard closed handle','4885c0'),jump('O','jnz '),*E('xor eax, eax'),storeflag(a),jump('E'),mark('O'),ins('stream handle in r9','4989c1'),access('address',scratch),
  ins('one byte at rcx','4889c1ba0100000041b801000000'),*E('save and align stack'),If(reading,E('call fread'),E('call fwrite')),
  *E('restore stack','cmp eax, 1','sete al','movzx eax, al'),storeflag(a),
  If(reading,[*E('test eax, eax'),jump('E','jz '),access('load',scratch),access('store',slot)]),mark('E'),flag(a)],'值','编号')
 proc('重开流',[load(a),ins('already open','4885c0'),jump('A','jz '),*E('xor eax, eax'),storeflag(a),jump('E'),mark('A'),C('开启文件',a),mark('E')],'值','编号')
 proc('关流',[load(a),ins('if open','4885c0'),jump('E','jz '),ins('handle','4889c1'),*E('save and align stack','call fclose','restore stack','test eax, eax','sete al','movzx eax, al'),ins('retain earlier errors','89c1'),flag(a),*E('and eax, ecx'),storeflag(a),*E('xor eax, eax'),access('wide',a),mark('E')],'值','编号')
 proc('文件一项',[flag(a),*E('test eax, eax'),jump('E','jz '),load(a),ins('stream guard','4885c0'),jump('E','jz '),If(eq(item('类型',a),'ofstream'),[take('<<'),C('加减'),*E('pop rax'),ins('integer to r8d','4189c0'),rdx(0x1708),load(a),ins('handle','4889c1'),*E('call fprintf','test eax, eax','setg al','movzx eax, al')],[take('>>'),C('查变量',t),If(Not(eq(item('类型',slot),'int')),[fail('仅支持整数文件输入')]),adv,If(isT('['),[C('寻址',slot),*E('pop rax')],[access('address',slot)]),ins('destination to r8','4989c0'),rdx(0x16ec),load(a),ins('handle','4889c1'),*E('call fscanf','cmp eax, 1','sete al','movzx eax, al')]),storeflag(a),mark('E')],'值','编号')
