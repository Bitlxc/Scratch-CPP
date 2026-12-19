"""Scratch class-return ABI: caller destination below all explicit arguments."""
def install_returns(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');scan=V('返回扫描');level=V('返回层');word60=item('Token',scan)
 last=V('末返回');first=plus(idx,1)
 def token(n):return item('Token',plus(last,n))
 # Prefer the first outer local when one final statement returns it.
 # Other exits construct the destination by move/copy before lexical cleanup.
 proc('分析类返回',[setv('返回参数数',num),setv('返回扫描',first),setv('返回层',1),setv('末返回',0),setv('返回次数',0),
  loop(eq(level,0),If(Or(gt(scan,size('Token')),eq(word60,'<EOF>')),[fail('E601 对象返回函数未闭合')]),
   If(eq(word60,'{'),[inc('返回层')]),If(eq(word60,'}'),[inc('返回层',-1)]),
   If(eq(word60,'return'),[inc('返回次数'),If(eq(level,1),[setv('末返回',scan)])]),inc('返回扫描')),
  If(Or(eq(last,0),Not(eq(item('Token',minus(scan,2)),';'))),[fail('E601 对象返回需要末尾 return')]),
  If(And(eq(V('返回次数'),1),And(exact(nextT,cl),And(one(char(at(2)),letter),And(exact(at(2),token(1)),eq(plus(last,4),scan))))),[setv('直构词号',first)],
   [If(And(And(eq(V('返回次数'),1),eq(plus(last,4),scan)),And(eq(index('重载键',cat(cl,'::',cl,'@v')),0),eq(index('重载键',cat(cl,'::',cl,'@m')),0))),[C('查找外层返回对象',cl,first)])])],'类')
 proc('返回区地址',[C('小端32',plus(16,mul(8,V('返回参数数')))),ins('load caller result address',disp('488b85'))])
 proc('工厂调用',[If(Not(exact(cl,item('工厂类型',index('类工厂',f)))),[fail('E602 返回对象类型不匹配')]),
  *E('push rax'),C('原调用',f),*E('pop rax','pop rax')],'类','函数')
 proc('返回对象实参',[
  node('data_replaceitemoflist',dict(INDEX=size('调用类型串'),ITEM=V('返回类别')),L('调用类型串')),
  node('data_replaceitemoflist',dict(INDEX=size('实参数量'),ITEM=1),L('实参数量'))],'值')
 proc('类返回语句',[If(And(isT(cl),eq(nextT,'(')),[C('直接返回构造140',cl)],[If(And(eq(nextT,'('),gt(index('类工厂',t),0)),[C('返回区地址'),C('工厂调用',cl,t)],[C('具名或运算返回',cl)])]),
  take(';'),C('收齐表达式'),C('释放至',0),C('返回区地址'),ins('return class destination','c9c3')],'类')
 proc('具名或运算返回',[C('扫描类运算',idx),If(gt(V('运算写回词'),0),[C('计算类结果',cl,0)],
  [C('查名字',t),If(Or(eq(slot,0),Or(Not(exact(item('类型',slot),cl)),Not(eq(nextT,';')))),[fail('E602 需要同类对象或同类返回调用')],
   [If(Not(eq(slot,V('直构槽'))),[C('转交返回对象',cl,slot)]),adv])])],'类')
 proc('转交返回对象',[C('返回区地址'),C('清空类实例',cl),C('返回区地址'),*E('push rax'),access('reference',a),*E('push rax'),
  If(Or(gt(index('只读槽',a),0),Not(eq(item('引用',a),0))),[setv('返回类别','v')],[setv('返回类别','m')]),
  add('接收限定',0),C('重载方法调用',cat(cl,'::',cl),4),pop('接收限定'),*E('pop rax')],'类','值')
 # Assignment materializes a temporary; its destructor runs at statement end.
 proc('工厂赋值',[C('分配区',item('类大小',index('类名',cl))),C('使用返回临时',cl,f,used)],'类','函数')
 proc('临时类地址',[C('小端32',minus(0,a)),ins('address of class temporary',disp('488d85'))],'值')
 proc('使用返回临时',[C('工厂调用',cl,f),C('临时类地址',a),*E('push rax'),setv('返回类别','m'),
  add('接收限定',0),C('重载方法调用',cat(cl,'::operator='),5),pop('接收限定'),*E('pop rax'),
  If(gt(index('成员名',cat(cl,'::~',cl)),0),[C('临时类地址',a),*E('push rax'),C('分支','call ','e8',cat('fn:',cl,'::~',cl,'/1')),ins('discard temporary receiver','4883c408')])],'类','函数','值')

 # A declaration may follow scalar setup. Require an outer statement boundary,
 # the exact returned name, a single final return, and a named local object.
 proc('查找外层返回对象',[setv('返回扫描',a),setv('返回层',1),
  loop(Not(lt(scan,last)),
   If(And(And(eq(level,1),exact(word60,cl)),And(anyof(item('Token',minus(scan,1)),['{',';','}']),And(exact(item('Token',plus(scan,1)),token(1)),anyof(item('Token',plus(scan,2)),['(',';','='])))),[setv('直构词号',scan)]),
   If(eq(word60,'{'),[inc('返回层')]),If(eq(word60,'}'),[inc('返回层',-1)]),inc('返回扫描'))],'类','值')
