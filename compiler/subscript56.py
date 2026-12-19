"""Build Scratch subscript calls. The receiver is already on the native stack."""
def install_subscript(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 key=cat(item('类型',a),'::operator[]')
 proc('下标方法',[If(gt(index('下标类126',item('类型',a)),0),[C('调用下标126',a)],[C('原下标方法126',a)])],'值')
 proc('原下标方法126',[
  If(eq(index('重载名',key),0),[fail('E562 该类没有可用的 operator[]')],[
   add('接收限定',plus(0,gt(index('只读槽',a),0))),C('重载方法调用',key,2),pop('接收限定')])],'值')
 proc('下标实参',[take('['),If(isT(']'),[fail('E561 下标不能为空')],[C('数值一参')]),
  If(isT(','),[fail('E561 暂支持单一下标')]),take(']')])
 # For overload resolution preserve the actual alias and evaluate the index once.
 proc('下标作实参',[adv,C('实例读取',a),*choose(
  eq(kind,'iref_rw'),[setv('类型码','l')],eq(kind,'iref_ro'),[setv('类型码','k')],
  [C('数值编码',kind)])],'值')
 proc('前置对象下标',[inc('游标',2),C('实例读取',a),
  If(Not(eq(kind,'iref_rw')),[fail('E551 下标结果不可写')],
   [*E('pop rax'),If(eq(b,'++'),[ins('inc [rax]','ff00')],[ins('dec [rax]','ff08')])])],'值','操作')
