"""Build the Scratch procedures for scoped enums and basic class layout/dispatch."""
def install_classes(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');me=arg('方法');cur=V('当前类');cursor=V('成员序号');mi=V('成员索引');mtype=V('成员类型')
 def nth(n):return item('Token',plus(idx,n))
 def key(owner,name):return cat(owner,'::',name)
 def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def field(n):return item(n,mi)
 def imm(h,val):return [C('小端32',val),ins('field offset',disp(h))]
 proc('枚举声明',[adv,setv('限定枚举',0),If(isT('class'),[setv('限定枚举',1)]),If(isT('class'),[adv]),If(isT('{'),[add('枚举名',cat('#anonymous',idx))],[add('枚举名',t),adv]),If(isT(':'),[adv,If(isT('signed'),[adv]),If(anyof(t,['int','char']),[adv],[fail('枚举底层类型不支持')])]),take('{'),setv('枚举值',0),loop(isT('}'),setv('短枚举名',t),add('枚举项',key(item('枚举名'),t)),adv,If(isT('='),[adv,If(eq(char(t),"'"),[C('普通字符码'),setv('枚举值',V('字符码'))],[If(Not(one(char(t),digit)),[fail('枚举初值需为整数')]),setv('枚举值',t)]),adv]),If(eq(V('限定枚举'),0),[add('常量名',V('短枚举名')),add('常量值',V('枚举值'))]),add('枚举数',V('枚举值')),inc('枚举值'),If(Not(isT('}')),[take(',')])),*eat('}',';')])
 proc('限定值',[If(isT('std'),[*eat('std','::'),*choose(anyof(t,['sin','cos','sqrt','tan']),[C('数学函数',t)],isT('nullopt'),[adv,*E('xor eax, eax','push rax'),setv('结果类型','none')],isT('getline'),[fresh,C('读整行',label)],isT('stoi'),[fresh,If(eq(at(3),','),[C('解析数',label)],[C('十进制取整',label)])],isT('to_string'),[fresh,C('整数文本',label)],[C('内建函数',t)])],[setv('枚举索引',index('枚举项',key(t,nth(2)))),If(eq(V('枚举索引'),0),[fail('枚举成员不存在')]),C('立即数',item('枚举数',V('枚举索引'))),*E('push rax'),inc('游标',3),setv('结果类型','int')])])
 proc('跳过配对',[take(a),setv('括号层',1),loop(eq(V('括号层'),0),If(isT('<EOF>'),[fail('括号未闭合')]),If(isT(a),[inc('括号层')]),If(isT(b),[inc('括号层',-1)]),adv)],'值','操作')
 proc('声明类',[If(gt(index('类名',cl),0),[fail('重复的类')]),add('类名',cl),adv,take('{'),setv('类字节',0),setv('方法开始',plus(size('成员名'),1)),loop(isT('}'),*choose(isT('~'),[adv,take(cl),add('成员名',cat(cl,'::~',cl)),add('方法类型','void'),add('方法位置',idx),C('跳过配对','(',')'),C('跳过配对','{','}')],isT('enum'),[C('枚举声明')],And(isT('const'),And(eq(nextT,'double'),eq(nth(2),'&'))),[inc('游标',3),add('方法类型','dref_ro'),C('方法签名',cl)],And(isT('double'),eq(nextT,'&')),[inc('游标',2),add('方法类型','dref_rw'),C('方法签名',cl)],And(isT('const'),And(eq(nextT,'int'),eq(nth(2),'&'))),[inc('游标',3),add('方法类型','iref_ro'),C('方法签名',cl)],And(isT('int'),eq(nextT,'&')),[inc('游标',2),add('方法类型','iref_rw'),C('方法签名',cl)],isT('const'),[C('全局整常量')],isT('['),eat('[','[','nodiscard',']',']'),isT('static'),[adv,C('全局整常量')],And(isT(cl),And(eq(nextT,'&'),And(eq(nth(2),'operator'),anyof(nth(3),['+=','-=','*='])))),[inc('游标',2),add('方法类型','self_ref'),C('方法签名',cl)],And(isT(cl),And(eq(nextT,'&'),And(eq(nth(2),'operator'),And(eq(nth(3),'='),And(Not(eq(nth(9),'=')),Not(eq(nth(10),'='))))))),[inc('游标',2),add('方法类型','self_ref'),C('方法签名',cl)],And(isT(cl),Or(eq(nextT,'&'),And(eq(nextT,'('),And(eq(nth(2),'const'),And(eq(nth(3),cl),And(eq(nth(4),'&'),Or(eq(nth(6),'='),eq(nth(7),'=')))))))),[loop(Or(And(isT('='),eq(nextT,'default')),isT('<EOF>')),adv),*eat('=','default',';')],And(isT('std'),Or(eq(nth(2),'string'),And(eq(nth(2),'vector'),eq(nth(4),'std')))),[C('标准返回类型'),add('方法类型',V('标准类型')),C('方法签名',cl)],isT('std'),[C('标准类项',cl)],anyof(t,['private','public','protected']),[adv,take(':')],Or(eq(nextT,'operator'),Or(eq(nextT,'('),eq(nth(2),'('))),[C('记录方法',cl)], [C('记录成员',cl)])),*eat('}',';'),add('类大小',V('类字节')),C('生成方法组',cl,idx)],'类')
 proc('记录成员',[If(And(anyof(t,['int','double']),eq(nextT,'*')),[C('整数指针字段',cl)],[C('标量字段',cl)])],'类')
 # Pointers occupy two consecutive 32-bit words. The existing instance clear
 # zeros both halves, while later fields start beyond the high word.
 proc('整数指针字段',[If(isT('double'),[add('成员类型表','dptr')],[add('成员类型表','ptr')]),adv,take('*'),If(Not(one(char(t),letter)),[fail('E571 需要指针字段名')]),
  add('成员键',key(cl,t)),add('成员归属',cl),add('成员变量',t),adv,
  add('成员总数',1),add('成员宽度',1),add('成员维数',0),add('成员偏移',V('类字节')),inc('类字节',8),add('成员默认值',0),
  If(isT('='),[adv,If(anyof(t,['nullptr','0']),[adv],[fail('E571 指针字段仅支持空初值')])]),
  If(Not(isT(';')),[fail('E571 指针字段需单独声明')]),take(';')],'类')
 proc('标量字段',[If(Not(Or(anyof(t,['bool','char','int','double']),gt(index('枚举名',t),0))),[fail(cat('不支持的类字段类型 ',t))]),setv('基础字段',t),adv,C('单字段',cl),loop(Not(isT(',')),adv,C('单字段',cl)),take(';')],'类')
 proc('单字段',[add('成员类型表',V('基础字段')),add('成员键',key(cl,t)),add('成员归属',cl),add('成员变量',t),adv,C('维度',0),add('成员总数',count),add('成员宽度',width),add('成员维数',rank),add('成员偏移',V('类字节')),If(eq(V('基础字段'),'double'),[If(isT('='),[fail('E651 double 字段需在构造函数或方法中赋值')]),inc('类字节',mul(8,count))],[inc('类字节',mul(4,count))]),If(isT('='),[adv,If(Not(one(char(t),digit)),[fail('字段默认值需为十进制数')]),add('成员默认值',t),adv],[add('成员默认值',0)])],'类')
 proc('记录方法',[If(eq(nextT,'('),[If(And(isT(cl),Or(And(eq(nth(2),'const'),eq(nth(3),cl)),And(eq(nth(2),cl),eq(nth(3),'&&')))),[add('同名方法',key(cl,cl))]),add('方法类型','void')],[add('方法类型',t),adv]),C('方法签名',cl)],'类')
 proc('方法签名',[If(isT('operator'),[If(eq(nextT,'('),[add('成员名',key(cl,'operator()')),add('同名方法',key(cl,'operator()')),*eat('operator','(',')')],[
  If(anyof(nextT,['+','-','*','+=','-=','*=']),[add('成员名',key(cl,cat('operator',nextT))),add('同名方法',key(cl,cat('operator',nextT))),inc('游标',2)],[If(eq(nextT,'='),[add('成员名',key(cl,'operator=')),add('同名方法',key(cl,'operator=')),*eat('operator','=')],[add('成员名',key(cl,'operator[]')),add('同名方法',key(cl,'operator[]')),*eat('operator','[',']')])])])],
  [If(gt(index('成员名',key(cl,t)),0),[add('同名方法',key(cl,t))]),add('成员名',key(cl,t)),adv]),add('方法声明号',size('成员名')),add('方法声明位置',idx),add('方法位置',idx),If(And(gt(index('类名',item('方法类型')),0),Not(has(item('成员名'),'::operator'))),[C('登记返回方法',size('成员名'),cl)],[C('跳过配对','(',')')]),If(isT('const'),[add('只读方法号',size('成员名')),adv]),If(And(isT(':'),gt(index('记录名',cl),0)),[C('扫描成员初值',cl,0)]),If(isT(';'),[adv,replace('方法位置',size('方法位置'),0)],[C('跳过配对','{','}')])],'类')
 proc('生成方法组',[If(And(eq(V('模式'),'single'),gt(index('类名',cl),0)),[C('预读方法组',cl)]),setv('方法序号',V('方法开始')),loop(gt(V('方法序号'),size('成员名')),If(gt(item('方法位置',V('方法序号')),0),[setv('游标',item('方法位置',V('方法序号'))),If(eq(V('COFF开关'),1),[add('内联方法名',item('成员名',V('方法序号')))]),C('生成单方法',cl,item('成员名',V('方法序号')),item('方法类型',V('方法序号')))]),inc('方法序号')),setv('游标',a)],'类','值')
 proc('方法体',[setv('声明函数',me),setv('当前类',cl),C('进作用域'),setv('占用',8),setv('参数数',1),add(sym,'@this'),add('偏移',8),If(gt(index('记录名',cl),0),[add('类型',cat('rptr:',cl))],[add('类型',cl)]),add('维数',0),add('列宽',1),add('行数',1),add('引用',1),take('('),If(anyof(me,[cat(cl,'::',cl,'#copy'),cat(cl,'::',cl,'#move'),cat(cl,'::operator#copy='),cat(cl,'::operator#move='),cat(cl,'::operator#copy+='),cat(cl,'::operator#copy+'),cat(cl,'::operator#copy-'),cat(cl,'::operator#copy==')]),[C('构造引用参数',cl)],[If(gt(index('重载方法符号',me),0),[clear('本次缺省'),setv('含缺省',0),If(Not(isT(')')),[C('普通函数参数'),loop(Not(isT(',')),adv,C('普通函数参数'))])],[If(Not(isT(')')),[C('形参'),C('默认参数',me),loop(Not(isT(',')),adv,C('形参'),C('默认参数',me))])])]),take(')'),setv('只读自身',0),If(isT('const'),[adv,If(gt(index('类名',cl),0),[setv('只读自身',1)])]),If(And(isT(':'),eq(index('记录名',cl),0)),[adv,loop(isT('{'),adv,*eat('{','}'),If(isT(','),[adv]))]),C('登记数值形参',me),C('函数体',me,typ),C('出作用域'),setv('当前类',''),setv('只读自身',0)],'类','方法','类型名')
 proc('绑定成员',[setv('成员序号',1),repeat(size('成员键'),If(eq(cl,item('成员归属',cursor)),[C('查名字',item('成员变量',cursor)),If(eq(slot,0),[add(sym,item('成员变量',cursor)),add('偏移',item('成员偏移',cursor)),add('维数',item('成员维数',cursor)),add('列宽',item('成员宽度',cursor)),add('类型',item('成员类型表',cursor)),add('行数',math('divide')(item('成员总数',cursor),item('成员宽度',cursor))),add('引用',9),If(eq(V('只读自身'),1),[add('只读槽',size(sym))])])]),inc('成员序号'))],'类')
 proc('成员帧',[ins('this -> r11','4c8b5df8'),C('小端32',item('偏移',a)),*choose(
  eq(b,'reference'),[ins('address of pointer field',disp('498d83')),ins('load pointer field','488b00')],
  eq(b,'wide'),[ins('save pointer value','50'),ins('address of pointer destination',disp('498d83')),ins('store pointer field','505958488901')],
  *[x for mode,h in [('load','418b83'),('store','418983'),('inc','41ff83'),('dec','41ff8b'),('address','498d83'),('input','498d93')] for x in (eq(b,mode),[ins(cat('this.',item(sym,a),' ',b),disp(h))])],[fail('未知字段操作')])],'操作','值')
 proc('局部类',[C('局部实例',cl,idx)],'类')
 proc('清空类实例',[ins('save instance base','4989c3'),C('立即数',math('divide')(item('类大小',index('类名',cl)),4)),ins('clear instance','89c131c085c974074189448bfce2f9'),setv('成员序号',1),repeat(size('成员键'),If(eq(cl,item('成员归属',cursor)),[C('立即数',item('成员默认值',cursor)),*imm('418983',item('成员偏移',cursor))]),inc('成员序号'))],'类')
 proc('局部实例',[adv,C('绑定',cl,0),If(eq(a,V('直构词号')),[C('返回区地址'),setv('直构槽',size(sym)),replace('引用',size(sym),1)],[C('分配区',item('类大小',index('类名',cl)))]),access('wide',size(sym)),
  If(And(isT('='),And(eq(nth(2),'('),gt(index('类工厂',nextT),0))),[adv,access('reference',size(sym)),C('工厂调用',cl,t)],
   [C('清空类实例',cl),If(isT('='),[If(And(eq(nth(2),'.'),eq(nth(4),'(')),[adv,C('成员返回初始化',cl,size(sym))],[C('类初始化式',cl)])],[If(gt(index('成员名',key(cl,cl)),0),[access('reference',size(sym)),*E('push rax'),If(isT('('),[C('方法实参',key(cl,cl))],[C('无参构造',key(cl,cl))]),*E('pop rax')])])])],'类','值')
 proc('方法实参',[If(gt(index('重载名',me),0),[C('重载方法调用',me,1)],[C('原方法实参',me)])],'方法')
 proc('原方法实参',[If(gt(index('类名',item('方法类型',index('成员名',me))),0),[fail('E652 返回类的成员方法需要同类初始化位置')]),add('调用名',me),
  add('实参数量',1),take('('),If(Not(isT(')')),[C('实参'),loop(Not(isT(',')),adv,C('实参'))]),take(')'),C('补默认值',me),
  setv('结果类型',item('方法类型',index('成员名',me))),
  If(gt(index('记录名',kind),0),[C('准备记录返回',kind)]),
  C('分支','call ','e8',cat('fn:',me,'/',item('实参数量'))),
  If(gt(index('记录名',kind),0),[ins('discard method result pointer','4883c408')]),
  *imm('4881c4',mul(8,item('实参数量'))),pop('实参数量'),pop('调用名'),
  If(eq(kind,'double'),[C('压入小数')],E('push rax')),
  If(And(eq(kind,'pairs'),isT('.')),[C('临时列表查询')])
 ],'方法')
 proc('隐式调用',[ins('push this','ff75f8'),C('限定分派',cur,t,V('只读自身'))])
 proc('分派',[adv,C('方法实参',key(cl,me))],'类','方法')
 proc('实例读取',[access('reference',a),*E('push rax'),*choose(isT('['),[C('下标方法',a)],isT('.'),[adv,C('读类成员',item('类型',a),plus(0,gt(index('只读槽',a),0)))],[setv('结果类型',item('类型',a))])],'值')
 proc('显式自身',[*eat('this','->'),ins('push this','ff75f8'),If(gt(index('记录名',cur),0),[C('成员读取',cur)],[C('读类成员',cur,V('只读自身'))])])
 proc('成员地址',[setv('成员索引',index('成员键',key(cl,t))),If(eq(mi,0),[fail('未知字段')]),adv,*imm('584805',field('成员偏移')),*E('push rax')],'类')
 proc('读类成员',[If(eq(nextT,'('),[C('限定分派',cl,t,a)],[C('成员地址',cl),C('读取字段值',mi)])],'类','值')
 ft=item('成员类型表',a)
 # The field address identifies the pointer slot, not the allocated array.
 # Keep its type in a procedure argument while compiling nested index expressions.
 proc('指针字段寻址',[ins('read pointer field','58488b0050'),take('['),C('表达式'),
  If(Not(eq(kind,'int')),[fail('E731 指针字段需要 int 下标')]),take(']'),
  If(eq(ft,'dptr'),[ins('double pointer index','5958488d04c850')],[C('指针偏移','ptr','+')])],'值')
 proc('读取字段值',[If(And(anyof(ft,['ptr','dptr']),isT('[')),[C('指针字段寻址',a),
  If(eq(ft,'dptr'),[ins('load heap double','58f20f1000'),C('压入小数')],[ins('read field','588b0050'),setv('结果类型','int')])],
  [C('读取普通字段',a)])],'值')
 proc('读取普通字段',[If(gt(item('成员维数',a),0),[C('数组字段偏移',a)]),
  *choose(eq(ft,'double'),[*E('pop rax'),ins('load double field','f20f1000'),C('压入小数')],
   anyof(ft,['ptr','dptr']),[ins('read pointer field','58488b0050'),setv('目标限定',0)],[ins('read field','588b0050')]),setv('结果类型',ft)],'值')
 proc('实例写入',[access('reference',a),*E('push rax'),adv,*choose(anyof(t,['+=','-=','*=']),[C('复合类运算',item('类型',a),t)],isT('='),[If(And(eq(nth(2),'('),gt(index('类工厂',nextT),0)),[adv,C('工厂赋值',item('类型',a),t)],[C('复制调用',item('类型',a),key(item('类型',a),'operator='),0),*E('pop rax')])],isT('['),[C('下标方法',a),C('方法语句收尾')],[C('点成员写入',a)])],'值')
 proc('点成员写入',[take('.'),If(eq(nextT,'('),[C('限定分派',item('类型',a),t,plus(0,gt(index('只读槽',a),0))),C('方法语句收尾')],[C('检查写入',a),C('成员地址',item('类型',a)),C('写类字段',mi)])],'值')
 proc('写类字段',[If(gt(item('成员维数',a),0),[C('数组字段偏移',a)]),*choose(And(anyof(ft,['ptr','dptr']),isT('[')),[C('指针字段寻址',a),If(eq(ft,'dptr'),[C('写小数元素',t)],[C('写元素',t)])],eq(ft,'double'),[C('写小数元素',t)],eq(ft,'dptr'),[take('='),C('指针右值',ft),If(Not(eq(kind,'dptr')),[fail('E572 需要 double 指针')]),ins('write double pointer','5859488901')],eq(ft,'ptr'),[take('='),C('表达式'),If(Not(eq(kind,'ptr')),[fail('E572 需要 int 指针')]),If(eq(V('目标限定'),1),[fail('E503 指针字段丢失 const 限定')]),ins('write pointer through object','5859488901')],[C('写元素',t)])],'值')
 proc('自身赋值',[If(gt(index('记录名',cur),0),[C('记录写',1,cur)],[*eat('this','->'),ins('push this','ff75f8'),If(eq(nextT,'('),[C('限定分派',cur,t,V('只读自身')),C('方法语句收尾')],[If(eq(V('只读自身'),1),[fail('E501 const 方法不能修改字段')]),C('成员地址',cur),C('写类字段',mi)])])])

 # Read std::array dimensions from the innermost type out, then bind the field using normal array indexing.
 proc('标准类项',[*eat('std','::'),*choose(isT('optional'),[adv,take('<'),add('方法类型',cat('maybe:',t)),adv,take('>'),C('方法签名',cl)],isT('array'),[C('数组字段',cl)],isT('vector'),[*eat('vector','<'),If(Not(eq(item('字段数',index('记录名',t)),2)),[fail('需要双整数字段记录')]),add('成员类型表',cat('seq:',t)),adv,take('>'),C('容器字段',cl,4,0,1)],[fail('不支持的标准类成员')])],'类')
 proc('模板长度',[If(gt(constid(t),0),[setv('模板数',item('常量值',constid(t)))],[setv('模板数',t)]),If(Not(And(one(char(V('模板数')),digit),gt(V('模板数'),0))),[fail('非法数组长度')]),adv])
 proc('数组字段',[*eat('array','<'),setv('层数',1),If(isT('std'),[*eat('std','::','array','<'),setv('层数',2)]),add('成员类型表',t),adv,take(','),C('模板长度'),setv('内宽',V('模板数')),take('>'),If(eq(V('层数'),2),[take(','),C('模板长度'),take('>')],[setv('模板数',1)]),C('容器字段',cl,mul(V('模板数'),V('内宽')),V('层数'),V('内宽'))],'类')
 proc('容器字段',[add('成员键',key(cl,t)),add('成员归属',cl),add('成员变量',t),adv,add('成员总数',a),add('成员宽度',arg('宽')),add('成员维数',arg('维')),add('成员偏移',V('类字节')),If(eq(item('成员类型表'),'double'),[inc('类字节',mul(8,a))],[inc('类字节',mul(4,a))]),add('成员默认值',0),take(';')],'类','值','维','宽')
 proc('记录外置方法',[If(eq(index('成员名',me),0),[fail('E890 未声明的记录方法')]),
  If(Not(eq(item('方法类型',index('成员名',me)),typ)),[fail('E891 方法返回类型不符')]),
  inc('游标',4),C('方法体',cl,me,typ)],'类','方法','类型名')
 proc('类外定义',[setv('类外返回',t),If(eq(nextT,'::'),[setv('类外返回','void')]),If(isT('std'),[*eat('std','::','optional','<'),adv,take('>')],[If(Not(eq(nextT,'::')),[adv])]),C('定义分派',t,nth(2))])
 proc('定义分派',[inc('游标',3),If(eq(me,'operator'),[If(isT('('),[*eat('(',')'),C('查找方法定义',cl,'operator()')],[If(anyof(t,['+','-','*','+=','-=','*=']),[C('类外加减',cl,t)],[If(isT('='),[adv,C('查找方法定义',cl,'operator=')],[*eat('[',']'),C('查找方法定义',cl,'operator[]')])])])],[C('查找方法定义',cl,me)])],'类','方法')
 proc('查找方法定义',[setv('签名号',index('成员名',key(cl,me))),If(eq(V('签名号'),0),[fail('方法缺少声明')]),If(gt(index('重载名',key(cl,me)),0),[C('类外重载',cl,key(cl,me),idx)],[C('方法体',cl,key(cl,me),item('方法类型',V('签名号')))])],'类','方法')

 proc('默认参数',[If(isT('='),[adv,If(Not(one(char(t),digit)),[fail('默认值需为整数')]),add('默认键',cat(me,'/',num)),add('默认值',t),adv])],'方法')
 proc('补默认值',[loop(eq(index('默认键',cat(me,'/',plus(1,item('实参数量')))),0),If(eq(item('构造形参类型',index('构造形参键',cat(me,'/',plus(1,item('实参数量'))))),'double'),[C('浮点常量',item('默认值',index('默认键',cat(me,'/',plus(1,item('实参数量'))))))],[C('立即数',item('默认值',index('默认键',cat(me,'/',plus(1,item('实参数量')))))),*E('push rax')]),replace('实参数量',size('实参数量'),plus(1,item('实参数量'))))],'方法')
 proc('无参构造',[If(gt(index('重载名',me),0),[C('重载方法调用',me,0)],[C('原无参构造',me)])],'方法')
 proc('原无参构造',[add('实参数量',1),C('补默认值',me),C('分支','call ','e8',cat('fn:',me,'/',item('实参数量'))),*imm('4881c4',mul(8,item('实参数量'))),pop('实参数量'),*E('push rax')],'方法')

 from methods54 import install_methods
 install_methods(env)

 from receiver55 import install_receiver
 install_receiver(env)

 proc('类外加减',[adv,C('查找方法定义',cl,cat('operator',a))],'类','值')

 # The caller supplies the result address underneath the receiver, matching
 # the class return ABI. Bind the receiver before parsing the remaining tokens.
 proc('成员返回初始化',[C('查名字',t),If(Or(eq(slot,a),Not(exact(item('类型',slot),cl))),[fail('E652 需要已构造的同类接收对象')]),
  C('构造成员结果',cl,a,slot,key(cl,nth(2)))],'类','值')
 owner=arg('接收槽');methodID=index('成员名',me)
 proc('登记返回方法',[add('对象返回方法号',a),setv('返回方法签名',''),take('('),
  If(Not(isT(')')),[C('返回方法参数',cl),loop(Not(isT(',')),adv,C('返回方法参数',cl))]),take(')'),add('对象返回签名',V('返回方法签名'))],'值','类')
 proc('返回方法参数',[If(And(isT('const'),eq(nextT,cl)),[adv,adv,take('&'),append('返回方法签名','v')],
  [If(isT('const'),[adv]),If(Not(anyof(t,['int','char','double','bool'])),[fail('E652 需要标量或同类 const 引用')]),C('数值编码',t),append('返回方法签名',V('类型码')),adv]),
  If(one(char(t),letter),[adv]),If(Not(anyof(t,[',',')'])),[fail('E652 对象返回形参不支持')])],'类')
 methodSig=item('对象返回签名',index('对象返回方法号',methodID))
 proc('构造成员结果',[
  If(Or(Not(exact(item('方法类型',methodID),cl)),gt(index('重载名',me),0)),[fail('E652 需要返回同类对象的非重载成员方法')]),
  If(And(gt(index('只读槽',owner),0),eq(index('只读方法号',methodID),0)),[fail('E551 const 对象不可调用可写方法')]),
  inc('游标',3),take('('),access('reference',a),*E('push rax'),access('reference',owner),*E('push rax'),
  add('调用名',me),add('调用类型串',''),add('实参数量',0),
  If(Not(isT(')')),[C('数值一参'),loop(Not(isT(',')),adv,C('数值一参'))]),
  If(Not(eq(length(methodSig),item('实参数量'))),[fail('E661 返回对象方法实参个数不匹配')]),
  setv('对象参数位',1),repeat(length(methodSig),C('检查对象参数',char(methodSig,V('对象参数位')),char(item('调用类型串'),V('对象参数位'))),inc('对象参数位')),
  take(')'),If(ok,[C('转换栈参数',methodSig),C('分支','call ','e8',cat('fn:',me,'/',plus(1,item('实参数量')))),*imm('4881c4',mul(8,plus(2,item('实参数量'))))]),
  pop('调用名'),pop('实参数量'),pop('调用类型串')],'类','值','接收槽','方法')
 proc('数组字段偏移',[If(Not(isT('[')),[fail('E662 数组字段需要下标')]),C('字段整型下标'),
  If(eq(item('成员维数',a),2),[C('立即数',item('成员宽度',a)),*E('push rax'),C('二元运算','*'),C('字段整型下标'),C('二元运算','+')]),
  If(isT('['),[fail('E662 数组字段下标过多')]),
  *E('pop rcx','pop rax'),ins('sign extend subscript','4863c9'),
  If(eq(ft,'double'),[ins('lea rax,[rax+rcx*8]','488d04c8')],[ins('lea rax,[rax+rcx*4]','488d0488')]),*E('push rax')],'值')
 proc('字段整型下标',[take('['),C('表达式'),If(Not(anyof(kind,['int','char','bool'])),[fail('E662 类数组字段下标需要整数')]),take(']')])
 proc('检查对象参数',[If(Not(Or(And(eq(a,'v'),eq(b,'v')),And(anyof(a,['i','b','d','c']),anyof(b,['i','b','d','c'])))),[fail('E661 返回对象方法实参类型不匹配')])],'值','操作')
 proc('对象括号',[access('reference',a),*E('push rax'),adv,add('接收限定',plus(0,gt(index('只读槽',a),0))),C('重载方法调用',cat(item('类型',a),'::operator()'),1),pop('接收限定')],'值')
