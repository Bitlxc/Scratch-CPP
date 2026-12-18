"""Compile local owning containers and lexical destruction into ordinary Scratch blocks.
Heap descriptors are frame locals: pointer + uint32 size + uint32 capacity.
"""
def install_lifetime(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def repl(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def slotaddr(i):return access('address',i)
 def ptr(i):return access('reference',i)
 def text(x):return eq(x,'heap:string')
 def ints(x):return eq(x,'heap:vector:int')
 def settype(x):return setv('结果类型',x)
 def external(n):return E('save and align stack','call '+n,'restore stack')
 def code(desc,h):return ins(desc,h)
 def endbyte(i):return [slotaddr(i),code('nul terminate','8b4808488b00c6040800')]
 def data(i):return [ptr(i),*E('push rax')]
 posi=V('清理槽');obj=arg('对象');dtype=arg('容器');dt=cat('heap:',typ)
 proc('标记循环体',[repl('跳出边界',size('跳出边界'),size(sym)),repl('继续边界',size('继续边界'),size(sym))])
 proc('释放至',[setv('清理槽',size(sym)),until(Not(gt(posi,a)),If(eq(item('引用',posi),0),[C('销毁局部',posi,item('类型',posi))]),inc('清理槽',-1))],'值')
 proc('销毁局部',choose(has(typ,'bag:'),[C('销毁背包',obj)],has(typ,'heap:'),[ptr(obj),*E('mov rcx, rax'),*external('free')],gt(index('成员名',cat(typ,'::~',typ)),0),[ptr(obj),*E('push rax'),C('分支','call ','e8',cat('fn:',typ,'::~',typ,'/1')),code('discard this','4883c408')],[]),'对象','类型名')
 # Input ECX is the requested number of elements, excluding the terminator.
 proc('保留容量',[slotaddr(obj),code('compare capacity','39480c'),C('分支','jae ','0f83',lab('E')),code('twice capacity + 8','8b500c8d54120839ca'),C('分支','jae ','0f83',lab('A')),code('minimum requested','89ca'),mark('A'),code('preserve count','52488b08'),If(has(dtype,'bag:'),[code('8 bytes per pointer','48c1e203')],[If(ints(dtype),[code('4 bytes per int','48c1e202')],[code('terminator space','48ffc2')])]),*external('realloc'),code('allocation result','4885c0'),C('分支','jz ','0f84','inputEnd'),access('wide',obj),slotaddr(obj),code('store capacity','5a89500c'),mark('E')],'对象','容器','编号')
 reserve=[fresh,C('保留容量',obj,dtype,label)]
 proc('动态声明',[C('绑定',dt,0),If(gt(rank,0),[fail('不支持动态容器数组')]),inc('占用',8),If(gt(used,2048),[fail('容器描述符空间不足')]),repl('偏移',size(sym),used),slotaddr(size(sym)),code('empty descriptor','31c948890848894808'),C('动态初值',size(sym),dt)],'类型名')
 proc('动态初值',[If(text(dtype),[code('initial reserve','b901000000'),*reserve,*endbyte(obj)]),*choose(isT('='),[adv,C('容器复制',obj,dtype)],isT('('),[adv,C('表达式'),If(isT(','),[adv,C('表达式')],[C('立即数',0),*E('push rax')]),take(')'),fresh,C('填满',obj,dtype,label)],isT('{'),[adv,loop(isT('}'),C('表达式'),C('追加元素',obj,dtype),If(Not(isT('}')),[take(',')])),take('}')],[])],'对象','容器')
 proc('填满',[code('count below fill value','8b4c2408'),*reserve,slotaddr(obj),code('value, count, size','5a59894808488b0085c9'),jump('E','jz '),mark('A'),If(ints(dtype),[code('fill int','895488fc')],[code('fill char','885408ff')]),code('next element','ffc9'),jump('A','jnz '),mark('E'),If(text(dtype),endbyte(obj))],'对象','容器','编号')
 proc('追加元素',[slotaddr(obj),code('request size + 1','8b4808ffc1'),*reserve,slotaddr(obj),code('append','8b4808ff4008488b005a'),If(ints(dtype),[code('append int','891488')],[code('append byte','881408')]),If(text(dtype),endbyte(obj))],'对象','容器')
 proc('容器复制',[If(text(dtype),[C('表达式'),If(Not(eq(kind,'string')),[fail('需要字符串')]),code('string source','488b0c24'),*external('strlen'),*E('push rax')],[C('查变量',t),If(Not(eq(item('类型',slot),dtype)),[fail('容器元素类型不符')]),*data(slot),slotaddr(slot),code('length','8b400850'),adv]),fresh,C('复制字节',obj,dtype,label,0)],'对象','容器')
 # Stack: source address, length. Remember self-aliasing before reserve may move the buffer.
 proc('复制字节',[ptr(obj),code('source equals data','48394424080f94c00fb6c050'),slotaddr(obj),code('old size','8b4808'),If(eq(a,0),E('xor ecx, ecx')),code('save offset, request sum','51448b5424104401d1'),*reserve,code('offset alias length source','59415a41585a4585d2'),jump('N','jz '),ptr(obj),code('self source','4889c2'),mark('N'),slotaddr(obj),code('set length','44894008014808488b00'),If(ints(dtype),[code('scale count','49c1e002')]),code('destination offset','4801c1'),code('check count','4585c0'),jump('E','jz '),*external('memmove'),mark('E'),If(text(dtype),endbyte(obj))],'对象','容器','编号','值')
 proc('动态读',choose(isT('['),[adv,C('表达式'),take(']'),ptr(obj),*E('pop rcx'),If(ints(dtype),[code('read int','8b0488'),settype('int')],[code('read byte','0fb60408'),settype('char')]),*E('push rax')],isT('.'),[adv,slotaddr(obj),*choose(isT('data'),[code('container data pointer','488b00')],anyof(t,['size','length']),[code('size','8b4008')],isT('capacity'),[code('capacity','8b400c')],isT('empty'),[code('empty','837808000f94c00fb6c0')],[fail('未知容器查询')]),If(isT('data'),[If(Not(anyof(dtype,['heap:vector:int','heap:vector:char'])),[fail('data 需要数值向量')]),settype('ptr')],[settype('int')]),adv,*eat('(',')'),*E('push rax')],text(dtype),[*data(obj),settype('string')],[fail('需要容器下标或成员')]),'对象','容器')
 proc('动态写',choose(isT('='),[adv,C('容器复制',obj,dtype)],And(isT('+='),text(dtype)),[adv,C('表达式'),If(eq(kind,'char'),[C('追加元素',obj,dtype)],[If(Not(eq(kind,'string')),[fail('需要字符或字符串')]),code('append text','488b0c24'),*external('strlen'),*E('push rax'),fresh,C('复制字节',obj,dtype,label,1)])],isT('['),[adv,C('表达式'),take(']'),ptr(obj),*E('pop rcx'),If(ints(dtype),[code('element address','488d048850'),C('写元素',t)],[code('byte address','4801c850'),take('='),C('表达式'),code('update byte','58598801')])],isT('.'),[adv,C('容器更改',obj,dtype)],[fail('不支持的动态容器写入')]),'对象','容器')
 proc('容器更改',choose(isT('push_back'),[adv,take('('),C('表达式'),take(')'),C('追加元素',obj,dtype)],isT('reserve'),[adv,take('('),C('表达式'),take(')'),*E('pop rcx'),*reserve],isT('clear'),[adv,*eat('(',')'),slotaddr(obj),code('clear size','c7400800000000'),If(text(dtype),endbyte(obj))],isT('pop_back'),[adv,*eat('(',')'),slotaddr(obj),code('pop','ff4808'),If(text(dtype),endbyte(obj))],[fail('未知容器操作')]),'对象','容器')
