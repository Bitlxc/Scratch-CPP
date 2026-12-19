"""Generate Scratch procedures for contiguous local char buffers and mutable char pointers."""
def install_buffers(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def call(name):return E('save and align stack','call '+name,'restore stack')
 st=item('类型',a)
 proc('字符局部',[If(isT('*'),[adv,If(isT('*'),[adv,C('绑定','argv84',0),If(isT('='),[C('参数表写入',size(sym))])],[C('绑定','cp80',0),If(isT('='),[adv,C('字符指针赋值',size(sym))])])],
  [C('绑定','buf80',0),If(Not(eq(rank,1)),[fail('E802 需要一维字符数组')]),
   If(isT('='),[adv,If(Not(eq(char(t),quote)),[fail('E803 需要字符串字面量')]),
    If(ok,[C('字符基址',size(sym)),C('字符串常量',t),ins('push string','52'),adv,
     If(gt(length(V('串编码')),mul(2,item('列宽',size(sym)))),[fail('E803 字符数组容量不足')]),C('复制字节串'),*E('pop rax')])])])])
 proc('字符指针赋值',[C('表达式'),If(Not(eq(kind,'cp80')),[fail('E801 需要可写字符指针')]),*E('pop rax'),access('wide',a)],'值')
 proc('字符基址',[If(eq(st,'buf80'),[access('address',a)],[access('reference',a)]),*E('push rax'),setv('结果类型','cp80')],'值')
 proc('字符寻址',[take('['),C('表达式'),If(Not(anyof(kind,['int','u32','i64','u64','char','u8','bool','wchar_t'])),[fail('E775 字符下标需要整数')]),take(']'),
  *E('pop rcx','pop rax'),If(eq(kind,'int'),[ins('signed byte subscript','4863c9')]),ins('add byte offset','4801c850')])
 proc('读可写字符',[C('字符基址',a),If(isT('['),[C('字符寻址'),ins('load byte','580fb60050'),setv('结果类型','char')])],'值')
 proc('字符写入',[*choose(isT('['),[C('字符基址',a),C('字符寻址'),take('='),C('表达式'),
  If(Not(anyof(kind,['int','char','bool'])),[fail('E804 需要整型字符值')]),ins('store byte','58598801')],
  eq(st,'buf80'),[fail('E805 数组不能整体赋值')],isT('='),[adv,C('字符指针赋值',a)],
  anyof(t,['++','--']),[access('reference',a),If(isT('++'),[ins('advance byte pointer','4883c001')],[ins('retreat byte pointer','4883e801')]),access('wide',a),adv],
  [fail('E806 不支持的字符指针操作')])],'值')
 # Stack before copy: destination, source. strlen excludes the trailing NUL.
 proc('复制字节串',[ins('peek source','488b0c24'),*call('strlen'),ins('include terminator','448d4001'),
  *E('pop rdx','pop rcx'),*call('memmove'),*E('push rax')])
 proc('写字串调用',[adv,take('('),C('表达式'),If(Not(eq(kind,'cp80')),[fail('E801 需要可写目标缓冲区')]),
  If(eq(f,'strcat'),[ins('peek destination','488b0c24'),*call('strlen'),ins('append at terminator','488b0c244801c850')]),
  take(','),C('字串库参数'),take(')'),If(ok,[C('复制字节串'),If(eq(f,'strcat'),E('pop rax')),setv('结果类型','cp80')])],'函数')
