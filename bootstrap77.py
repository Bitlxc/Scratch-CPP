"""Scratch lowering for byte strings and C standard I/O calls."""
def install_stdio(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 proc('标准字符调用',[adv,take('('),If(Not(eq(f,'getchar')),[C('表达式'),If(Not(anyof(kind,['int','char','bool'])),[fail('E774 需要整数参数')]),*E('pop rcx')]),take(')'),
  *E('save and align stack'),*choose(eq(f,'getchar'),E('call getchar'),eq(f,'putchar'),E('call putchar'),E('call exit')),
  *E('restore stack','push rax'),setv('结果类型','int')],'函数')
 proc('取只读字串',[access('reference',a),*E('push rax'),setv('结果类型','cstr'),If(isT('['),[adv,C('表达式'),If(Not(anyof(kind,['int','char','bool'])),[fail('E775 字符下标需要整数')]),take(']'),
  ins('read unsigned byte','59584863c90fb6040850'),setv('结果类型','char')])],'值')
