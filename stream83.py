"""Scratch lowering for stdin stream buffers and integer assignment expressions."""
def install_stream83(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 # This runtime has no process argument vector. Only accept an unused pair.
 proc('入口形参',[take('int'),setv('入口参数一',t),adv,take(','),take('char'),take('*'),setv('入口参数二',t),adv,*eat('[',']'),setv('大入口帧',1)])
 proc('输入缓冲声明',[*eat('streambuf','*'),C('绑定','streambuf83',0),*eat('=','cin','.','rdbuf','(',')',';')])
 # pubsetbuf is a hint. Keep CRT buffering; only accept a real byte buffer.
 proc('输入缓冲设置',[*eat('cin','.','rdbuf','(',')','->','pubsetbuf','('),C('表达式'),
  If(Not(eq(kind,'cp80')),[fail('E831 pubsetbuf 需要字符缓冲区')]),*E('pop rax'),take(','),C('表达式'),
  If(Not(eq(kind,'int')),[fail('E831 缓冲区长度应为整数')]),*E('pop rax'),*eat(')',';')])
 proc('缓冲区取字节',[*eat('->','sbumpc','(',')'),*E('save and align stack','call getchar','restore stack','push rax'),setv('结果类型','int')])
 proc('赋值表达式',[C('查变量',t),C('检查写入',slot),If(Or(Not(eq(item('类型',slot),'int')),gt(item('维数',slot),0)),[fail('E832 赋值表达式需要 int 变量')]),If(ok,[C('整数赋值表达式',slot)])])
 proc('整数赋值表达式',[adv,take('='),C('表达式'),If(eq(kind,'double'),[C('标量转换','int')]),*E('pop rax'),access('store',a),*E('push rax'),setv('结果类型','int')],'值')
