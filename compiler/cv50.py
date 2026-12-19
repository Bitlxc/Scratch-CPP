"""Build phase 50 type checks as Scratch procedures. No source is parsed here."""
def install_cv(env):
 globals().update(env)
 def ro(i):return gt(index('只读槽',i),0)
 def pointee(i):return gt(index('只读目标',i),0)
 def paramkey():return cat(item('调用名'),'/',plus(item('实参数量'),1))
 cv=arg('限定');baseType=arg('基础类型');refkey=V('引用键')
 proc('清除限定',[until(Not(gt(item('只读槽'),item('边界'))),pop('只读槽')),until(Not(gt(item('只读目标'),item('边界'))),pop('只读目标'))])
 proc('检查写入',[If(And(gt(a,0),ro(a)),[fail(cat('E501 const 对象不可写: ',item(sym,a)))])],'值')
 proc('检查目标',[If(pointee(a),[fail('E502 不可通过指针写入 const 目标')])],'值')
 proc('赋值检查',[
  If(anyof(t,['++','--']),[C('查名字',nextT),If(eq(at(2),'['),[C('检查下标',slot)],[C('检查写入',slot)])],
   [If(eq(nextT,'['),[C('检查下标',slot)],[If(Not(And(gt(index('类名',item('类型',slot)),0),And(eq(nextT,'.'),anyof(at(3),['(','.'])))),[C('检查写入',slot)])])])])
 proc('检查下标',[If(eq(index('下标类126',item('类型',a)),0),[If(anyof(item('类型',a),['ptr','pv125']),[C('检查目标',a)],[C('检查写入',a)])])],'值')
 proc('校验指针',[If(And(eq(V('目标限定'),1),Not(pointee(a))),[fail('E503 指针转换丢失 const 限定')])],'值')
 proc('限定声明',[setv('前置限定',0),If(isT('const'),[adv,setv('前置限定',1)]),C('基础声明',t,V('前置限定'))])
 proc('基础声明',[adv,If(isT('const'),[adv,C('限定项组',baseType,1)],[C('限定项组',baseType,cv)])],'基础类型','限定')
 proc('限定项组',[C('限定项',baseType,cv),loop(Not(isT(',')),adv,C('限定项',baseType,cv))],'基础类型','限定')
 proc('限定项',[*choose(
  And(eq(baseType,'char'),isT('*')),[adv,If(Not(eq(cv,1)),[fail('E771 仅支持 const char*')]),C('绑定','cstr',0),take('='),C('表达式'),If(Not(anyof(kind,['string','cstr','cp80'])),[fail('E773 需要字符串')]),*E('pop rax'),access('wide',size(sym))],
  And(eq(baseType,'double'),isT('&')),[adv,C('绑定','tplref:double',0),If(eq(cv,1),[add('只读槽',size(sym))]),take('='),C('绑定浮点左值',cv),*E('pop rax'),access('wide',size(sym))],
  And(eq(baseType,'int'),isT('&')),[adv,C('绑定','ref',0),If(eq(cv,1),[add('只读槽',size(sym))]),take('='),C('引用实值',cv),*E('pop rax'),access('wide',size(sym))],
  And(eq(baseType,'int'),isT('*')),[adv,If(isT('*'),[fail('E509 暂不支持多层 const 指针')]),setv('固定指针',0),If(isT('const'),[adv,setv('固定指针',1)]),C('绑定','ptr',0),If(eq(cv,1),[add('只读目标',size(sym))]),If(eq(V('固定指针'),1),[add('只读槽',size(sym))]),take('='),C('表达式'),C('校验指针',size(sym)),If(Not(eq(kind,'ptr')),[fail('指针初始化类型不符')]),*E('pop rax'),access('wide',size(sym))],
  [C('绑定',baseType,0),If(eq(cv,1),[add('只读槽',size(sym)),If(Not(anyof(t,['=','{'])),[fail('E504 const 声明必须初始化')])]),If(eq(baseType,'double'),[C('小数声明',size(sym))],[C('常规一项',baseType)])])],'基础类型','限定')
 # Qualified parameters use the same ABI as their unqualified equivalents.
 proc('登记限定',[setv('引用键',cat(V('声明函数'),'/',plus(num,1))),
  If(eq(V('形参限定'),1),[If(Or(anyof(item('类型'),['ptr','pu125','pv125','pb125']),gt(item('维数'),0)),[add('只读目标',size(sym)),add('只读指针参数',refkey)],[add('只读槽',size(sym)),If(eq(item('类型'),'ref'),[add('只读引用参数',refkey)])])]),
  If(eq(V('指针自身限定'),1),[add('只读槽',size(sym))]),
  If(Or(anyof(item('类型'),['ptr','pu125','pv125','pb125']),gt(item('维数'),0)),[add('指针形参位置',refkey)])])
 proc('检查指针参数',[If(And(gt(index('参数表形参',paramkey()),0),Not(eq(kind,'argv84'))),[fail('E841 需要 char** 参数')]),If(And(gt(index('可写字串参数',paramkey()),0),Not(Or(eq(kind,'cp80'),And(eq(V('COFF开关'),1),eq(kind,'wrw108'))))),[fail('E801 需要可写字符指针')]),If(And(anyof(kind,['ptr','pu125','pb125','pv125']),And(eq(V('目标限定'),1),And(gt(index('指针形参位置',paramkey()),0),eq(index('只读指针参数',paramkey()),0)))),[fail('E503 指针实参丢失 const 限定')])])
 # Use true aliases for named int lvalues and array elements. Other const arguments
 # receive a distinct frame slot, including nested calls and local references.
 proc('临时整数地址',[C('表达式'),If(Not(anyof(kind,['int','double','bool','char'])),[fail('E507 const int& 需要数值')]),If(eq(kind,'double'),[C('标量转换','int')]),inc('占用',8),If(gt(used,2048),[fail('引用临时空间不足')]),C('小端32',minus(0,used)),*E('pop rax'),ins('store const reference temporary',disp('8985')),ins('address const reference temporary',disp('488d85')),*E('push rax'),setv('结果类型','ptr')])
 proc('引用实值',[C('查名字',t),setv('实值槽',slot),C('引用判定',V('实值槽'),cv)],'限定')
 endarg=anyof(nextT,[',',')',';'])
 proc('引用判定',[*choose(
  And(gt(index('类名',item('类型',a)),0),Or(eq(nextT,'['),And(eq(nextT,'.'),eq(at(3),'(')))),[C('绑定方法结果',a,cv)],
  And(gt(a,0),Or(And(endarg,And(anyof(item('类型',a),['int','ref']),eq(item('维数',a),0))),eq(nextT,'['))),[
   If(And(eq(cv,0),Or(And(ro(a),Not(eq(item('类型',a),'ptr'))),And(eq(nextT,'['),pointee(a)))),[fail('E505 int& 不能绑定 const 对象')]),adv,C('引用地址',a)],
  isT('*'),[adv,C('原子'),If(Not(eq(kind,'ptr')),[fail('E506 int& 需要可修改的整数左值')]),If(And(eq(cv,0),eq(V('目标限定'),1)),[fail('E505 int& 不能绑定 const 对象')])],
  eq(cv,1),[C('临时整数地址')],[fail('E506 int& 需要可修改的整数左值')])],'值','限定')

 # Resolve line/column only for the first diagnostic. No counters in the lexer hot path.
 proc('诊断位置',[setv('诊断行',1),setv('诊断列',1),setv('读字',1),
  repeat(minus(item('词地址',idx),1),If(exact(char(item('词源',idx),V('读字')),'\n'),[inc('诊断行'),setv('诊断列',1)],[inc('诊断列')]),inc('读字')),
  setv('诊断点',cat('行 ',V('诊断行'),' 列 ',V('诊断列')))])
