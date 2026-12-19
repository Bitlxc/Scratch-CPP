"""Emit block procedures for explicit class copy construction and assignment."""
def install_copy(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');me=arg('方法')
 # Destination address is already on the stack. A nonzero slot marks a new
 # object that must not be used as its own initializer. Existing aliases are OK.
 moving=And(isT('std'),And(eq(nextT,'::'),eq(at(2),'move')))
 proc('复制调用',[take('='),If(moving,[C('查名字',at(4))],[C('查名字',t)]),
  If(Or(eq(slot,0),Or(eq(slot,a),Not(exact(item('类型',slot),cl)))),[fail('E582 复制来源必须是已构造的同类对象')]),
  If(And(eq(index('重载键',cat(me,'@v')),0),eq(index('重载键',cat(me,'@m')),0)),[fail('E581 缺少显式拷贝或移动方法')]),
  If(ok,[add('接收限定',0),C('重载方法调用',me,3),pop('接收限定')])],'类','方法','值')
 # std::move changes overload ranking only. The method body owns the transfer.
 # A const source stays eligible only for const T&. Named T&& fields are lvalues.
 proc('移动实值', [*eat('std','::','move','('),C('查名字',t),
  If(Or(eq(slot,0),Or(Not(eq(nextT,')')),Not(has(cat(':',item('调用名')),cat(':',item('类型',slot),'::'))))),[fail('E591 std::move 需要具名同类对象')]),
  If(ok,[access('reference',slot),*E('push rax'),If(gt(index('只读槽',slot),0),[setv('类型码','v')],[setv('类型码','m')]),adv,take(')')])],'值')
 proc('复制实参',[If(moving,[C('移动实值',0)],[C('查变量',t),C('复制来源',slot),setv('类型码','v')]),
  node('data_replaceitemoflist',dict(INDEX=size('调用类型串'),ITEM=V('类型码')),L('调用类型串')),
  node('data_replaceitemoflist',dict(INDEX=size('实参数量'),ITEM=1),L('实参数量'))])
 proc('复制来源',[access('reference',a),*E('push rax'),adv,
  If(isT('='),[C('检查写入',a),C('复制调用',item('类型',a),cat(item('类型',a),'::operator='),0)]),
  If(Not(isT(';')),[fail('E582 复制来源需为同类对象或赋值结果')])],'值')
