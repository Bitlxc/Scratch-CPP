"""SB3 value records: an inline table of fields plus independent text buffers."""
def install_records(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 rec=arg('记录');obj=arg('对象');numel=arg('个数');field=V('字段位');ix=V('记录项');fkey=V('成员号')
 def total(r):return item('字段数',index('记录名',r))
 def start(r):return item('字段起点',index('记录名',r))
 def field_at(r):return plus(start(r),field)
 def field_offset():return mul(8,plus(field,1))
 def imm(desc,h,val):return [C('小端32',val),ins(desc,disp(h))]
 def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 # Methods share class dispatch, but records have a leading count and 8-byte slots.
 proc('注册记录成员',[
  add('成员类型表',typ),add('成员键',cat(rec,'::',t)),add('成员归属',rec),add('成员变量',t),
  add('成员总数',1),add('成员宽度',1),add('成员维数',0),add('成员偏移',mul(8,plus(1,V('字段号')))),add('成员默认值',0)
 ],'记录','类型名')
 proc('记录静态声明',[If(Not(And(eq(V('COFF开关'),1),isT('int'))),[fail('E882 静态成员需要 COFF 模式和 int 类型')]),adv,
  If(Not(one(char(t),letter)),[fail('E883 需要静态成员名')]),If(gt(index('静态成员名',cat(rec,'::',t)),0),[fail('E884 重复静态成员')]),
  add('静态成员名',cat(rec,'::',t)),add('外部变量',cat(rec,'::',t)),add('全局类型','int'),adv,take(';')],'记录')
 proc('记录字段',[If(Not(one(char(t),letter)),[fail('需要字段名')]),If(gt(index('字段表',cat(rec,'.',t)),0),[fail('同名字段')]),C('注册记录成员',rec,typ),add('字段表',cat(rec,'.',t)),add('字段类型',typ),add('字段偏移',mul(8,V('字段号'))),inc('字段号'),adv,If(Or(has(typ,'vector:'),gt(index('记录名',typ),0)),[replace('可复制',size('记录名'),0)]),If(isT('='),[adv,If(And(eq(typ,'bool'),anyof(t,['true','false'])),[add('字段缺省',plus(0,isT('true')))], [If(Not(one(char(t),digit)),[fail('字段默认值需是十进制整数')]),add('字段缺省',t)]),adv],[add('字段缺省',0)])],'记录','类型名')
 # Allocate in the owning function frame. The containing record and each text field have unique storage.
 proc('新记录',[C('分配区',mul(8,plus(1,total(rec)))),ins('save record address','504989c3'),*imm('record size','49c703',total(rec)),setv('字段位',0),repeat(total(rec),If(eq(item('字段类型',field_at(rec)),'string'),[If(eq(V('COFF开关'),1),[ins('protect row and allocate empty text','4153b901000000'),*E('save and align stack','call malloc','restore stack'),ins('restore and verify','415b4885c0'),C('分支','jz ','0f84','containerFault')],[C('分配区',256)]),ins('empty text','c60000')],[C('立即数',item('字段缺省',field_at(rec)))]),If(eq(item('字段类型',field_at(rec)),'double'),[C('浮点常量',item('字段缺省',field_at(rec))),C('弹出小数'),*imm('default double','f2410f1183',field_offset())],[*imm('initialize field','498983',field_offset())]),inc('字段位'))],'记录')
 # Copy the zero-terminated text from rdx to rax. Preserve r10 and r11.
 # In COFF mode the record owns each string. RAX addresses its pointer slot;
 # copy before releasing the old buffer so even aliased assignments are safe.
 def crt88(name):return E('save and align stack','call '+name,'restore stack')
 owned88=eq(V('COFF开关'),1)
 proc('复制所持文本',[
  ins('save rows, slot and source','4152415350524889d1'),*crt88('strlen'),
  ins('reserve bytes including nul','48ffc0504889c1'),*crt88('malloc'),ins('check text allocation','4885c0'),C('分支','jz ','0f84','containerFault'),
  ins('copy count and source','4889c141585a'),*crt88('memmove'),
  ins('exchange owned buffer','5a488b0a488902'),*crt88('free'),ins('restore row pointers','415b415a')])
 proc('复制内容',[If(owned88,[C('复制所持文本')],[C('复制定长内容',q)])],'编号')
 proc('释放记录文本',[setv('释放字段序号',0),repeat(total(rec),
  If(eq(item('字段类型',plus(start(rec),V('释放字段序号'))),'string'),[
   ins('keep record address','50'),*imm('load owned field','488b88',mul(8,plus(1,V('释放字段序号')))),*crt88('free'),*E('pop rax')]),inc('释放字段序号'))],'记录')
 proc('清理局部文本',[If(gt(item('维数',obj),0),[
  setv('释放行号',0),repeat(mul(item('行数',obj),item('列宽',obj)),access('reference',obj),*imm('record array slot','488b80',mul(8,V('释放行号'))),C('释放记录文本',rec),inc('释放行号'))],
  [access('reference',obj),C('释放记录文本',rec)])],'对象','记录')
 proc('复制定长内容',[ins('text index','31c9'),mark('A'),ins('read text byte','448a040a'),ins('write text byte','44880408'),ins('end of string','4584c0'),jump('E','jz '),ins('next byte','ffc181f9ff000000'),jump('A','jnz '),ins('truncated text terminator','c6040800'),mark('E')],'编号')
 proc('复制记录',[ins('source r10, destination r11','415a415b'),setv('字段位',0),repeat(total(rec),If(eq(item('字段类型',field_at(rec)),'double'),[*imm('read double field','f2410f1082',field_offset()),*imm('copy double field','f2410f1183',field_offset())],[*imm('source field','498b92',field_offset()),If(eq(item('字段类型',field_at(rec)),'string'),[If(owned88,imm('owned field slot','498d83',field_offset()),imm('destination buffer','498b83',field_offset())),fresh,C('复制内容',label)],[*imm('copy value','498993',field_offset())])]),inc('字段位'))],'记录')
 proc('传值记录',[If(eq(item('可复制',index('记录名',rec)),0),[fail('暂不支持嵌套容器按值传参')]),C('新记录',rec),access('reference',obj),*E('push rax'),C('复制记录',rec),ins('new record','4c89d8'),access('wide',obj)],'对象','记录')
 # Two passes: skip the list during signature discovery, then index each expression
 # before emitting any of them. C++ evaluates these in field declaration order.
 initpos='构造初值位置'
 def initializer(r):return index('字段表',cat(r,'.',t))
 proc('扫描成员初值',[
  take(':'),C('扫描一项初值',rec,a),loop(Not(isT(',')),adv,C('扫描一项初值',rec,a))
 ],'记录','值')
 proc('扫描一项初值',[
  If(eq(a,1),[
   If(eq(initializer(rec),0),[fail('构造初值指向未知字段')],[
    If(gt(item(initpos,initializer(rec)),0),[fail('重复的成员初始化')]),
    replace(initpos,initializer(rec),plus(idx,1))
   ])
  ]),adv,If(isT('('),[C('跳过配对','(',')')],[C('跳过配对','{','}')])
 ],'记录','值')
 proc('构造成员',[
  clear(initpos),repeat(size('字段表'),add(initpos,0)),C('扫描成员初值',rec,1),C('顺序初始化',rec,idx)
 ],'记录')
 proc('顺序初始化',[
  setv('记录项',start(rec)),repeat(total(rec),
   If(gt(item(initpos,ix),0),[C('初始化成员值',ix,item(initpos,ix))]),inc('记录项')),
  setv('游标',a),clear(initpos)
 ],'记录','值')
 proc('初始化成员值',[
  setv('游标',a),If(isT('('),[C('求初值',')')],[C('求初值','}')]),
  If(eq(item('字段类型',obj),'string'),[
   If(Not(eq(kind,'string')),[fail('E885 字符串成员需要 string 初值')]),
   ins('source and this','5a4c8b5df8'),If(owned88,imm('member pointer slot','498d83',plus(8,item('字段偏移',obj))),imm('member text storage','498b83',plus(8,item('字段偏移',obj)))),fresh,C('复制内容',label)
  ],[If(eq(item('字段类型',obj),'double'),[
   C('标量转换','double'),C('弹出小数'),ins('load this','4c8b5df8'),*imm('initialize double member','f2410f1183',plus(8,item('字段偏移',obj)))
  ],[
   If(Not(anyof(item('字段类型',obj),['int','bool','char'])),[fail('构造列表仅支持数值字段')]),
   If(Not(anyof(kind,['int','char','bool','double'])),[fail('需要数值初值')]),C('标量转换','int'),
   ins('value and this','584c8b5df8'),*imm('initialize member','498983',plus(8,item('字段偏移',obj)))
  ])])
 ],'对象','值')
 proc('求初值',[adv,If(eq(t,a),[*E('xor eax, eax','push rax'),setv('结果类型','int')],[C('表达式')]),take(a)],'值')
 # Index numeric constructors by accepted arity (including this). Special
 # constructors have distinct source categories, even with one argument.
 def base(r):return cat(r,'::',r)
 def key(r,k):return cat(base(r),'#',k)
 def route(r,k):return index('构造匹配键',key(r,k))
 def target(r,k):return item('构造匹配名',route(r,k))
 def hasctor(r):return gt(index('构造归属',r),0)
 def arity():return item('实参数量')
 proc('登记构造',[
  add('构造归属',rec),C('记录方法',rec),C('索引构造',rec,idx)
 ],'记录')
 proc('索引构造',[
  setv('游标',item('方法位置')),take('('),
  *choose(And(isT('const'),And(eq(nextT,rec),eq(at(2),'&'))),[inc('游标',4),C('登记特殊构造',rec,'copy')],
   And(isT(rec),eq(nextT,'&&')),[inc('游标',3),C('登记特殊构造',rec,'move')],
   [setv('构造参数数',1),setv('构造必需数',1),
    clear('构造形参暂存'),loop(isT(')'),If(isT('std'),eat('std','::')),If(Not(anyof(t,['int','char','bool','double','string'])),[fail('构造参数需要数值或 string 类型')]),add('构造形参暂存',t),
     inc('游标',2),If(isT('='),[inc('游标',2)],[If(Not(eq(V('构造参数数'),V('构造必需数'))),[fail('默认参数必须位于末尾')]),inc('构造必需数')]),
     inc('构造参数数'),If(Not(isT(')')),[take(',')])),
    replace('成员名',size('成员名'),key(rec,V('构造参数数'))),
    setv('构造序号',2),repeat(size('构造形参暂存'),add('构造形参键',cat(item('成员名'),'/',V('构造序号'))),add('构造形参类型',item('构造形参暂存',minus(V('构造序号'),1))),inc('构造序号')),
    loop(gt(V('构造必需数'),V('构造参数数')),C('登记构造键',rec,V('构造必需数')),inc('构造必需数'))]),
  take(')'),setv('游标',a)
 ],'记录','值')
 proc('登记特殊构造',[replace('成员名',size('成员名'),key(rec,a)),C('登记构造键',rec,a)],'记录','值')
 proc('登记构造键',[
  If(gt(route(rec,a),0),[fail('构造重载参数个数冲突')]),add('构造匹配键',key(rec,a)),add('构造匹配名',item('成员名'))
 ],'记录','值')
 proc('构造引用参数',[
  If(isT('const'),[*eat('const',rec,'&')],[*eat(rec,'&&')]),C('绑定',rec,1),inc('参数数')
 ],'记录')
 # Arguments are already stacked. Promote in place after overload resolution.
 proc('构造参数转换',[
  setv('构造序号',arity()),loop(eq(V('构造序号'),1),
   setv('目标构造参数',item('构造形参类型',index('构造形参键',cat(a,'/',V('构造序号'))))),
   If(Not(eq(eq(V('目标构造参数'),'string'),eq(item('构造实参类型'),'string'))),[fail('E886 构造参数类型不匹配')]),
   If(eq(V('目标构造参数'),'double'),[
    If(Not(eq(item('构造实参类型'),'double')),[C('小端32',mul(8,minus(arity(),V('构造序号')))),ins('promote stacked int',disp('f20f2a8424')),ins('store promoted argument',disp('f20f118424'))])
   ],[If(eq(item('构造实参类型'),'double'),[fail('整型构造参数需要显式转换')])]),
   pop('构造实参类型'),inc('构造序号',-1))
 ],'值')
 proc('调用普通构造',[
  If(eq(route(rec,arity()),0),[fail('没有匹配的构造函数')],[C('构造参数转换',target(rec,arity())),C('调用构造入口',target(rec,arity()))])
 ],'记录')
 proc('调用构造入口',[
  C('补默认值',a),C('分支','call ','e8',cat('fn:',a,'/',arity())),*imm('discard constructor arguments','4881c4',mul(8,arity()))
 ],'值')
 proc('构造空对象',[add('实参数量',1),C('调用普通构造',rec),pop('实参数量')],'记录')
 proc('构造同型对象',[
  If(Not(eq(kind,rec)),[fail('构造源类型不符')]),
  *choose(And(eq(a,'move'),gt(route(rec,'move'),0)),[C('调用构造入口',key(rec,'move'))],
   gt(route(rec,'copy'),0),[C('调用构造入口',key(rec,'copy'))],
   gt(route(rec,'move'),0),[fail('声明移动构造后需要显式复制构造')],[C('复制记录',rec)])
 ],'记录','值')
 proc('构造首参数',[
  If(And(isT('std'),eq(at(2),'move')),[*eat('std','::','move','('),C('表达式'),take(')'),add('实参数量',2),C('构造同型对象',rec,'move'),pop('实参数量')],[
   C('表达式'),add('实参数量',2),If(eq(kind,rec),[C('构造同型对象',rec,'copy')],[
    If(Not(anyof(kind,['int','char','bool','double','string'])),[fail('构造参数需要数值')]),add('构造实参类型',kind),
    loop(Not(isT(',')),adv,C('表达式'),If(Not(anyof(kind,['int','char','bool','double','string'])),[fail('构造参数需要数值')]),add('构造实参类型',kind),replace('实参数量',size('实参数量'),plus(1,arity()))),C('调用普通构造',rec)]),pop('实参数量')])
 ],'记录')
 proc('构造局部记录',[
  *choose(Or(isT('('),And(isT('{'),hasctor(rec))),[If(isT('('),[C('直接构造',rec,')')],[C('直接构造',rec,'}')])],
   And(isT('='),Not(eq(nextT,'{'))),[adv,C('构造首参数',rec)],
   And(isT(';'),hasctor(rec)),[C('构造空对象',rec)],
   Or(isT('='),isT('{')),[If(isT('='),[adv]),C('记录右值',rec)],E('pop rax'))
 ],'记录')
 proc('直接构造',[adv,If(eq(t,a),[C('构造空对象',rec)],[C('构造首参数',rec)]),take(a)],'记录','值')
 proc('值声明',[If(eq(item('维数',obj),0),[C('新记录',rec),ins('store local pointer','488b0424'),access('wide',obj),C('构造局部记录',rec)],[If(Or(hasctor(rec),gt(index('成员名',cat(rec,'::~',rec)),0)),[fail('带构造或析构的结构体数组请使用 new[]')]),If(Or(gt(numel,64),gt(item('维数',obj),1)),[fail('仅支持一维结构体数组，最多64项')]),C('分配区',mul(8,numel)),access('wide',obj),setv('记录项',0),repeat(numel,C('新记录',rec),access('reference',obj),*imm('slot pointer','59488988',mul(ix,8)),inc('记录项')),If(isT('='),[adv]),If(isT('{'),[adv,setv('记录项',0),loop(isT('}'),If(Not(lt(ix,numel)),[fail('结构体数组初值过多')]),access('reference',obj),*imm('load slot','488b80',mul(ix,8)),*E('push rax'),C('记录右值',rec),inc('记录项'),If(Not(isT('}')),[take(',')])),take('}')])])],'对象','记录','个数')
 proc('记录右值',[If(isT('{'),[C('聚合值',rec)],[C('表达式'),If(Not(eq(kind,rec)),[fail('结构体赋值类型不符')])]),C('复制记录',rec)],'记录')
 # rptr:T is a borrowed or explicitly deleted contiguous array. Keep the record name
 # in the unused width slot; ordinary record arrays still use a table of pointers.
 def stride(r):return mul(8,plus(1,total(r)))
 def isptr(i):return has(item('类型',i),'rptr:')
 proc('绑定记录指针',[
  take('*'),C('绑定',cat('rptr:',rec),1),
  If(Or(gt(rank,0),eq(V('COFF开关'),1)),[fail('结构体指针仅支持单文件一维数组')]),
  replace('列宽',size(sym),rec),replace('行数',size(sym),0)
 ],'记录')
 # Pointer slots use the otherwise unused row count for the persistent RVA (0 for locals).
 proc('取记录地址',[
  adv,access('reference',obj),*E('push rax'),C('堆记录地址',obj),setv('结果类型',item('类型',obj))
 ],'对象')
 proc('更换记录指针',[
  adv,take('='),C('表达式'),
  If(Not(eq(kind,item('类型',obj))),[fail('结构体指针类型不匹配')]),
  *E('pop rax'),access('wide',obj),
  If(gt(item('行数',obj),0),[C('相对寻址','rebind static record pointer','488905',item('行数',obj))])
 ],'对象')
 proc('记录指针声明',[
  adv,C('绑定记录指针',rec),*eat('=','new'),
  If(Not(eq(t,rec)),[fail('new 的结构体类型不匹配')]),adv,take('['),
  If(eq(arg('持久'),1),[
   inc('持久字节',math('mod')(V('持久字节'),8)),
   If(gt(V('持久字节'),1016),[fail('静态指针空间不足')]),
   replace('行数',size(sym),plus(7168,V('持久字节'))),
   C('相对寻址','load static record pointer','488b05',plus(7168,V('持久字节'))),
   ins('test rax, rax','4885c0'),jump('Ready','jnz ')
  ]),
  C('表达式'),*eat(']',';'),
  If(Not(anyof(kind,['int','bool','char','size_t'])),[fail('结构体数组长度需要整数')]),
  C('分配记录数组',rec,q),
  If(eq(arg('持久'),1),[
   C('相对寻址','store static record pointer','488905',plus(7168,V('持久字节'))),inc('持久字节',8)
  ]),mark('Ready'),access('wide',size(sym))
 ],'记录','编号','持久')
 def dtor(r):return cat(r,'::~',r)
 def defined(k):return gt(index('成员名',k),0)
 # Only arrays with an explicit destructor need an element count before the base.
 proc('释放记录数组',[
  access('reference',obj),ins('null array','4885c0'),jump('FreeEnd','jz '),
  If(defined(dtor(rec)),[
   ins('read cookie','488b48f8'),mark('Destroy'),
   *imm('offset past element','4869d1',stride(rec)),ins('base plus offset','4801c2'),
   *imm('previous element','4881ea',stride(rec)),ins('save base, count and pass this','505152'),
   C('分支','call ','e8',cat('fn:',dtor(rec),'/1')),ins('restore loop and decrement','5a5958ffc9'),jump('Destroy','jnz '),
   ins('allocation base','4883e808')
  ]),*E('mov rcx, rax','save and align stack','call free','restore stack'),mark('FreeEnd'),adv,take(';')
 ],'对象','记录','编号')
 proc('分配记录数组',[
  ins('pop count and zero extend','5889c0'),ins('test count','85c0'),jump('Zero','jz '),
  ins('negative length','0f9cc184c9'),jump('Zero','jnz '),
  *imm('save count and scale allocation','504869c8',stride(rec)),If(defined(dtor(rec)),[ins('reserve cookie','4883c108')]),
  *E('save and align stack','call malloc','restore stack','pop rcx'),
  ins('test allocation','4885c0'),jump('Done','jz '),If(defined(dtor(rec)),[ins('store count, skip cookie','4889084883c008')]),ins('init cursor','4989c3'),mark('Loop'),
  *imm('field count','49c703',total(rec)),setv('字段位',0),
  repeat(total(rec),
   If(eq(item('字段类型',field_at(rec)),'double'),[
    C('浮点常量',item('字段缺省',field_at(rec))),C('弹出小数'),*imm('store default double','f2410f1183',field_offset())
   ],[
    If(Not(anyof(item('字段类型',field_at(rec)),['int','bool','char'])),[fail('堆结构体仅支持 int/bool/char/double 字段')]),
    *imm('field initializer','ba',item('字段缺省',field_at(rec))),*imm('store field','498993',field_offset())
   ]),inc('字段位')),
  If(hasctor(rec),[
   ins('save base, count, cursor and pass this','505141534153'),C('构造空对象',rec),
   ins('restore cursor, count and base','415b5958')
  ]),
  *imm('advance record cursor','4981c3',stride(rec)),ins('count down','ffc9'),jump('Loop','jnz '),jump('Done'),
  mark('Zero'),*E('xor eax, eax'),mark('Done')
 ],'记录','编号')
 proc('堆记录地址',[
  take('['),C('表达式'),take(']'),
  *imm('scale record index','594869c9',stride(item('列宽',obj))),ins('record address','584801c850')
 ],'对象')
 proc('定位记录',[access('reference',obj),*E('push rax'),If(isptr(obj),[If(Not(isT('->')),[C('堆记录地址',obj)])],[If(gt(item('维数',obj),0),[take('['),C('表达式'),take(']'),ins('lookup record','5958488b04c850')])])],'对象')
 proc('数组记录读',[C('定位记录',obj),setv('结果类型',rec),If(And(isptr(obj),isT('->')),[adv,C('成员读取',rec)]),loop(Not(anyof(t,['.','['])),If(isT('['),[C('对象索引',kind)],[adv,C('成员读取',kind)]))],'对象','记录')
 proc('记录写',[adv,C('定位记录',obj),If(And(anyof(t,['.','->']),eq(at(2),'(')),[adv,C('分派',rec,t),*E('pop rax')],[If(And(isptr(obj),isT('->')),[C('写入记录字段',rec)],[C('写记录地址',rec)])])],'对象','记录')
 # Member operators accept a destination address already on the evaluation stack.
 # Use separate keys for assignment and construction, including the source category.
 def opkey(r,k):return cat(r,'::operator#',k)
 def hasop(r,k):return gt(index('成员名',opkey(r,k)),0)
 # Return records into caller-owned frame storage. The hidden pointer is pushed
 # last, at [rbp+16], so the user parameters move up by one slot.
 proc('准备记录返回',[
  If(Or(eq(V('COFF开关'),1),gt(index('成员名',cat(rec,'::~',rec)),0)),[fail('按值返回仅支持单文件无析构的数值结构体')]),
  setv('字段位',0),repeat(total(rec),If(Not(anyof(item('字段类型',field_at(rec)),['int','bool','char','double'])),[fail('按值返回需要数值字段')]),inc('字段位')),
  # Locals grow down from rbp, result slots grow up from the bottom of the frame.
  C('小端32',minus(V('临时返回字节'),2048)),ins('temporary record slot',disp('488d85')),
  inc('临时返回字节',stride(rec)),If(gt(V('临时返回字节'),V('返回区峰值')),[setv('返回区峰值',V('临时返回字节'))]),
  ins('hidden result address','504989c3'),*imm('result field count','49c703',total(rec))
 ],'记录')
 proc('写回记录',[
  If(Not(eq(kind,rec)),[fail('返回结构体类型不匹配')]),
  ins('destination and source','ff751050'),C('复制记录',rec),ins('result address','4c89d8')
 ],'记录')
 proc('登记二元成员',[
  adv,take('operator'),
  If(Not(Or(And(eq(a,rec),anyof(t,['+','-','*','/'])),And(eq(a,'bool'),isT('==')))),[fail('二元运算符的返回类型不匹配')]),
  If(hasop(rec,cat('copy',t)),[fail('重复的结构体运算符')]),
  add('成员名',opkey(rec,cat('copy',t))),add('方法类型',a),C('二元参数签名',rec,t),If(Not(one(char(t),letter)),[fail('运算符需要具名参数')]),adv,take(')'),
  If(isT('const'),[adv]),C('跳过配对','{','}')
 ],'记录','值')
 proc('二元参数签名',[adv,add('方法位置',idx),take('('),If(anyof(b,['*','/']),[take('double')],eat('const',rec,'&'))],'记录','操作')
 proc('二元记录运算',[
  If(anyof(b,['*','/']),[
   If(Not(anyof(kind,['int','char','bool','double'])),[fail('向量乘除需要数值标量')]),C('标量转换','double')
  ],[If(Not(eq(kind,rec)),[fail('二元运算需要同类型结构体')])]),
  If(Not(And(anyof(b,['+','-','==','*','/']),hasop(rec,cat('copy',b)))),[fail('缺少匹配的结构体二元运算符')]),
  If(Not(eq(b,'==')),[C('准备记录返回',rec)]),
  C('分支','call ','e8',cat('fn:',opkey(rec,cat('copy',b)),'/2')),
  If(eq(b,'=='),[ins('discard comparison operands','4883c410'),setv('结果类型','bool')],[ins('discard operands and result slot','4883c418'),setv('结果类型',rec)]),*E('push rax')
 ],'记录','操作')
 proc('登记记录运算符',[
  take(rec),*eat('&','operator'),
  If(Not(anyof(t,['=','+='])),[fail('结构体运算符仅支持 = 或 +=')]),
  C('运算符签名',rec,t)
 ],'记录')
 proc('运算符签名',[
  adv,add('方法位置',idx),take('('),
  *choose(isT('const'),[*eat('const',rec,'&'),C('运算符名称',rec,cat('copy',b))],
   And(eq(b,'='),isT(rec)),[*eat(rec,'&&'),C('运算符名称',rec,'move=')],
   And(eq(b,'+='),isT('int')),[adv,C('运算符名称',rec,'int+=')],
   [fail('不支持的结构体运算符参数')]),
  If(Not(one(char(t),letter)),[fail('运算符需要具名参数')]),adv,take(')'),C('跳过配对','{','}')
 ],'记录','操作')
 proc('运算符名称',[
  If(hasop(rec,a),[fail('重复的结构体运算符')]),add('成员名',opkey(rec,a)),add('方法类型',cat('rptr:',rec))
 ],'记录','值')
 proc('调用记录运算符',[
  C('分支','call ','e8',cat('fn:',opkey(rec,a),'/2')),ins('discard operator arguments','4883c410')
 ],'记录','值')
 proc('记录赋值语句',[
  If(Not(anyof(t,['=','+='])),[fail('需要结构体赋值运算符')]),adv,
  *choose(And(eq(b,'='),isT('{')),[If(Or(hasop(rec,'copy='),hasop(rec,'move=')),[fail('自定义赋值需要同型对象')],[C('记录右值',rec)])],
   And(eq(b,'='),And(isT('std'),eq(at(2),'move'))),[*eat('std','::','move','('),C('表达式'),take(')'),C('选择记录赋值',rec,1)],
   eq(b,'='),[C('表达式'),C('选择记录赋值',rec,0)],
   [C('表达式'),*choose(And(eq(kind,rec),hasop(rec,'copy+=')),[C('调用记录运算符',rec,'copy+=')],
    And(anyof(kind,['int','char','bool']),hasop(rec,'int+=')),[C('调用记录运算符',rec,'int+=')],
    [fail('没有匹配的 operator+=')])])
 ],'记录','操作')
 proc('选择记录赋值',[
  If(Not(eq(kind,rec)),[fail('结构体赋值类型不符')]),
  *choose(And(eq(a,1),hasop(rec,'move=')),[C('调用记录运算符',rec,'move=')],
   hasop(rec,'copy='),[C('调用记录运算符',rec,'copy=')],
   Or(hasop(rec,'move='),gt(route(rec,'move'),0)),[fail('缺少可用的复制赋值运算符')],
   [C('复制记录',rec)])
 ],'记录','值')
 proc('写记录地址',[If(isT('.'),[C('写入记录字段',rec)],[C('记录赋值语句',rec,t)])],'记录')
 proc('写入记录字段',[adv,setv('成员号',index('字段表',cat(rec,'.',t))),If(eq(fkey,0),[fail('未知字段')]),adv,*imm('member address','584805',plus(8,item('字段偏移',fkey))),*E('push rax'),If(eq(item('字段类型',fkey),'string'),[If(Or(Not(owned88),isT('[')),[ins('buffer pointer','58488b0050')]),If(isT('['),[adv,C('表达式'),take(']'),take('='),C('表达式'),ins('write string byte','58595a88040a')],[take('='),C('表达式'),If(Not(eq(kind,'string')),[fail('需要字符串')]),*E('pop rdx','pop rax'),fresh,C('复制内容',label)])],[If(eq(item('字段类型',fkey),'double'),[C('写小数元素',t)],[C('写元素',t)])])],'记录')
