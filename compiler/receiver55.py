"""Generate Scratch blocks for class receiver qualification and scalar reference returns."""
def install_receiver(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');me=arg('方法');cv=arg('限定');key=cat(cl,'::',me)
 def ro(n):return gt(index('只读槽',n),0)
 ref=anyof(kind,['iref_rw','iref_ro'])
 proc('对象局部',[If(eq(nextT,'&'),[
  inc('游标',2),C('绑定',cl,1),take('='),C('查变量',t),
  If(And(eq(nextT,'['),gt(index('下标类126',item('类型',slot)),0)),[C('绑定下标对象133',cl,cv)],[
  If(Or(eq(slot,size(sym)),Not(exact(item('类型',slot),cl))),[fail('E553 对象引用类型不匹配')]),
  If(And(eq(cv,0),ro(slot)),[fail('E505 不能绑定只读对象')]),
  access('reference',slot),access('wide',size(sym)),adv])],[C('局部类',cl)]),
  If(eq(cv,1),[add('只读槽',size(sym))])],'类','限定')
 proc('限定分派',[If(gt(index('字符接口142',key),0),[C('选择字符方法142',key,cv)],[C('分派指针127',cl,me,cv)])],'类','方法','限定')
 proc('分派指针127',[If(gt(index('指针接口127',key),0),[C('选择指针方法127',key,cv)],[C('原限定分派127',cl,me,cv)])],'类','方法','限定')
 proc('原限定分派127',[
  If(And(eq(cv,1),And(eq(index('重载名',key),0),eq(index('只读方法号',index('成员名',key)),0))),[fail('E551 const 对象不能调用可写方法')]),
  add('接收限定',cv),adv,C('方法实参',key),pop('接收限定'),C('还原指针方法结果')],'类','方法','限定')
 # Address results are kept until a context requires a value, store or alias.
 proc('引用取值',[If(has(kind,'objref133:'),[C('引用读路径133',kind)]),If(has(kind,'ref126:'),[C('取引用126',kind)]),If(anyof(kind,['dref_rw','dref_ro']),[*E('pop rax'),ins('load returned double','f20f1000'),C('压入小数')]),If(ref,[ins('load returned integer reference','588b0050'),setv('结果类型','int')])])
 proc('方法语句收尾',[If(anyof(t,[';',',',')']),E('pop rax'),[
  *choose(has(kind,'objref133:'),[C('引用写路径133',kind)],has(kind,'ref126:'),[C('写引用126',kind)],eq(kind,'dref_rw'),[C('写小数元素',t)],eq(kind,'iref_rw'),[C('写元素',t)],[fail('E551 方法结果不可写')])])])
 proc('返回字段引用',[
  If(And(eq(V('只读自身'),1),eq(V('本函数返回'),'iref_rw')),[fail('E551 const 方法不可返回可写字段引用')]),
  If(isT('this'),eat('this','->')),C('查名字',t),
  If(And(eq(item('引用',slot),9),Or(And(eq(item('类型',slot),'ptr'),eq(nextT,'[')),And(eq(item('类型',slot),'int'),Or(And(eq(item('维数',slot),0),eq(nextT,';')),And(eq(item('维数',slot),1),eq(nextT,'[')))))),
    [adv,C('整数左值地址',slot),If(Not(isT(';')),[fail('E552 引用返回需直接指定字段或下标')])],
    [fail('E552 仅支持返回本对象的 int 字段、数组或指针下标引用')])])
 proc('绑定方法结果',[adv,C('实例读取',a),If(Not(ref),[fail('E506 需要返回整数引用的方法')]),
  If(And(eq(cv,0),eq(kind,'iref_ro')),[fail('E505 int& 不能绑定只读返回值')])],'值','限定')

 proc('返回浮点引用',[
  If(And(eq(V('只读自身'),1),eq(V('本函数返回'),'dref_rw')),[fail('E551 const 方法不可返回可写字段引用')]),
  If(isT('this'),eat('this','->')),C('查名字',t),
  If(And(eq(item('引用',slot),9),And(eq(item('类型',slot),'dptr'),eq(nextT,'['))),[
    access('reference',slot),*E('push rax'),adv,C('浮点指针下标'),If(Not(isT(';')),[fail('E672 需要直接返回 double 指针下标')])],
   [fail('E672 仅支持返回自身 double 指针下标的引用')])])

 # Preserve the actual address until binding; the expression parser would load a copy.
 proc('绑定浮点左值',[C('查名字',t),If(Or(eq(slot,0),eq(slot,size(sym))),[fail('E751 需要已有的浮点左值')],[C('选择浮点左值',slot,cv)])],'限定')
 st=item('类型',a)
 proc('选择浮点左值',[*choose(
  And(gt(index('类名',st),0),Or(eq(nextT,'['),And(eq(nextT,'.'),eq(at(3),'(')))),[
   adv,C('实例读取',a),If(Not(anyof(kind,['dref_rw','dref_ro'])),[fail('E751 方法必须返回 double 引用')]),
   If(And(eq(cv,0),eq(kind,'dref_ro')),[fail('E505 double& 不能绑定只读返回值')])],
  And(eq(st,'dptr'),eq(nextT,'[')),[adv,access('reference',a),*E('push rax'),C('浮点指针下标')],
  anyof(st,['double','tplref:double']),[
   If(And(eq(cv,0),ro(a)),[fail('E505 double& 不能绑定只读变量')]),adv,
   If(gt(item('维数',a),0),[If(Not(isT('[')),[fail('E751 数组需要下标')]),C('寻址',a)],
    [If(eq(st,'tplref:double'),[access('reference',a)],[access('address',a)]),*E('push rax')])],
  [fail('E751 需要 double 左值')]),If(Not(anyof(t,[';',','])),[fail('E751 需要直接绑定的浮点左值')])],'值','限定')
