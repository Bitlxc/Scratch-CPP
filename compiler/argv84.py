"""Scratch procedures for the Win64 CRT entry and char ** expressions."""
def install_argv84(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 proc('绑定参数表',[If(isT('*'),[adv,C('绑定','argv84',1),If(gt(rank,0),[fail('E840 需要 char** 或 char*[]')])],
  [C('绑定','argv84',1),If(Not(eq(rank,1)),[fail('E840 需要 char** 或 char*[]')])])])
 proc('入口形参',[setv('大入口帧',1),take('int'),C('绑定','int',0),take(','),setv('入口只读',0),If(isT('const'),[adv,setv('入口只读',1)]),take('char'),If(isT('const'),[adv,setv('入口只读',1)]),take('*'),C('绑定参数表'),If(eq(V('入口只读'),1),[node('data_replaceitemoflist',dict(INDEX=size(sym),ITEM='roargv89'),L('类型'))])])
 # main is still called with zero stack arguments. First two locals are at
 # rbp-8/-16. Use a private aligned call area for shadow, fifth arg and outputs.
 proc('入口取参',[
  ins('reserve CRT call area','4883ec40'),ins('argc and argv out','488d4df8488d55f0'),
  ins('envp out and no wildcard expansion','4c8d44242841b900000000'),
  ins('startup info and fifth argument','31c04889442430488d4424304889442420'),
  *E('call __getmainargs'),ins('release CRT call area','4883c440')])
 proc('字符形参',[If(Or(isT('*'),eq(nextT,'[')),[
  If(eq(V('形参限定'),1),[fail('E509 暂不支持多层 const 指针')]),C('绑定参数表'),add('参数表形参',cat(V('声明函数'),'/',plus(num,1)))],
  [If(eq(V('形参限定'),1),[C('绑定','cstr',1)],[C('绑定','cp80',1),add('可写字串参数',cat(V('声明函数'),'/',plus(num,1)))])])])
 proc('参数表地址',[access('reference',a),*E('push rax'),setv('结果类型',item('类型',a)),If(isT('['),[
  adv,C('表达式'),If(Not(anyof(kind,['int','char','bool'])),[fail('E842 参数下标需要整数')]),take(']'),
  ins('index char pointer','59584863c9488d04c850')])],'值')
 proc('参数表读取',[If(isT('['),[C('参数表地址',a),ins('load char pointer','58488b0050'),If(eq(item('类型',a),'roargv89'),[setv('结果类型','cstr')],[setv('结果类型','cp80')]),
  If(isT('['),[C('字符寻址'),ins('load byte','580fb60050'),setv('结果类型','char')])],[C('参数表地址',a)])],'值')
 proc('参数表写入',choose(isT('['),[C('参数表地址',a),If(isT('['),[ins('load char pointer','58488b0050'),C('字符寻址'),take('='),C('表达式'),
  If(Not(anyof(kind,['int','char','bool'])),[fail('E804 需要整型字符值')]),ins('store byte','58598801')],
  [take('='),C('表达式'),If(Not(eq(kind,'cp80')),[fail('E801 需要可写字符指针')]),ins('store char pointer','5859488901')])],
  anyof(t,['++','--']),[access('reference',a),If(isT('++'),[ins('advance argv','4883c008')],[ins('retreat argv','4883e808')]),access('wide',a),adv],
  [take('='),C('表达式'),If(Not(eq(kind,'argv84')),[fail('E841 需要 char** 参数')]),*E('pop rax'),access('wide',a)]),'值')
 proc('解引用指针',choose(anyof(kind,['pbyte109','robyte113']),[ins('read unsigned byte','0fb600'),setv('结果类型','u8')],eq(kind,'wslot108'),[ins('dereference wide slot','488b00'),setv('结果类型','wro108')],anyof(kind,['wrw108','wro108']),[ins('read UTF-16','0fb700'),setv('结果类型','wchar_t')],eq(kind,'cslot106'),[ins('load const char pointer','488b00'),setv('结果类型','cstr')],eq(kind,'sit89'),[ins('load string iterator','488b00'),setv('结果类型','string')],eq(kind,'roargv89'),[ins('dereference const argv','488b00'),setv('结果类型','cstr')],eq(kind,'argv84'),[ins('dereference char**','488b00'),setv('结果类型','cp80')],
  anyof(kind,['cp80','cstr']),[ins('dereference char*','0fb600'),setv('结果类型','char')],
  eq(kind,'pptr'),[ins('dereference pointer','488b00'),setv('结果类型','ptr')],[ins('dereference','8b00'),setv('结果类型','int')]))
 proc('比较地址',[*E('pop rcx','pop rax'),ins('compare addresses','4839c8'),If(eq(b,'=='),E('sete al'),E('setne al')),*E('movzx eax, al','push rax'),setv('结果类型','bool')],'操作')
 proc('参数表运算',[If(anyof(b,['==','!=']),[C('比较地址',b)],[
  If(Not(And(anyof(a,['argv84','roargv89']),And(anyof(b,['+','-']),anyof(kind,['int','char','bool'])))),[fail('E843 不支持的 char** 运算')]),
  *E('pop rcx','pop rax'),If(eq(b,'-'),[ins('negate offset','f7d9')]),ins('offset char**','4863c9488d04c850'),setv('结果类型',a)])],'操作','值')
