"""Emit Scratch procedures for inline static functions and literal-backed class constants."""
def install_static96(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 owner=arg('记录');scope=V('静态作用类');cursor=V('静态函数序');saved=arg('原位')
 def key(cl,member):return cat(cl,'::',member)
 def known(n):return Or(gt(index('静态文本键',n),0),gt(index('静态方法键',n),0))
 proc('静态声明分派',[
  If(isT('constexpr'),[C('声明文本常量',owner)],[
   If(isT('std'),eat('std','::')),If(isT('ostream'),[adv,If(Not(isT('&')),[fail('E980 输出流返回需要引用')])]),
   If(And(anyof(t,['void','int','bool','char','double','string','&']),eq(at(2),'(')),[
    If(Not(eq(V('COFF开关'),1)),[fail('E960 静态方法需要 COFF 模式')]),
    If(gt(index('静态文本键',key(owner,nextT)),0),[fail('E961 静态成员名称冲突')]),
    add('静态方法键',key(owner,nextT)),add('静态方法位',idx),inc('游标',2),C('跳过配对','(',')'),
    If(Not(isT('{')),[fail('E962 需要类内静态方法定义')]),C('跳过配对','{','}')
   ],[If(eq(nextT,'::'),[C('静态枚举声明',owner)],[C('记录静态声明',owner)])])])],'记录')
 proc('声明文本常量',[
  *eat('constexpr','const','char','*'),
  If(Not(one(char(t),letter)),[fail('E963 需要类常量名')]),
  If(Or(known(key(owner,t)),gt(index('静态成员名',key(owner,t)),0)),[fail('E961 静态成员名称冲突')]),
  add('静态文本键',key(owner,t)),adv,take('='),
  If(Not(exact(char(t),quote)),[fail('E964 类文本常量需要字符串字面量')]),
  add('静态文本位',idx),loop(Not(exact(char(t),quote)),adv),take(';')],'记录')
 # Generate after class scope is complete. Keep 当前类 empty for the free-function ABI.
 proc('生成静态函数组',[
  setv('静态函数序',V('本类静态起点')),setv('静态作用类',owner),
  loop(gt(cursor,size('静态方法键')),
   setv('游标',item('静态方法位',cursor)),If(isT('&'),[C('函数',item('静态方法键',cursor),'outref98')],[C('函数',item('静态方法键',cursor),t)]),inc('静态函数序')),
  setv('静态作用类',''),setv('游标',saved)],'记录','原位')
 proc('静态文本取值',[
  setv('游标',item('静态文本位',index('静态文本键',a))),C('字符串常量',t),
  ins('push constant text','52'),setv('结果类型','string'),setv('游标',plus(saved,1))],'值','原位')
 proc('取静态项',[
  If(gt(index('静态文本键',a),0),[C('静态文本取值',a,idx)],[C('原调用',a)])],'值')
 proc('文本显式转换',[adv,take('('),C('表达式'),take(')'),If(Not(eq(V('结果类型'),'string')),[fail('E965 字符串构造需要文本')])])
 qualified=key(t,at(2));local=key(scope,t)
 return [And(eq(nextT,'::'),known(qualified)),[inc('游标',2),C('取静态项',key(item('Token',minus(idx,2)),t))],
  And(Not(eq(scope,'')),And(eq(index(sym,t),0),known(local))),[C('取静态项',local)],
  And(Not(eq(scope,'')),isT('this')),[fail('E966 静态方法不能使用 this')],
  And(isT('std'),And(eq(nextT,'::'),And(eq(at(2),'string'),eq(at(3),'(')))),[inc('游标',2),C('文本显式转换')],
  And(isT('string'),eq(nextT,'(')),[C('文本显式转换')]]
