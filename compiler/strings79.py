"""Generate Scratch blocks for read-only C string operations."""
def install_strings79(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 # The outer arguments stay on the machine stack until both expressions are complete.
 proc('字串库参数',[If(anyof(t,[',',')']),[fail('E791 缺少字符串参数')],[C('表达式'),If(Not(anyof(kind,['string','cstr','cp80'])),[fail('E792 需要只读字符串')])])])
 proc('字串库调用',[If(anyof(f,['strcpy','strcat']),[C('写字串调用',f)],[C('读字串调用',f)])],'函数')
 proc('读字串调用',[adv,take('('),C('字串库参数'),
  If(eq(f,'strcmp'),[If(Not(isT(',')),[fail('E791 strcmp 需要两个参数')]),If(ok,[adv,C('字串库参数')])]),
  If(Not(isT(')')),[fail('E791 字符串函数参数数量不符')]),take(')'),
  If(ok,[If(eq(f,'strcmp'),E('pop rdx')),*E('pop rcx','save and align stack'),
   If(eq(f,'strcmp'),E('call strcmp'),E('call strlen')),*E('restore stack','push rax'),setv('结果类型','int')])],'函数')
