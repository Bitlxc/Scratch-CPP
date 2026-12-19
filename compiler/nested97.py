"""Block procedures for nested type scopes and enum-valued arguments."""
def install_nested97(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 owner=arg('记录');path=V('枚举路径');etype=V('内枚举类型');val=V('内枚举值');scope=V('静态作用类')
 def join(x,y):return cat(x,'::',y)
 def found(table,x):return gt(index(table,x),0)
 def qualified(x):return Or(found('嵌套作用域',x),found('内枚举名',x))
 def member(x):return found('内枚举项',x)
 def valid():return If(Not(one(char(t),letter)),[fail('E970 需要标识符')])
 proc('嵌套类型声明',[adv,valid(),C('嵌套类型体',join(owner,t))],'记录')
 proc('嵌套类型体',[
  If(qualified(owner),[fail('E971 重复嵌套类型')]),add('嵌套作用域',owner),adv,take('{'),
  loop(isT('}'),*choose(isT('enum'),[C('类内枚举',owner)],isT('struct'),[C('嵌套类型声明',owner)],
    [fail('E972 嵌套结构体目前只支持枚举及嵌套类型')])),*eat('}',';')],'记录')
 proc('类内枚举',[
  adv,setv('内枚举限定',0),If(anyof(t,['struct','class']),[adv,setv('内枚举限定',1)]),valid(),
  setv('内枚举类型',join(owner,t)),If(qualified(etype),[fail('E971 重复嵌套类型')]),add('内枚举名',etype),adv,
  If(isT(':'),eat(':','int')),take('{'),setv('内枚举值',0),
  loop(isT('}'),valid(),setv('内枚举短名',t),adv,
   If(isT('='),[adv,setv('枚举符号',1),If(isT('-'),[setv('枚举符号',-1),adv]),
    If(Or(Not(one(char(t),digit)),And(gt(length(t),1),exact(char(t),'0'))),[fail('E973 需要十进制整数')]),
    If(has(t,'.'),[fail('E973 需要十进制整数')]),setv('内枚举值',mul(t,V('枚举符号'))),adv]),
   If(Or(lt(val,-2147483648),gt(val,2147483647)),[fail('E974 枚举超出 int 范围')]),
   C('登记内枚举项',join(etype,V('内枚举短名'))),
   If(eq(V('内枚举限定'),0),[C('登记内枚举项',join(owner,V('内枚举短名')))]),inc('内枚举值'),If(Not(isT('}')),[take(',')])),*eat('}',';')],'记录')
 proc('登记内枚举项',[If(member(a),[fail('E975 枚举成员重复')]),add('内枚举项',a),add('内枚举数',val),add('内枚举项类型',etype)],'值')
 # Leave the cursor on the final component for the existing declarator / case parsers.
 proc('查枚举路径',[setv('枚举路径',t),If(And(Not(eq(scope,'')),qualified(join(scope,t))),[setv('枚举路径',join(scope,t))]),
  loop(Not(eq(nextT,'::')),inc('游标',2),valid(),append('枚举路径',cat('::',t)))])
 proc('嵌套枚举形参',[C('查枚举路径'),If(Not(found('内枚举名',path)),[fail('E976 未知嵌套枚举类型')]),
  append('签名',cat('_',path)),C('形参名',path)])
 proc('嵌套枚举值',[C('查枚举路径'),If(Not(member(path)),[fail('E977 未知嵌套枚举成员')]),
  C('立即数',item('内枚举数',index('内枚举项',path))),*E('push rax'),setv('结果类型',item('内枚举项类型',index('内枚举项',path))),adv])
 proc('嵌套枚举标签',[C('查枚举路径'),If(Not(member(path)),[fail('E977 未知嵌套枚举成员')]),C('小端32',item('内枚举数',index('内枚举项',path)))])
 proc('静态枚举声明',[
  setv('静态作用类',owner),C('查枚举路径'),setv('静态作用类',''),
  If(Not(found('内枚举名',path)),[fail('E976 未知嵌套枚举类型')]),adv,valid(),
  If(found('静态成员名',join(owner,t)),[fail('E984 重复静态枚举字段')]),
  add('静态成员名',join(owner,t)),add('外部变量',join(owner,t)),add('全局类型',path),adv,take(';')],'记录')
 proc('静态枚举定义',[C('查枚举路径'),setv('静态枚举类型',path),adv,C('查枚举路径'),
  If(Or(Not(found('静态成员名',path)),Not(eq(item('全局类型',index('外部变量',path)),V('静态枚举类型')))),[fail('E985 静态枚举字段类型不匹配')]),
  If(found('数据定义',path),[fail('E984 重复静态枚举字段')]),add('数据定义',path),adv,take('='),C('查枚举路径'),
  If(Not(eq(item('内枚举项类型',index('内枚举项',path)),V('静态枚举类型'))),[fail('E985 静态枚举初值类型不匹配')]),
  C('小端32',item('内枚举数',index('内枚举项',path))),add('数据初值',cat(V('小端'),'00000000')),adv,take(';')])
 return And(eq(nextT,'::'),Or(qualified(join(t,at(2))),Or(member(join(t,at(2))),And(Not(eq(scope,'')),qualified(join(scope,t))))))
