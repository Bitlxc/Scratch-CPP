"""Build Scratch integer-expression procedures for #if and #elif."""
def install_conditions(env, context):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 from compiler.pp_integer102 import install_pp_integer
 install_pp_integer(globals(),context)
 line=context['line'];tail=context['tail'];diag=context['diag'];remove=context['remove'];change=context['change']
 val=V('预值');on=arg('求值');lhs=arg('左数');op=arg('算符');after=plus(line,2)
 def truth(x):return Not(eq(x,0))
 def put(x):return setv('预值',x)
 def boolean(x):return put(plus(0,x))
 # Resolve defined before normal expansion so the name is never substituted.
 proc('预条件求值',[setv('游标',after),loop(gt(idx,tail),
  If(exact(t,'defined'),[C('预定义检查',plus(0,eq(nextT,'(')))]),adv),
  If(ok,[setv('预起点',after),C('展开前段')]),
  If(ok,[setv('游标',after),setv('预深度',0),C('预或',1),
   If(Not(gt(idx,tail)),diag('E821 条件表达式有多余内容')),setv('预启用',plus(0,truth(val)))])])
 operand=item('Token',plus(plus(idx,1),a))
 proc('预定义检查',[If(Or(Not(one(char(operand),letter)),And(eq(a,1),Not(eq(at(3),')')))),diag('E822 defined 需要宏名'),[
  C('查预宏',operand),change('Token',idx,plus(0,gt(V('预宏号'),0))),repeat(plus(1,mul(2,a)),*remove(plus(idx,1)))])],'值')
 # Retain the left operand and operator in the procedure frame. Skipped
 # operands still parse, but arithmetic faults do not fire during short circuit.
 levels=[('预或',['||']),('预与',['&&']),('预相等',['==','!=']),('预关系',['<','<=','>','>=']),('预加减',['+','-']),('预乘除',['*','/','%'])]
 absval=lambda x:node('operator_mathop',{'NUM':x},{'OPERATOR':['abs',None]})
 floor=lambda x:node('operator_mathop',{'NUM':x},{'OPERATOR':['floor',None]})
 quot=V('预商')
 def binary(k):
  if k in ('/','%'):
   return [If(eq(val,0),diag('E823 条件表达式除数为零'),[
    setv('预商',floor(math('divide')(absval(lhs),absval(val)))),
    If(Not(eq(plus(0,lt(lhs,0)),plus(0,lt(val,0)))),[setv('预商',minus(0,quot))]),
    put(quot if k=='/' else minus(lhs,mul(quot,val)))])]
  if k in ('+','-','*'):return [put({'+':plus,'-':minus,'*':mul}[k](lhs,val))]
  return [boolean({'||':Or(truth(lhs),truth(val)),'&&':And(truth(lhs),truth(val)),
   '==':eq(lhs,val),'!=':Not(eq(lhs,val)),'<':lt(lhs,val),'>':gt(lhs,val),
   '<=':Not(gt(lhs,val)),'>=':Not(lt(lhs,val))}[k])]
 for i,(name,ops) in enumerate(levels):
  child=levels[i+1][0] if i+1<len(levels) else '预一元'
  proc(name,[C(child,on),loop(Not(anyof(t,ops)),C(name+'合并',on,val,t))],'求值')
  rhs=on
  if name=='预或':rhs=plus(0,And(eq(on,1),eq(lhs,0)))
  if name=='预与':rhs=plus(0,And(eq(on,1),truth(lhs)))
  proc(name+'合并',[adv,C(child,rhs),If(And(ok,eq(on,1)),choose(*[v for k in ops for v in (eq(op,k),binary(k))],[]),[put(0)])],'求值','左数','算符')
 proc('预一元',[inc('预深度'),If(gt(V('预深度'),64),diag('E824 条件括号或一元运算嵌套过深'),choose(
  anyof(t,['!','+','-']),[C('预前缀',on,t)],
  eq(t,'('),[adv,C('预或',on),If(eq(t,')'),[adv],diag('E821 条件表达式缺少右括号'))],
  And(exact(t,'L'),exact(char(nextT),"'")),[adv,C('预字符',t),adv],
  exact(char(t),"'"),[C('预字符',t),adv],
  one(char(t),digit),[C('预整数',t),adv],
  exact(t,'true'),[put(1),adv],one(char(t),letter),[put(0),adv],diag('E821 条件表达式需要操作数'))),inc('预深度',-1)],'求值')
 proc('预前缀',[adv,C('预一元',on),If(eq(op,'!'),[boolean(eq(val,0))]),If(eq(op,'-'),[put(minus(0,val))])],'求值','算符')
