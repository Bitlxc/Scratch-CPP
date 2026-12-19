"""Scratch-generated narrow-character iterators and classic locale classification."""
def install_iterators89(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 proc('字符迭代声明',[If(isT('std'),eat('std','::')),*eat('string','::','iterator'),C('绑定','charit89',0),take('='),C('表达式'),
  If(Not(eq(kind,'cp80')),[fail('E925 需要字符串字符迭代器')]),*E('pop rax'),access('wide',size(sym))])
 proc('字符串迭代端点',[access('address',a),If(isT('end'),[ins('past final character','8b4808488b004801c8')],[ins('first character','488b00')]),adv,*eat('(',')'),*E('push rax'),setv('结果类型','cp80')],'值')
 proc('区域字符分类',[adv,take('('),C('表达式'),If(Not(anyof(kind,['int','char'])),[fail('E926 字符分类需要整数或字符')]),
  If(isT(','),[adv,C('查变量',t),If(Not(eq(item('类型',slot),'locale89')),[fail('E927 需要默认 locale 对象')]),adv]),take(')'),
  If(eq(a,'isalpha'),[*E('pop rcx','save and align stack','call isalpha','restore stack','test eax, eax','setne al','movzx eax, al')],
   [ins('unsigned digit range','5883e83083f8090f96c00fb6c0')]),*E('push rax'),setv('结果类型','bool')],'值')

 # An iterator is the address of the eight-byte element slot. Keep all address
 # arithmetic wide; only the difference of two positions is a signed integer.
 def check_iter():return If(Not(eq(kind,'sit89')),[fail('E928 需要字符串向量迭代器')])
 proc('文本位置声明',[adv,*eat('::','iterator'),C('绑定','sit89',0),C('位置赋值',size(sym))])
 proc('位置赋值',[If(anyof(t,['++','--']),[access('reference',a),If(isT('++'),[ins('next string slot','4883c008')],[ins('previous string slot','4883e808')]),adv],
  [take('='),C('表达式'),check_iter(),*E('pop rax')]),access('wide',a)],'值')
 proc('移动文本位置',[If(isT('std'),eat('std','::')),*eat('advance','('),C('查变量',t),If(Not(eq(item('类型',slot),'sit89')),[fail('E928 需要字符串向量迭代器')]),C('检查写入',slot),C('位置偏移',slot)])
 proc('位置偏移',[adv,take(','),C('表达式'),take(')'),If(Not(anyof(kind,['int','char','size_t'])),[fail('E929 迭代距离需要整数')]),access('reference',a),ins('signed slot displacement','594863c9488d04c8'),access('wide',a)],'值')
 proc('文本位置运算',choose(And(eq(a,'sit89'),eq(kind,'sit89')),[If(anyof(b,['==','!=']),[C('比较地址',b)],
  [If(Not(eq(b,'-')),[fail('E930 迭代器只能比较或求差')]),ins('byte difference','59584829c8'),ins('stride eight','b908000000'),*E('cdq','idiv ecx','push rax'),setv('结果类型','int')])],
  And(eq(a,'sit89'),And(anyof(kind,['int','size_t']),anyof(b,['+','-']))),[*E('pop rcx','pop rax'),If(eq(b,'-'),[ins('backwards','f7d9')]),ins('offset slot','4863c9488d04c850'),setv('结果类型','sit89')],
  [fail('E930 不兼容的迭代器运算')]),'操作','值')
 proc('查找向量元素',[*eat('std','::','find','('),C('表达式'),check_iter(),take(','),C('表达式'),check_iter(),take(','),C('表达式'),
  If(Not(anyof(kind,['string','cstr','cp80'])),[fail('E931 字符串向量需要文本查找值')]),take(')'),
  mark('A'),ins('current and end','488b442410483b442408'),C('分支','jae ','0f83',lab('E')),
  ins('candidate and key','488b08488b1424'),*E('save and align stack','call strcmp','restore stack','test eax, eax'),jump('E','jz '),
  ins('advance slot','488344241008'),jump('A'),mark('E'),ins('keep matching position','4883c410'),setv('结果类型','sit89')],'编号')
