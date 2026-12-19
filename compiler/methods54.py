"""Phase 54: build Scratch procedures for class overload sets and receiver calls."""
def install_methods(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');me=arg('方法');n=V('预读序');name=item('成员名',n);ret=item('方法类型',n)
 sig=V('参数编码');code=V('类型码');cv=V('形参限定');winner=V('胜者')
 def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 # Do not install a receiver in the signature. Method bodies bind it as slot 1.
 proc('预读方法组',[
  setv('预读序',V('方法开始')),loop(gt(n,size('成员名')),
   If(gt(index('同名方法',name),0),[
    setv('游标',item('方法声明位置',index('方法声明号',n))),C('预读方法参数',cl),
    If(has(name,'::operator='),[If(Or(Not(eq(ret,'self_ref')),Or(Not(anyof(sig,['v','m'])),isT('const'))),[fail('E581 赋值运算符需接受 const T& 或 T&& 并返回 T&')])]),
    If(has(name,'::operator[]'),[If(Or(Not(eq(num,1)),Or(eq(V('含缺省'),1),Not(anyof(sig,['i','c','b','d'])))),[fail('E561 下标运算符需要一个无默认值的数值形参')]),If(eq(ret,'void'),[fail('E561 下标运算符需要返回数值或标量引用')])]),
    *choose(anyof(name,[cat(cl,'::operator',s) for s in ['+','-','*']]),[
     If(Not(And(exact(ret,cl),And(anyof(sig,['v','i','d']),And(eq(V('含缺省'),0),isT('const'))))),[fail('E623 算术运算符需为 const 方法，接受 int、double 或同类 const 引用并返回同类对象')])],
     anyof(name,[cat(cl,'::operator',s) for s in ['+=','-=','*=']]),[
     If(Not(And(eq(ret,'self_ref'),And(anyof(sig,['v','i','d']),And(eq(V('含缺省'),0),Not(isT('const')))))),[fail('E631 复合赋值需返回同类引用并接受 int、double 或同类 const 引用')])],
     [If(Not(anyof(ret,['void','int','double','bool','char','iref_rw','iref_ro','dref_rw','dref_ro','self_ref','iptr_ro','iptr_rw'])),[fail('E541 不支持的重载方法返回类型')])]),
    setv('方法尾缀',''),If(gt(index('只读方法号',n),0),[setv('方法尾缀','#ro')]),
    If(gt(index('重载键',cat(name,'@',sig,V('方法尾缀'))),0),[fail('E514 类内重复方法签名')]),
    If(ok,[C('登记重载',name,ret),If(gt(index('只读方法号',n),0),[add('只读重载序',V('重载序'))]),setv('方法尾缀',''),add('原型名',V('重载符号')),add('原型类型',ret),
      add('重载方法号',n),add('重载方法符号',V('重载符号'))])]),inc('预读序'))],'类')
 proc('预读方法参数',[setv('参数编码',''),setv('参数数',0),setv('含缺省',0),clear('本次缺省'),take('('),
  If(Not(isT(')')),[C('预读方法形参',cl),loop(Not(isT(',')),adv,C('预读方法形参',cl))]),take(')')],'类')
 proc('预读方法形参',[setv('形参限定',0),If(isT('const'),[adv,setv('形参限定',1)]),
  *choose(isT(cl),[adv,If(isT('&&'),[If(eq(cv,1),[fail('E591 暂不支持 const T&&')]),adv,setv('类型码','m')],[If(eq(cv,0),[fail('E541 同类形参需为 const T& 或 T&&')]),take('&'),setv('类型码','v')])],
   isT('int'),[adv,If(isT('const'),[adv,setv('形参限定',1)]),*choose(
    isT('&'),[adv,If(eq(cv,1),[setv('类型码','s')],[setv('类型码','r')])],
    isT('*'),[adv,If(isT('const'),[adv]),If(eq(cv,1),[setv('类型码','q')],[setv('类型码','p')])],
    [setv('类型码','i')])],anyof(t,['double','char','bool']),[C('数值编码',t),adv],
   [fail('E541 不支持的重载方法形参')]),
  If(one(char(t),letter),[adv]),If(Not(anyof(t,['=',',',')'])),[fail('E541 不支持的重载方法形参')]),
  If(And(isT('='),anyof(code,['r','s','p','q','v'])),[fail('E523 引用和指针形参暂不支持默认值')]),
  append('参数编码',code),inc('参数数'),C('读取缺省')],'类')
 pos=index('重载方法号',V('方法序号'))
 proc('生成单方法',[If(gt(pos,0),[C('方法体',cl,item('重载方法符号',pos),typ)],[C('方法体',cl,me,typ)])],'类','方法','类型名')
 seq=V('重载序')
 proc('类外重载',[C('预读方法参数',cl),setv('方法尾缀',''),If(isT('const'),[setv('方法尾缀','#ro')]),setv('重载序',index('重载键',cat(me,'@',sig,V('方法尾缀')))),setv('方法尾缀',''),
  If(eq(seq,0),[fail('E542 类外定义没有对应的声明')],[
   If(Not(eq(item('重载返回',seq),V('类外返回'))),[fail('E513 方法返回类型不一致')]),
   If(gt(index('函数名',item('重载目标',seq)),0),[fail('E514 重新定义方法')]),
   If(eq(V('含缺省'),1),[fail('E523 默认值需在类内指定')]),
   If(ok,[setv('游标',a),C('方法体',cl,item('重载目标',seq),item('重载返回',seq))])])],'类','方法','值')
 # The receiver already sits below the explicit arguments. Count it only for
 # the final native call and stack cleanup, never for ranking or conversions.
 proc('重载方法调用',[If(eq(a,1),[take('(')]),add('调用起点',idx),add('调用类型串',''),add('调用名',me),add('实参数量',0),
  If(eq(a,1),[If(Not(isT(')')),[C('数值一参'),loop(Not(isT(',')),adv,C('数值一参'))]),take(')')]),
  If(eq(a,2),[C('下标实参')]),If(eq(a,3),[C('复制实参')]),If(anyof(a,[4,5]),[C('返回对象实参',a)]),If(ok,[C('选重载',me)]),If(ok,[C('补齐数值参数',winner),C('转换栈参数',item('重载形参',winner)),
   replace('实参数量',size('实参数量'),plus(1,item('实参数量'))),C('调用目标',item('重载目标',winner))],
   [pop('实参数量'),pop('调用名')]),pop('调用类型串'),pop('调用起点')],'方法','值')
