"""Scratch graph for a two-section AMD64 COFF subset with REL32 fixups."""
def install_coff(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 task=V('任务');mod=V('模块');pc=V('RVA');le=V('小端');sig=V('签名');name=V('合名');j=V('表项');buf=V('对象字节');pos=V('读位置');x=V('读值');y=V('原值');base=V('段基址');data=V('全局数据');strtab=V('长名称');symtab=V('符号字节');rel=V('修正表');symbols='对象名';n=V('符号数');z=V('正文长');alias=V('链接名');src=V('读名');div=math('divide')
 def need(c,msg):return If(Not(c),[fail(msg)])
 def times(count,*seq):return [setv('表项',1),loop(gt(j,count),*seq,inc('表项'))]
 def dt(a):return cat('data:',a)
 def dword(expr):return [C('小端32',expr),append('对象字节',le)]
 def half(expr):return [C('小端32',expr),append('对象字节',cat(*[char(le,k) for k in range(1,5)]))]
 def raw(s):return append('对象字节',s)
 def fn(k,s):return cat(k,'$',s)
 def globalname(k):return Or(Or(eq(k,'inputEnd'),eq(k,'containerFault')),Or(eq(cat(char(k),char(k,2),char(k,3)),'fn:'),eq(cat(*[char(k,r) for r in range(1,6)]),'data:')))
 # Overload lookup uses argument types; external symbols must also agree on
 # descriptor versus data pointer, ownership, and const qualification.
 proc('参数契约',[setv('传参契约',''),setv('契约位',1),repeat(V('参数数'),C('参数契约项',V('契约位')),inc('契约位'))])
 proc('参数契约项',[If(Or(eq(item('引用',a),8),And(eq(item('类型',a),'svec89'),eq(item('引用',a),1))),[
  append('传参契约',cat('@',a)),If(gt(index('只读槽',a),0),[append('传参契约','C')],[append('传参契约','R')])])],'值')
 proc('签名声明',[C('登记回调原型',f,typ),C('参数契约'),setv('合名',fn(f,sig)),If(eq(f,'main'),[setv('合名','main')]),setv('签号',index('签名名',name)),
  If(gt(V('签号'),0),[need(eq(item('契约表',V('签号')),V('传参契约')),'E951 传参契约冲突'),need(eq(item('签名返回',V('签号')),typ),'声明返回类型冲突')],
   [add('签名名',name),add('签名返回',typ),add('契约表',V('传参契约'))]),
  If(Not(eq(f,'main')),[setv('合名',cat(name,V('传参契约'),'$',typ))]),C('常规声明',name,typ)],'函数','类型名')
 proc('签名调用',[setv('合名',fn(f,item('实参签名'))),setv('签号',index('签名名',name)),need(gt(V('签号'),0),cat('无匹配重载 ',name)),
  If(ok,[C('请求方法124',cat(name,item('契约表',V('签号')),'$',item('签名返回',V('签号')))),C('按签名准备实参',item('契约表',V('签号')),item('实参数量')),C('调用目标',cat(name,item('契约表',V('签号')),'$',item('签名返回',V('签号'))))])],'函数')
 def gtpe(val):return item('全局类型',index('外部变量',val))
 proc('静态成员定义',[need(eq(index('数据定义',a),0),'静态成员重复定义'),add('数据定义',a),inc('游标',4),setv('全局初值',0),
  If(isT('='),[adv,setv('符号位',1),If(isT('-'),[adv,setv('符号位',-1)]),need(one(char(t),digit),'需要整数初值'),setv('全局初值',mul(t,V('符号位'))),adv]),
  take(';'),C('小端32',V('全局初值')),add('数据初值',cat(le,'00000000'))],'值')
 proc('静态成员取值',[C('分支','load static ','8b05',dt(a)),*E('push rax'),setv('结果类型',gtpe(a)),adv,
  If(anyof(t,['++','--']),[If(isT('++'),[C('分支','inc static ','ff05',dt(a))],[C('分支','dec static ','ff0d',dt(a))]),adv])],'值')
 proc('导出数据',[setv('外部声明',0),If(isT('extern'),[adv,setv('外部声明',1)]),C('数据声明',t)])
 proc('数据声明',[need(eq(index('表名113',nextT),0),'E1132 数据声明冲突'),need(anyof(typ,['char','int','double','bool']),'未知全局类型'),adv,If(gt(index('外部变量',t),0),[need(eq(typ,gtpe(t)),'全局变量类型冲突')]),add('外部变量',t),add('全局类型',typ),If(eq(V('外部声明'),0),[need(eq(index('数据定义',t),0),'全局变量重复定义'),add('数据定义',t),adv,setv('全局初值',0),If(isT('='),[adv,setv('符号位',1),If(isT('-'),[setv('符号位',-1),adv]),*choose(eq(char(t),"'"),[C('普通字符码'),setv('全局初值',V('字符码'))],isT('true'),[setv('全局初值',1)],isT('false'),[setv('全局初值',0)],[need(one(char(t),digit),'需要数值初始化'),setv('全局初值',mul(t,V('符号位')))]),adv]),If(eq(typ,'double'),[C('编码双精度',V('全局初值')),add('数据初值',V('双精度位'))],[C('小端32',V('全局初值')),add('数据初值',cat(le,'00000000'))])],[adv]),take(';')],'类型名')
 proc('全局取值',[C('查名字',a),If(gt(slot,0),[C('取变量',slot)],[If(eq(gtpe(a),'double'),[C('分支','load double ','f20f1005',dt(a)),C('压入小数')],[C('分支','load ','8b05',dt(a)),*E('push rax')]),setv('结果类型',gtpe(a))])],'值')
 proc('全局存入',[inc('游标',2),If(eq(gtpe(a),'double'),[need(anyof(b,['=','+=','-=','*=','/=']),'不支持浮点自增'),If(Not(eq(b,'=')),[C('全局取值',a)]),C('表达式'),If(Not(eq(b,'=')),[C('浮点运算',char(b),'double',kind)]),C('提升小数'),C('弹出小数'),C('分支','store double ','f20f1105',dt(a))],[If(anyof(b,['++','--']),[If(eq(b,'++'),[C('分支','inc ','ff05',dt(a))],[C('分支','dec ','ff0d',dt(a))])],[need(anyof(b,['=','+=','-=','*=']),'不支持全局运算'),If(Not(eq(b,'=')),[C('全局取值',a)]),C('表达式'),If(Not(eq(b,'=')),[C('二元运算',char(b))]),*E('pop rax'),C('分支','store ','8905',dt(a))])])],'值','操作')
 # Use COFF long name entries for all names; string table starts with its size.
 proc('对象符号',[If(gt(index(symbols,a),0),[fail(cat('重复符号 ',a))]),add(symbols,a),C('小端32',plus(4,div(length(strtab),2))),append('符号字节',cat('00000000',le)),append('长名称',cat(node('localio_utf8',dict(TEXT=cat('',a))),'00')),C('小端32',arg('偏移')),append('符号字节',le),append('符号字节',b)],'值','操作','偏移')
 proc('登记代码',[If(And(globalname(a),eq(index('内部函数标签',a),0)),[C('对象符号',a,'010020000200',b)],[C('对象符号',a,'010000000300',b)])],'值','操作')
 proc('写COFF',[clear(symbols),setv('长名称',''),setv('符号字节',''),setv('对象字节','6486020000000000'),setv('正文长',minus(pc,8192)),C('布局数据113'),setv('重定位起点',plus(100,plus(z,V('数据长')))),*times(size('标签'),C('登记代码',item('标签',j),minus(item('地址',j),8192))),*times(size('数据定义'),C('登记数据113',item('数据定义',j),item('数据偏移113',j))),*times(size('待定标签'),If(eq(index(symbols,item('待定标签',j)),0),[C('对象符号',item('待定标签',j),'000000000200',0)])),*dword(plus(V('重定位起点'),mul(10,size('待定标签')))),*dword(size(symbols)),raw('00000000'),raw('2e746578740000000000000000000000'),*dword(z),*dword(100),*dword(V('重定位起点')),raw('00000000'),*half(size('待定标签')),raw('000020005060'),raw('2e646174610000000000000000000000'),*dword(V('数据长')),*dword(plus(100,z)),raw(cat('0000000000000000000000004000',V('段对齐113'),'c0')),*times(size('机器码'),raw(item('机器码',j))),C('写入数据113'),*times(size('待定标签'),*dword(minus(item('下一地址',j),8196)),*dword(minus(index(symbols,item('待定标签',j)),1)),raw('0400')),raw(symtab),*dword(plus(4,div(length(strtab),2))),raw(strtab),If(ok,[node('localio_putbytes',dict(FILE=cat(mod,'.obj'),HEX=buf)),setv('错误',node('localio_error'))])])
 # Decode the emitted layout with byte offsets and strict file bounds.
 def get(o,k=4):return C('读数',o,k)
 def read(n,o,k=4):return [get(o,k),setv(n,x)]
 def check(o,v,k=4):return [get(o,k),need(eq(x,v),'无效的 AMD64 对象布局')]
 def copy(o,c):return C('取片',o,c)
 proc('取片',[need(And(Not(lt(a,0)),And(Not(lt(b,0)),Not(gt(mul(2,plus(a,b)),length(buf))))),'目标文件截断'),setv('片段',''),setv('读位置',plus(1,mul(a,2))),If(ok,[repeat(mul(2,b),append('片段',char(buf,pos)),inc('读位置'))])],'值','操作')
 proc('读数',[need(And(Not(lt(a,0)),Not(gt(mul(2,plus(a,b)),length(buf)))),'COFF 读取越界'),setv('读值',0),setv('读位置',minus(mul(2,plus(a,b)),1)),If(ok,[repeat(b,setv('读值',plus(mul(x,256),plus(mul(16,minus(index('十六位',char(buf,pos)),1)),minus(index('十六位',char(buf,plus(pos,1))),1)))),inc('读位置',-2))])],'值','操作')
 proc('对象读名',[setv('读名',''),setv('名游标',a),get(a,1),loop(eq(x,0),need(And(gt(x,32),lt(x,127)),'非法符号名'),append('读名',char(''.join(chr(v) for v in range(32,127)),minus(x,31))),inc('名游标'),get(V('名游标'),1))],'值')
 proc('载入符号',[*check(a,0),get(plus(a,4)),C('对象读名',plus(V('字符串表'),x)),*read('符号位移',plus(a,8)),*read('所在节',plus(a,12),2),get(plus(a,16),1),If(eq(x,3),[setv('链接名',cat(mod,'@',src))],[setv('链接名',src)]),add(symbols,alias),If(gt(V('所在节'),0),[C('精确查找',alias),need(eq(V('符号序号'),0),cat('重复定义 ',alias)),add('标签',alias),If(eq(V('所在节'),1),[need(Not(gt(V('符号位移'),z)),'代码符号越界'),add('地址',plus(base,V('符号位移')))],[need(And(eq(V('所在节'),2),lt(V('符号位移'),V('数据长'))),'数据符号越界'),add('地址',plus(V('数据基址'),V('符号位移')))]),If(globalname(alias),[add('外部符号',alias)])])],'值')
 proc('载入补丁',[*read('补丁偏移',a),*read('对象索引号',plus(a,4)),*check(plus(a,8),4,2),need(lt(V('对象索引号'),n),'无效符号索引'),need(And(Not(lt(V('补丁偏移'),V('已加载'))),Not(gt(plus(V('补丁偏移'),4),z))),'补丁越界'),If(ok,[C('追加片',V('补丁偏移')),C('分支','rel32 ','',item(symbols,plus(1,V('对象索引号')))),inc('已加载',4)])],'值')
 proc('追加片',[If(gt(a,V('已加载')),[copy(plus(100,V('已加载')),minus(a,V('已加载'))),C('指令',cat(mod,' +',V('已加载')),V('片段')),setv('已加载',a)])],'值')
 proc('读COFF',[clear('十六位'),*[add('十六位',c) for c in '0123456789abcdef'],clear(symbols),setv('段基址',pc),setv('数据基址',plus(0x1710,div(length(data),2))),setv('对象字节',node('localio_getbytes',dict(FILE=cat(mod,'.obj')))),setv('错误',node('localio_error')),*check(0,0x28664),*read('符号表址',8),*read('符号数',12),*read('正文长',36),*check(40,100),*read('重定位起点',44),*read('修正数',52,2),*read('数据长',76),C('对齐数据113'),*check(80,plus(100,z)),*check(44,plus(100,plus(z,V('数据长')))),*check(8,plus(V('重定位起点'),mul(10,V('修正数')))),setv('字符串表',plus(V('符号表址'),mul(18,n))),get(V('字符串表')),need(eq(plus(V('字符串表'),x),div(length(buf),2)),'字符串表损坏'),need(Not(gt(plus(V('数据基址'),V('数据长')),0x17f0)),'全局空间超限'),copy(plus(100,z),V('数据长')),append('全局数据',V('片段')),add('链接布局',cat(mod,' @ ',pc,' + ',z)),*times(n,C('载入符号',plus(V('符号表址'),mul(18,minus(j,1))))),setv('已加载',0),*times(V('修正数'),C('载入补丁',plus(V('重定位起点'),mul(10,minus(j,1))))),If(ok,[C('追加片',z)])])
