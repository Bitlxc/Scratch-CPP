"""Independently owned COFF string results and per-frame full-expression cleanup."""
def install_strings90(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def crt(name):return E('save and align stack','call '+name,'restore stack')
 def head(op):return [C('小端32',minus(0,V('临时串链位置'))),ins('temporary chain head',disp(op))]
 def allocation():return [*crt('malloc'),ins('check string allocation','4885c0'),C('分支','jz ','0f84','containerFault'),ins('skip intrusive link','4883c008')]
 # The descriptor is outside the user local arena and above Win64 shadow space.
 proc('初始化临时串',[setv('临时串链位置',plus(2056,mul(4096,V('大入口帧')))),setv('临时串待清理',0),ins('extend frame for string owner','4883ec1031c0'),*head('488985')])
 # Incoming RAX points at bytes, not the allocation header. No additional malloc.
 proc('登记临时串',[*head('488b8d'),ins('prepend temporary','488948f8'),*head('488985'),setv('临时串待清理',1)])
 proc('清理临时串',[mark('A'),*head('488b85'),ins('empty chain','4885c0'),jump('E','jz '),ins('remove first link','488b48f8'),*head('48898d'),ins('release header','488d48f8'),*crt('free'),jump('A'),mark('E'),setv('临时串待清理',0)],'编号')
 # Copy before destroying function locals or expression temporaries. The caller
 # registers this new result in its own frame, so two calls can be live together.
 proc('独立文本返回',[If(Not(anyof(kind,['string','slice89'])),[fail('E940 需要字符串返回值')]),
  ins('retain return source','504889c1'),*crt('strlen'),ins('length with NUL and header','48ffc050488d4808'),*allocation(),
  ins('arguments for returning text','4889c141585a'),If(eq(kind,'slice89'),[ins('save slice','52')]),*crt('memmove'),
  If(eq(kind,'slice89'),[ins('preserve result','5950'),*crt('free'),*E('pop rax')])])
 # At entry: right, left. After measuring: right length, left length, right, left.
 proc('动态拼接',[If(Not(eq(kind,'string')),[fail('E941 拼接需要两个字符串')]),
  ins('left argument','488b4c2408'),*crt('strlen'),ins('left size, right argument','50488b4c2408'),*crt('strlen'),
  ins('right size, total plus link and NUL','504803442408488d4809'),*allocation(),
  ins('copy left span','504889c1488b5424204c8b442410'),*crt('memmove'),
  ins('copy right including NUL','488b0c2448034c2410488b5424184c8b44240849ffc0'),*crt('memmove'),
  ins('discard sizes and operands','584883c420'),C('登记临时串'),*E('push rax'),setv('结果类型','string')])
