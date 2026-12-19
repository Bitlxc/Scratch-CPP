"""Shared fstream descriptor: FILE*, good bit, EOF bit, and byte scratch."""
def install_fstream89(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def call(fn):return E('save and align stack','call '+fn,'restore stack')
 def ptr():return access('reference',a)
 def require():return C('分支','jz ','0f84','containerFault')
 proc('双向流声明',[If(isT('std'),eat('std','::')),take('fstream'),C('绑定','fstream',0),C('初始化双向流',size(sym)),take(';')])
 proc('初始化双向流',[If(isT('='),[adv,C('表达式'),If(Not(eq(kind,'fstream')),[fail('E911 需要返回文件流的函数')]),*E('pop rax'),access('wide',a)],
  [ins('allocate stream descriptor','b918000000'),*call('malloc'),ins('allocated','4885c0'),require(),ins('default closed stream','31c948890848894808'),access('wide',a),If(isT('('),[fresh,C('双向流打开',a,label)])])],'值')
 proc('返回双向流',[C('查变量',item('Token',minus(idx,1))),If(Or(Not(eq(item('类型',slot),'fstream')),Not(eq(item('引用',slot),0))),[fail('E912 需要局部文件流')]),
  access('reference',slot),*E('push rax','xor eax, eax'),access('wide',slot),*E('pop rax')])
 proc('双向流状态',[ptr(),*choose(And(isT('.'),eq(nextT,'eof')),[*eat('.','eof','(',')'),ins('end of file bit','8b400c'),setv('结果类型','bool')],
  And(isT('.'),eq(nextT,'is_open')),[*eat('.','is_open','(',')'),ins('is open','488b004885c00f95c00fb6c0'),setv('结果类型','bool')],
  And(isT('.'),eq(nextT,'fail')),[*eat('.','fail','(',')'),ins('fail bit','837808000f94c00fb6c0'),setv('结果类型','bool')],
  And(anyof(t,[',',')']),gt(size('调用名'),0)),[setv('结果类型','fstream')],
  [If(isT('.'),eat('.','good','(',')')),ins('stream status','8b4008'),setv('结果类型','bool')]),*E('push rax')],'值')
 proc('双向流操作',[If(isT('.'),[adv,*choose(isT('open'),[adv,fresh,C('双向流打开',a,label)],isT('close'),[*eat('close','(',')'),fresh,C('双向流关闭',a,label)],
  [fail('E913 未支持的文件流方法')])],[loop(isT(';'),fresh,C('双向流输出',a,label))]),take(';')],'值')
 proc('双向流打开',[take('('),C('流路径'),take(','),If(isT('std'),eat('std','::')),If(Not(anyof(t,['fstream','ios','ios_base'])),[fail('E914 需要文件打开模式')]),adv,take('::'),
  *choose(isT('in'),[C('相对寻址','read mode','488d15',0x1700)],isT('out'),[C('相对寻址','write mode','488d15',0x1704)],isT('app'),[C('字符串常量','"ab"')],[fail('E914 需要 in、out 或 app')]),adv,take(')'),
  ptr(),ins('reject already open','488b004885c0'),jump('N','jnz '),*call('fopen'),ins('preserve handle','50'),ptr(),ins('set handle and flags','594889084885c90f95c10fb6c989480831c989480c'),jump('E'),mark('N'),ptr(),ins('failure','c7400800000000'),mark('E')],'值','编号')
 proc('双向流关闭',[ptr(),ins('read handle','488b084885c9'),jump('N','jz '),*call('fclose'),ins('retain result','50'),ptr(),ins('clear handle','5931d248891085c9'),jump('E','jz '),mark('N'),ptr(),ins('close failure','c7400800000000'),mark('E')],'值','编号')
 proc('析构双向流',[ptr(),ins('skip transferred descriptor','4885c0'),jump('E','jz '),ins('check handle','488b084885c9'),jump('D','jz '),*call('fclose'),mark('D'),ptr(),*E('mov rcx, rax'),*call('free'),mark('E')],'值','编号')
 proc('双向流输出',[take('<<'),If(And(isT('std'),eq(at(2),'endl')),eat('std','::')),If(isT('endl'),[adv,C('字符串常量','"\\n"'),ins('newline','52')],
  [C('加减'),If(Not(anyof(kind,['string','cp80','cstr'])),[fail('E915 文件输出需要字符串')])]),ptr(),ins('check stream','488b084885c9'),jump('N','jz '),
  ins('buffer','488b0c24'),*call('strlen'),ins('saved count','50'),ptr(),ins('handle, count, pointer, element size','4c8b084c8b0424488b4c2408ba01000000'),
  *call('fwrite'),ins('expected bytes','5939c8'),jump('E','jz '),mark('N'),ptr(),ins('write failed','c7400800000000'),mark('E'),*E('pop rax')],'值','编号')
