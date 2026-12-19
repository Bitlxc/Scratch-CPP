"""Scratch procedures emitting x64 for byte-string searches and ASCII transforms."""
def install_text87(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 obj=arg('对象')
 def branch(cc,s):return C('分支',cc,{'ja ':'0f87','jbe ':'0f86','jae ':'0f83','jb ':'0f82'}[cc],lab(s))
 def number():return [C('表达式'),If(Not(anyof(kind,['int','bool','char','size_t'])),[fail('E871 需要整数下标')])]
 def result(k):return [*E('push rax'),setv('结果类型',k)]
 def span():return [access('address',obj),ins('push pointer and length','8b4808488b005051')]
 proc('文本查询',choose(isT('compare'),[C('字串顺序比较',obj,q)],isT('c_str'),[*eat('c_str','(',')'),access('reference',obj),*result('cstr')],
  isT('at'),[*eat('at','('),*number(),take(')'),access('address',obj),ins('check string index','593b4808'),C('分支','jae ','0f83','inputEnd'),ins('byte at index','488b000fb60408'),*result('char')],
  isT('find'),[C('查子串',obj,q)],
  isT('substr'),[C('文本切片',obj,q),If(isT('.'),[adv,fresh,C('视图查询',label)],[C('物化切片')])],
  [*span(),fresh,C('视图查询',label)]),'对象','编号')
 # A chained query consumes the view directly. Otherwise return an owned copy.
 proc('物化切片',[ins('length with terminator','488b0c2448ffc1'),*E('save and align stack','call malloc','restore stack'),
  ins('allocated slice','4885c0'),C('分支','jz ','0f84','containerFault'),
  ins('count source destination','41585a4889c142c6040100'),*E('save and align stack','call memmove','restore stack','push rax'),setv('结果类型','slice89')])
 proc('释放切片',[*E('pop rcx','save and align stack','call free','restore stack')])
 proc('文本切片',[*eat('substr','('),If(isT(')'),E('xor eax, eax','push rax'),number()),
  If(isT(','),[adv,*number()],[ins('unspecified length','b8ffffffff50')]),take(')'),access('address',obj),
  ins('count, offset, length','5a59448b4008'),C('裁剪切片',q)],'对象','编号')
 proc('裁剪切片',[ins('validate start','4139c8'),C('分支','jb ','0f82','inputEnd'),ins('remaining length','4129c84439c2'),branch('jbe ','C'),ins('clip count','4489c2'),mark('C'),ins('slice base and length','488b004801c85052')],'编号')
 proc('元素切片',[*eat('substr','('),If(isT(')'),E('xor eax, eax','push rax'),number()),
  If(isT(','),[adv,*number()],[ins('unspecified length','b8ffffffff50')]),take(')'),ins('element pointer','488b4c2410'),*E('save and align stack','call strlen','restore stack'),
  ins('count offset and address of source','4189c05a594889e0'),C('裁剪切片',q),ins('remove original element','5a594883c4085152'),C('物化切片')],'编号')
 proc('视图查询',choose(anyof(t,['size','length']),[adv,*eat('(',')'),ins('drop slice pointer','5859'),*result('int')],
  isT('find_last_of'),[*eat('find_last_of','('),C('表达式'),If(Not(eq(kind,'char')),[fail('E872 反向查询需要字符')]),take(')'),
   ins('target, length, base','5a5958'),mark('A'),ins('remaining','85c9'),jump('N','jz '),ins('previous byte','ffc9440fb604084139d0'),jump('A','jnz '),ins('match index','89c8'),jump('E'),mark('N'),ins('not found','b8ffffffff'),mark('E'),*result('int')],
  [fail('E873 切片后需要 size、length 或 find_last_of')]),'编号')
 proc('查子串',[*eat('find','('),C('表达式'),If(eq(kind,'char'),[C('寻找字节',obj,q)],[C('寻找字串',obj,q)])],'对象','编号')
 proc('寻找字节',[If(isT(','),[adv,*number()],E('xor eax, eax','push rax')),take(')'),access('address',obj),
  ins('start, wanted byte, bound, base','595a448b4008488b00'),mark('A'),ins('end of range','4439c1'),branch('jae ','N'),ins('test current byte','440fb60c084139d1'),jump('F','jz '),ins('next byte','ffc1'),jump('A'),mark('N'),ins('npos','b9ffffffff'),mark('F'),ins('index','89c8'),*result('int')],'对象','编号')
 proc('寻找字串',[If(Not(anyof(kind,['cp80','string','cstr'])),[fail('E874 find 需要字符串')]),
  If(isT(','),[adv,*number()],E('xor eax, eax','push rax')),take(')'),access('address',obj),
  ins('start, needle, check size','595a3b4808'),branch('ja ','N'),ins('base, candidate','4989d0488b004889ca4889c189d0'),
  # RCX = haystack, R8 = needle, EAX = start, EDX = matched prefix.
  mark('A'),ins('candidate address and matched length','4c8d0c0131d2'),mark('B'),
  ins('needle byte','450fb614104585d2'),jump('E','jz '),ins('text byte','450fb61c114539d3'),jump('M','jnz '),ins('extend match','ffc2'),jump('B'),
  mark('M'),ins('end of text','4585db'),jump('N','jz '),ins('next candidate','ffc0'),jump('A'),mark('N'),ins('not found','b8ffffffff'),mark('E'),*result('int')],'对象','编号')
 proc('十进制文本',[If(isT('std'),eat('std','::')),*eat('atoi','('),C('表达式'),take(')'),If(Not(anyof(kind,['cp80','string','cstr'])),[fail('E875 atoi 需要字符串')]),
  ins('source, total, sign','5931c04531c0'),mark('W'),ins('skip space','0fb61183fa20'),jump('S','jz '),ins('below tab','83fa09'),branch('jb ','P'),ins('through CR','83fa0d'),branch('ja ','P'),mark('S'),ins('skip byte','48ffc1'),jump('W'),
  mark('P'),ins('negative','83fa2d'),jump('M','jz '),ins('positive','83fa2b'),jump('D','jnz '),jump('I'),mark('M'),ins('mark negative','41b801000000'),mark('I'),ins('advance','48ffc1'),
  mark('D'),ins('decimal digit','0fb61183ea3083fa09'),branch('ja ','F'),ins('accumulate','6bc00a01d048ffc1'),jump('D'),mark('F'),ins('sign','4585c0'),jump('E','jz '),*E('neg eax'),mark('E'),*result('int')],'编号')
 proc('字符变换',[*eat('transform','('),C('查变量',t),C('检查写入',slot),If(Not(eq(item('类型',slot),'heap:string')),[fail('E876 需要可写 string')]),C('原地变换',slot,q)],'编号')
 proc('原地变换',[adv,*eat('.','begin','(',')',','),take(item(sym,obj)),*eat('.','end','(',')',','),take(item(sym,obj)),*eat('.','begin','(',')',','),
  If(isT('std'),[adv]),If(isT('::'),[adv]),If(Not(anyof(t,['tolower','toupper'])),[fail('E877 需要大小写转换函数')]),
  *E('xor eax, eax'),mark('A'),ins('index','89c1'),access('address',obj),ins('finished','3b4808'),branch('jae ','E'),ins('preserve destination, byte argument','488b004801c851500fb608'),
  *E('save and align stack'),If(isT('tolower'),E('call tolower'),E('call toupper')),*E('restore stack'),ins('store byte and advance','5a880258ffc0'),jump('A'),mark('E'),adv,*eat(')',';')],'对象','编号')
 proc('错误流',[If(isT('std'),eat('std','::')),take('cerr'),loop(Not(isT('<<')),adv,If(isT('std'),eat('std','::')),If(isT('endl'),[adv,C('字符串常量','"\\n"'),ins('push newline','52')],[C('加减'),If(Not(anyof(kind,['string','cp80','cstr'])),[fail('E878 cerr 需要文本')])]),
  *E('save and align stack','call __iob_func','restore stack'),ins('stderr and argument','488d48604158'),C('相对寻址','stderr format','488d15',0x16e8),*E('call fprintf')),take(';')])

 # The range overload compares only the clipped span; no NUL write into the source.
 proc('字串顺序比较',[*eat('compare','('),C('表达式'),If(isT(','),[
  If(Not(anyof(kind,['int','char','size_t'])),[fail('E920 compare 起点需要整数')]),adv,*number(),take(','),C('表达式'),
  If(Not(anyof(kind,['string','cstr','cp80'])),[fail('E921 compare 需要文本')]),take(')'),access('address',obj),
  ins('right, count, start, size','41585a59448b48084139c9'),C('分支','jb ','0f82','containerFault'),
  ins('clip remaining bytes','4129c94439ca'),branch('jbe ','C'),ins('use remaining bytes','4489ca'),mark('C'),
  ins('base plus start','488b004801c131c0'),mark('A'),ins('get right byte','450fb61085d2'),jump('N','jz '),
  ins('compare unsigned bytes','0fb6014439d0'),jump('N','jnz '),ins('end marker','85c0'),jump('E','jz '),
  ins('advance both strings','48ffc149ffc0ffca31c0'),jump('A'),mark('N'),ins('difference','4429d0'),mark('E')],
  [If(Not(anyof(kind,['string','cp80','cstr'])),[fail('E921 compare 需要文本')]),take(')'),access('reference',obj),*E('pop rdx','mov rcx, rax','save and align stack','call strcmp','restore stack')]),*result('int')],'对象','编号')
