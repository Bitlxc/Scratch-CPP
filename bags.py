"""Block generator for owning vectors of flat records. Slots own separately allocated records."""
def install_bags(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 obj=arg('对象');srcslot=arg('源槽');rec=arg('记录');dtype=arg('容器');prefix=cat('bag:',rec)
 def rtype(k):return item('背包元素',index('背包种类',k))
 def imm(text,h,n):return [C('小端32',n),ins(text,disp(h))]
 def ext(n):return E('save and align stack','call '+n,'restore stack')
 def repl(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def addr(i):return access('address',i)
 def ptr(i):return access('reference',i)
 def total(r):return item('字段数',index('记录名',r))
 def field(r):return item('字段类型',plus(item('字段起点',index('记录名',r)),V('布局项')))
 def header(r):return mul(8,plus(1,total(r)))
 def zero(i):return [addr(i),ins('clear vector descriptor','31c948890848894808')]
 def check(i):return If(Not(eq(item('类型',i),dtype)),[fail('容器元素类型不一致')])
 # A borrowed vector descriptor is one Win64 pointer; it owns neither slots nor records.
 proc('只读记录容器形参',[If(Not(eq(V('形参限定'),1)),[fail('E887 记录向量需要 const 引用')]),*eat('vector','<'),C('登记容器引用',t)])
 proc('登记容器引用',[If(Not(gt(index('记录名',rec),0)),[fail('E888 需要记录元素类型')]),adv,take('>'),take('&'),
  add('背包种类',cat('cref',prefix)),add('背包元素',rec),append('签名',cat('_crefbag:',rec)),C('绑定',cat('crefbag:',rec),1)],'记录')
 proc('背包声明',[add('背包种类',prefix),add('背包元素',rec),C('绑定',prefix,0),If(gt(rank,0),[fail('暂不支持容器数组')]),inc('占用',8),If(gt(used,2048),[fail('局部对象过多')]),repl('偏移',size(sym),used),*zero(size(sym)),If(isT('='),[adv,C('背包来源',size(sym),prefix)],[If(isT('('),[adv,C('背包来源',size(sym),prefix),take(')')],[If(isT('{'),[C('背包列表',size(sym),prefix)])])])],'记录')
 proc('背包列表',[take('{'),loop(isT('}'),C('添加记录',obj,dtype),If(Not(isT('}')),[take(',')])),take('}')],'对象','容器')
 proc('背包来源',choose(isT('{'),[fresh,C('清除记录',obj,label),C('背包列表',obj,dtype)],Or(isT('std'),isT('move')),[If(isT('std'),eat('std','::')),*eat('move','('),C('查变量',t),check(slot),If(Not(eq(slot,obj)),[C('移动背包',obj,slot)]),adv,take(')')],[C('查变量',t),check(slot),If(Not(eq(slot,obj)),[fresh,C('复制背包',obj,slot,label,dtype)]),adv]),'对象','容器')
 proc('移动背包',[C('销毁背包',obj),addr(srcslot),ins('keep source','4989c2'),addr(obj),ins('transfer two qwords','498b0a488908498b4a0848894808'),*zero(srcslot)],'对象','源槽')
 proc('复制背包',[fresh,C('清除记录',obj,label),addr(srcslot),ins('source length','8b4808'),fresh,C('保留容量',obj,dtype,label),mark('A'),addr(obj),ins('index = new length','8b4808'),addr(srcslot),ins('compare source length','3b4808'),jump('E','jz '),ins('load source row','488b00488b04c850'),C('克隆入列',obj,rtype(dtype)),jump('A'),mark('E')],'对象','源槽','编号','容器')
 proc('添加记录',[If(isT('{'),[C('聚合值',rtype(dtype))],[C('表达式'),If(Not(eq(kind,rtype(dtype))),[fail('push_back 需要匹配的结构体')])]),addr(obj),ins('request an extra slot','8b4808ffc1'),fresh,C('保留容量',obj,dtype,label),C('克隆入列',obj,rtype(dtype))],'对象','容器')
 # A record is one allocation: qword header + field table + embedded text buffers.
 proc('克隆入列',[setv('布局字节',header(rec)),setv('布局项',0),repeat(total(rec),If(And(eq(V('COFF开关'),0),eq(field(rec),'string')),[inc('布局字节',256)]),inc('布局项')),*imm('record size','b9',V('布局字节')),*ext('malloc'),ins('allocation ok','4885c0'),C('分支','jz ','0f84','inputEnd'),ins('keep new row','4989c3'),*imm('field count','49c703',total(rec)),setv('布局字节',header(rec)),setv('布局项',0),repeat(total(rec),If(eq(field(rec),'string'),[If(eq(V('COFF开关'),1),[ins('initial null field','31d2')],imm('buffer in row','498d93',V('布局字节'))),*imm('link string','498993',mul(8,plus(1,V('布局项')))),inc('布局字节',256)]),inc('布局项')),addr(obj),ins('insert pointer, push destination then source','8b4808ff4008488b004c891cc859415351'),C('复制记录',rec)],'对象','记录')
 proc('弹出记录',[addr(obj),ins('last pointer','ff48088b4808488b00488b04c8'),If(eq(V('COFF开关'),1),[C('释放记录文本',rtype(item('类型',obj)))]),*E('mov rcx, rax'),*ext('free')],'对象')
 proc('清除记录',[mark('A'),addr(obj),ins('empty test','83780800'),jump('E','jz '),C('弹出记录',obj),jump('A'),mark('E')],'对象','编号')
 proc('销毁背包',[fresh,C('清除记录',obj,label),ptr(obj),*E('mov rcx, rax'),*ext('free')],'对象')
 proc('背包下标',[If(isT('['),[adv,C('表达式'),take(']'),*E('pop rcx')],[take('.'),If(isT('front'),E('xor ecx, ecx'),[If(Not(isT('back')),[fail('需要 front 或 back')]),addr(obj),ins('last index','8b4808ffc9')]),adv,*eat('(',')')]),addr(obj),ins('bounds','3b4808'),C('分支','jae ','0f83','containerFault'),ins('load slot','488b00488b04c850')],'对象')
 proc('背包读',[If(And(eq(V('COFF开关'),1),anyof(t,[',',')'])),[If(eq(item('引用',obj),1),[ptr(obj)],[addr(obj)]),*E('push rax'),setv('结果类型',cat('cref',dtype))],[C('背包成员读取',obj,dtype)])],'对象','容器')
 proc('借用向量读取',[ptr(obj),If(isT('.'),[adv,*choose(isT('size'),[ins('borrowed size','8b4008')],isT('empty'),[ins('borrowed empty','837808000f94c00fb6c0')],isT('capacity'),[ins('borrowed capacity','8b400c')],[fail('E889 只读向量不支持此操作')]),setv('结果类型','int'),adv,*eat('(',')')],[setv('结果类型',item('类型',obj))]),*E('push rax')],'对象')
 # The loop owns the index, while the row and the vector are borrowed.
 proc('分派只读遍历',[C('查名字',at(7)),If(has(item('类型',slot),'bag:'),[C('记录向量遍历',slot,q)],[C('行遍历',q)])],'编号')
 proc('记录向量遍历',[*eat('for','(','const','auto','&'),C('进作用域'),
  C('绑定',rtype(item('类型',obj)),1),add('只读槽',size(sym)),take(':'),adv,take(')'),
  add('跳出边界',size(sym)),add('循环出口',lab('E')),add('继续边界',size(sym)),add('继续位置',lab('U')),
  inc('占用',8),add('迭代偏移',minus(0,used)),*imm('reset row','31c08985',item('迭代偏移')),mark('A'),
  If(eq(item('引用',obj),1),[ptr(obj)],[addr(obj)]),*imm('row index','8b8d',item('迭代偏移')),
  ins('check row count','3b4808'),C('分支','jae ','0f83',lab('E')),ins('borrow row','488b00488b04c8'),access('wide',size(sym)),
  body,mark('U'),*imm('next row','ff85',item('迭代偏移')),jump('A'),mark('E'),
  pop('迭代偏移'),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界'),C('出作用域')],'对象','编号')
 proc('背包成员读取',[If(And(isT('.'),anyof(nextT,['empty','size','capacity'])),[C('动态读',obj,dtype)],[C('背包下标',obj),setv('结果类型',rtype(dtype)),loop(Not(anyof(t,['.','['])),If(isT('['),[C('对象索引',kind)],[adv,C('成员读取',kind)]))])],'对象','容器')
 proc('背包写',choose(isT('='),[adv,C('背包来源',obj,dtype)],Or(isT('['),anyof(nextT,['back','front'])),[C('背包下标',obj),C('写记录地址',rtype(dtype))],[take('.'),*choose(isT('push_back'),[adv,take('('),C('添加记录',obj,dtype),take(')')],isT('pop_back'),[adv,*eat('(',')'),addr(obj),ins('empty test','83780800'),C('分支','jz ','0f84','containerFault'),C('弹出记录',obj)],isT('clear'),[adv,*eat('(',')'),fresh,C('清除记录',obj,label)],isT('reserve'),[C('容器更改',obj,dtype)],[fail('不支持的结构体向量操作')])]),'对象','容器')
