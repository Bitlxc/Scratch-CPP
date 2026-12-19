"""Owning vector<string> in the Scratch x64 generator. One 16 byte descriptor,
with a separately owned NUL-terminated buffer per live slot."""
def install_stringvector89(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 obj=arg('对象')
 def ext(n):return E('save and align stack','call '+n,'restore stack')
 def addr():return C('向量描述地址',obj)
 proc('向量描述地址',[If(eq(item('引用',obj),1),[access('reference',obj)],[access('address',obj)])],'对象')
 def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def bounds():return C('分支','jae ','0f83','containerFault')
 proc('文本向量类型',[If(isT('std'),eat('std','::')),*eat('vector','<'),If(isT('std'),eat('std','::')),*eat('string','>')])
 proc('定义向量别名',[If(Or(Not(one(char(t),letter)),gt(index('文本向量别名',a),0)),[fail('E901 无效或重复的向量别名')]),adv,take('='),C('文本向量类型'),take(';'),add('文本向量别名',a)],'值')
 proc('文本向量局部',[C('绑定','svec89',0),If(gt(rank,0),[fail('E902 暂不支持字符串向量数组')]),inc('占用',8),If(gt(used,plus(2048,mul(4096,V('大入口帧')))),[fail('向量描述符空间不足')]),replace('偏移',size(sym),used),access('address',size(sym)),ins('zero string vector','31c948890848894808'),If(isT('='),[adv,C('向量初值',size(sym))])])
 proc('文本下标地址',[take('['),C('表达式'),If(Not(anyof(kind,['int','char','size_t'])),[fail('E903 字符串向量需要整数下标')]),take(']'),addr(),ins('compare index','593b4808'),bounds(),ins('address of string slot','488b00488d04c8')],'对象')
 proc('文本向量读',choose(And(isT('.'),anyof(nextT,['begin','end'])),[adv,addr(),If(isT('end'),[ins('vector past end','8b4808488b00488d04c8')],[ins('vector begin','488b00')]),adv,*eat('(',')'),*E('push rax'),setv('结果类型','sit89')],isT('['),[C('文本下标地址',obj),ins('load string','488b0050'),setv('结果类型','string'),If(isT('['),[C('字符寻址'),ins('load text byte','580fb60050'),setv('结果类型','char')]),If(And(isT('.'),eq(nextT,'substr')),[adv,fresh,C('元素切片',label)])],
  And(isT('.'),anyof(nextT,['empty','size','capacity'])),[adv,addr(),If(isT('empty'),[ins('empty vector','837808000f94c00fb6c0')],[If(isT('size'),[ins('vector size','8b4008')],[ins('vector capacity','8b400c')])]),adv,*eat('(',')'),*E('push rax'),setv('结果类型','int')],
  [addr(),*E('push rax'),setv('结果类型','svec89')]),'对象')
 proc('文本向量写',[C('检查写入',obj),*choose(isT('['),[C('文本下标地址',obj),*E('push rax'),take('='),C('表达式'),C('替换文本槽')],
  [take('.'),*choose(isT('insert'),[fresh,C('插入向量文本',obj,label)],isT('erase'),[fresh,C('擦除向量文本',obj,label)],isT('push_back'),[adv,take('('),C('表达式'),take(')'),C('添加文本槽',obj)],
   isT('clear'),[*eat('clear','(',')'),fresh,C('清除文本槽',obj,label)],
   isT('pop_back'),[*eat('pop_back','(',')'),addr(),ins('require nonempty vector','83780800'),C('分支','jz ','0f84','containerFault'),C('删除末文本',obj)],
   isT('reserve'),[adv,take('('),C('表达式'),take(')'),*E('pop rcx'),fresh,C('保留容量',obj,'bag:string',label)],[fail('E904 不支持的字符串向量操作')])])],'对象')
 proc('替换文本槽',[If(Not(eq(kind,'string')),[fail('E905 需要字符串元素')]),*E('pop rdx','pop rax'),C('复制所持文本')])
 proc('添加文本槽',[If(Not(anyof(kind,['slice89','string'])),[fail('E905 需要字符串元素')]),addr(),ins('size plus one','8b4808ffc1'),fresh,C('保留容量',obj,'bag:string',label),addr(),ins('slot and source','8b4808ff4008488b00488d04c831d24889105a'),If(eq(kind,'slice89'),[ins('adopt owned slice','488910')],[C('复制所持文本')])],'对象')
 proc('删除末文本',[addr(),ins('pop last buffer','ff48088b4808488b00488b0cc8'),*ext('free')],'对象')
 proc('清除文本槽',[mark('A'),addr(),ins('test count','83780800'),jump('E','jz '),C('删除末文本',obj),jump('A'),mark('E')],'对象','编号')
 proc('销毁文本向量',[fresh,C('清除文本槽',obj,label),access('reference',obj),*E('mov rcx, rax'),*ext('free')],'对象')

 # Win64 passes a pointer to a descriptor. By-value formals receive a private copy
 # after spilling every argument, so allocating a string cannot clobber later parameters.
 proc('向量传参声明',[If(isT('vector'),[C('文本向量类型')],[adv]),append('签名','_svec89'),
  If(isT('&'),[adv,C('绑定','svec89',1)],[C('绑定','svecCopy89',1),inc('占用',8),replace('偏移',size(sym),used)])])
 proc('向量参数副本',[setv('向量形参号',1),repeat(a,If(eq(item('类型',V('向量形参号')),'stringCopy89'),[C('复制文本形参',V('向量形参号'))]),If(eq(item('类型',V('向量形参号')),'svecCopy89'),[C('复制向量参数',V('向量形参号'))]),inc('向量形参号'))],'值')
 proc('复制向量参数',[access('reference',obj),*E('push rax'),replace('类型',obj,'svec89'),replace('引用',obj,0),
  addr(),ins('empty parameter copy','31c948890848894808'),fresh,C('克隆文本向量',obj,label)],'对象')
 proc('克隆文本向量',[ins('index zero','31c050'),mark('A'),ins('source and index','488b4424088b0c243b4808'),C('分支','jae ','0f83',lab('E')),
  ins('borrow next text','488b00488b04c850'),setv('结果类型','string'),C('添加文本槽',obj),ins('next string','ff0424'),jump('A'),mark('E'),ins('discard source and index','4883c410')],'对象','编号')
 proc('向量初值',[C('表达式'),*choose(eq(kind,'svec89'),[fresh,C('克隆文本向量',obj,label)],eq(kind,'sret89'),[
  addr(),ins('adopt returned descriptor','59488b11488910488b510848895008'),*ext('free')],[fail('E906 需要字符串向量初值')])],'对象')
 proc('返回文本向量',[If(Not(eq(kind,'svec89')),[fail('E907 需要返回局部字符串向量')]),
  C('查变量',item('Token',minus(idx,1))),If(Or(Not(eq(item('类型',slot),'svec89')),Not(eq(item('引用',slot),0))),[fail('E907 需要返回局部字符串向量')]),
  ins('protect local and request descriptor','50b910000000'),*ext('malloc'),ins('check descriptor','4885c0'),C('分支','jz ','0f84','containerFault'),
  ins('transfer buffers and reset local','59488b11488910488b51084889500831d248891148895108')])

 proc('复制文本形参',[access('reference',obj),*E('push rax'),replace('类型',obj,'heap:string'),replace('引用',obj,0),
  access('address',obj),ins('empty argument descriptor','31c948890848894808'),
  ins('get incoming string length','488b0c24'),*ext('strlen'),*E('push rax'),
  ins('reserve including empty text','8d4801'),fresh,C('保留容量',obj,'heap:string',label),
  fresh,C('复制字节',obj,'heap:string',label,0)],'对象')

 # Slot mode 8 holds a borrowed descriptor address. Operations on the address,
 # payload pointer and reallocation result must all follow the same indirection.
 proc('文本引用形参',[inc('游标',2),C('绑定','heap:string',1),replace('引用',size(sym),8)])
 proc('文本引用帧',[If(eq(b,'wide'),E('push rax')),C('局部帧','reference',a),
  *choose(eq(b,'address'),[],eq(b,'reference'),[ins('borrowed string data','488b00')],eq(b,'wide'),[ins('write borrowed buffer','59488908')],[fail('E923 字符串引用访问类型错误')])],'操作','值')

 # Bind one local string inside the loop. Continue/break/return unwind the same
 # scope as normal iteration, including the row copy and nested locals.
 def offset89(prefix):return [C('小端32',item('文本迭代偏移')),ins('string index',disp(prefix))]
 proc('逐个文本',[*eat('for','('),If(isT('std'),eat('std','::')),take('string'),C('查变量',at(2)),
  If(Not(eq(item('类型',slot),'svec89')),[fail('E924 文本遍历需要字符串向量')]),If(ok,[C('文本循环体',slot,q)])],'编号')
 proc('文本循环体',[inc('占用',8),add('文本迭代偏移',minus(0,used)),*offset89('31c08985'),
  add('跳出边界',size(sym)),add('循环出口',lab('E')),add('继续边界',size(sym)),add('继续位置',lab('U')),
  mark('A'),addr(),*offset89('8b8d'),ins('at end of vector','3b4808'),C('分支','jae ','0f83',lab('E')),
  ins('push text for by-value loop variable','488b00488b04c850'),C('进作用域'),C('绑定','stringCopy89',1),inc('占用',8),replace('偏移',size(sym),used),
  *E('pop rax'),access('wide',size(sym)),C('复制文本形参',size(sym)),take(':'),adv,take(')'),body,C('出作用域'),
  mark('U'),*offset89('ff85'),jump('A'),mark('E'),pop('文本迭代偏移'),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],'对象','编号')

 # Validate the position before realloc. The saved offset stays valid if the base moves.
 def fault(cc,op):return C('分支',cc,op,'containerFault')
 proc('文本迭代偏移',[C('表达式'),If(Not(eq(kind,'sit89')),[fail('E932 需要向量位置')]),addr(),
  ins('position minus base','59488b104829d1'),ins('alignment','89ca83e207'),fault('jnz ','0f85'),
  ins('byte bound','8b500848c1e2034839d1'),fault('ja ','0f87'),ins('save offset','51')],'对象')
 proc('插入向量文本',[*eat('insert','('),C('文本迭代偏移',obj),take(','),C('表达式'),take(')'),
  If(Not(anyof(kind,['string','slice89'])),[fail('E905 需要字符串元素')]),addr(),ins('reserve one more slot','8b4808ffc1'),fresh,C('保留容量',obj,'bag:string',label),
  addr(),ins('tail size, old end, new count','448b400849c1e003ff4008488b00488b4c24084929c8488d1408488d4a08'),
  ins('omit zero length shift','4585c0'),jump('M','jz '),*ext('memmove'),mark('M'),addr(),
  ins('source, offset, new slot','5a59488b00488d040831c9488908'),If(eq(kind,'slice89'),[ins('move slice into slot','488910')],[C('复制所持文本')])],'对象','编号')
 # Stack: current removal offset, exclusive end, initial offset. Each live pointer
 # is freed once, then a single memmove compacts the tail. Capacity is unchanged.
 proc('擦除向量文本',[*eat('erase','('),C('文本迭代偏移',obj),If(isT(','),[adv,C('文本迭代偏移',obj)],
  [addr(),ins('single erase requires a live slot','8b500848c1e203488b0c244839d1'),fault('jae ','0f83'),ins('end of erased slot','4883c10851')]),take(')'),
  ins('reject reversed range','488b442408483b0424'),fault('ja ','0f87'),*E('push rax'),mark('A'),ins('test remaining range','488b0c24483b4c2408'),jump('M','jz '),
  addr(),ins('free erased element','488b00488b0c08'),*ext('free'),ins('advance current','4883042408'),jump('A'),
  mark('M'),addr(),ins('end and start offsets','4883c4085a59448b400849c1e0034929d04829ca'),
  ins('save tail length and count','41504889d0b90800000099f7f9'),
  ins('move count to edx','89c2'),addr(),ins('subtract count','295008'),
  ins('tail length','41584585c0'),jump('E','jz '),ins('new end and source end','8b480848c1e103488b004801c14c29c148c1e2034801ca'),*ext('memmove'),mark('E')],'对象','编号')

