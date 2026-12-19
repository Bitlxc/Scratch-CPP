"""Emit Scratch blocks for member arithmetic and compound assignment."""
def install_arithmetic(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');op62=arg('运算');off=arg('位置');tmp=V('临时返回字节')
 key=cat(cl,'::operator',op62);current=item('运算词栈')
 # Locate the outermost final operation before selecting the caller's slot.
 # Prefer the shallowest binary + or -, then *; equal precedence associates left.
 # Skip unary signs (a * -2) and unary dereference at operand boundaries.
 scan=V('运算探针');lev=V('运算层');tok=item('Token',scan)
 prevToken=item('Token',minus(scan,1));priority=plus(mul(lev,2),eq(tok,'*'))
 proc('扫描类运算',[setv('运算探针',a),setv('运算层',0),setv('最低优先级',mul(2,size('Token'))),setv('运算写回词',0),
  loop(Or(anyof(tok,[';','<EOF>']),gt(scan,size('Token'))),
   If(anyof(tok,['(','[']),[inc('运算层')]),If(anyof(tok,[')',']']),[inc('运算层',-1)]),
   If(And(anyof(tok,['+','-','*']),And(Not(anyof(prevToken,['=','(','[',',','+','-','*','/','%'])),Not(gt(priority,V('最低优先级'))))),[setv('最低优先级',priority),setv('运算写回词',scan)]),inc('运算探针')),
 ],'值')
 proc('类初始化式',[C('扫描类运算',plus(idx,1)),
  If(gt(V('运算写回词'),0),[adv,C('计算类结果',cl,size(sym))],
   [access('reference',size(sym)),*E('push rax'),C('复制调用',cl,cat(cl,'::',cl),size(sym)),*E('pop rax')])],'类')
 # Slot zero means the hidden result parameter, not a local variable.
 proc('计算类结果',[setv('运算接收槽',a),setv('运算结果类',cl),setv('写回完成',0),C('表达式'),
  If(Or(Not(exact(kind,cl)),eq(V('写回完成'),0)),[fail('E621 需要同类算术结果')]),*E('pop rax'),setv('运算写回词',0)],'类','值')
 # Look up the full member signature: the name alone may denote both int and T.
 def signature(code):return cat(key,'@',code,V('运算限定'))
 proc('解析运算目标',[setv('运算限定',''),If(anyof(op62,['+','-','*']),[setv('运算限定','#ro')]),
  setv('运算目标序',0),*choose(
   exact(kind,cl),[setv('运算目标序',index('重载键',signature('v')))],
   eq(kind,'double'),[setv('运算目标序',index('重载键',signature('d')))],
   anyof(kind,['int','char','bool']),[setv('运算目标序',index('重载键',signature('i'))),If(eq(V('运算目标序'),0),[setv('运算目标序',index('重载键',signature('d'))),If(gt(V('运算目标序'),0),[C('提升小数')])])],[]),
  If(eq(V('运算目标序'),0),[If(And(exact(kind,cl),And(anyof(op62,['+','-']),eq(index('重载名',key),0))),[fail(cat('E622 找不到 ',key))],[fail(cat('E621 运算对象或形参不匹配 ',key))])],
   [setv('运算目标名',item('重载目标',V('运算目标序')))])],'类','运算')
 proc('复合类运算',[adv,C('表达式'),C('解析运算目标',cl,op62),
  If(ok,[C('分支','call ','e8',cat('fn:',V('运算目标名'),'/2')),ins('discard compound receiver and operand','4883c410')])],'类','运算')
 proc('类二元运算',[If(And(gt(index('类名',cl),0),anyof(op62,['+','-','*'])),[C('选择二元140',cl,op62)],[fail('E621 不支持此类运算')]),
  If(ok,[If(eq(current,V('运算写回词')),[
   If(Not(exact(V('运算结果类'),cl)),[fail('E621 运算结果与接收类型不符')]),
   If(eq(V('运算接收槽'),0),[C('返回区地址')],[access('reference',V('运算接收槽'))]),C('调用类运算',cl,op62),setv('写回完成',1)],
   [C('运算临时',cl,op62,minus(2048,tmp))]),setv('结果类型',cl)])],'类','运算')
 # Existing stack: lhs,rhs. Append destination and duplicate lhs,rhs for ABI.
 # The hidden destination stays below both parameters. Callee returns it in RAX.
 proc('调用类运算', [*E('push rax'),ins('copy operator receiver','ffb42410000000'),ins('copy operator argument','ffb42410000000'),
  C('分支','call ','e8',cat('fn:',V('运算目标名'),'/2')),ins('discard operands and result slot','4883c428'),*E('push rax')],'类','运算')
 proc('运算临时',[C('预留表达式对象',cl),C('临时类地址',off),C('调用类运算',cl,op62),C('登记表达式对象',cl,off)],'类','运算','位置')
 proc('括号类后缀',[If(And(gt(index('类名',kind),0),isT('.')),[adv,C('读类成员',kind,0)])])
