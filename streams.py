"""Stream and decimal conversion blocks for the console subset."""
def install_streams(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def branch(cc,s):return C('分支',cc,{'ge':'0f8d','g':'0f8f','l':'0f8c','b':'0f82','a':'0f87','o':'0f80'}[cc],lab(s))
 proc('空行变量',[*eat('std','::','string'),C('文本缓冲'),loop(Not(isT(',')),adv,C('文本缓冲')),take(';')])
 proc('文本缓冲',[C('动态声明','string')])
 proc('异常区',[adv,add('异常出口',lab('F')),C('复合语句'),pop('异常出口'),jump('E'),mark('F'),*eat('catch','(','const','std','::','exception','&',')'),C('复合语句'),mark('E')],'编号')
 def errorjump(cc):return C('分支','conversion error',cc,item('异常出口'))
 proc('解析数',[If(eq(size('异常出口'),0),[fail('stoi 需要 try/catch')]),*eat('stoi','('),C('表达式'),take(','),C('表达式'),take(')'),ins('address, text, pos, sign','41595831c94531c0'),mark('W'),ins('space','8a140880fa20'),jump('S','jz '),ins('tab','80fa09'),jump('S','jz '),ins('minus','80fa2d'),jump('M','jz '),ins('plus','80fa2b'),jump('B','jnz '),jump('P'),mark('M'),ins('negative','41b801000000'),mark('P'),ins('next','ffc1'),jump('B'),mark('S'),ins('skip','ffc1'),jump('W'),mark('B'),ins('save start and clear value','4189ca4531db'),mark('A'),ins('digit','0fb6140883ea3083fa09'),branch('a','D'),ins('accumulate','4d6bdb0a4901d3'),ins('check limit','4981fbffffff7f'),branch('g','L'),mark('N'),ins('next','ffc1'),jump('A'),mark('L'),ins('allow INT_MIN','4585c0'),errorjump('0f84'),ins('check INT_MIN','ba000000804939d3'),errorjump('0f87'),jump('N'),mark('D'),ins('digits required','4439d1'),errorjump('0f84'),ins('used and value','4189094489d84585c0'),jump('E','jz '),*E('neg eax'),mark('E'),*E('push rax'),setv('结果类型','int')],'编号')
 proc('末尾非空',[*eat('find_last_not_of','('),If(Not(eq(t,'" \\t\\r"')),[fail('只支持空格制表符回车')]),adv,take(')'),ins('start at -1','5a31c9b8ffffffff'),mark('A'),ins('end','448a040a4584c0'),jump('E','jz '),*[v for code in ['20','09','0d'] for v in (ins('whitespace','4180f8'+code),jump('N','jz '))],ins('last index','89c8'),mark('N'),ins('advance','ffc1'),jump('A'),mark('E'),*E('push rax'),setv('结果类型','int')],'编号')
 proc('整数文本',[adv,take('('),C('表达式'),take(')'),C('分配区',16),ins('last byte','488d480fc60100584189c085c0'),branch('ge','A'),*E('neg eax'),mark('A'),ins('div10','31d241b90a00000041f7f180c23048ffc9881185c0'),jump('A','jnz '),ins('negative','4585c0'),branch('ge','E'),ins('minus','48ffc9c6012d'),mark('E'),ins('push text','51'),If(isT('.'),eat('.','c_str','(',')')),setv('结果类型','string')],'编号')
 proc('拼接',[If(eq(V('COFF开关'),1),[C('动态拼接')],[fresh,C('拼接体',label)])])
 proc('拼接体',[C('分配区',256),ins('two strings','5a59504989c04531c9'),*[v for k,e in [('A','B'),('C','D')] for v in (mark(k),ins('limit','4181f9ff000000'),branch('ge','E'),ins('get byte','8a0184c0'),jump(e,'jz '),ins('copy','4388040848ffc141ffc1'),jump(k),mark(e),ins('switch source','4889d1'))],mark('E'),ins('terminate','43c6040800'),setv('结果类型','string')],'编号')

 # One-argument decimal stoi. Reject missing digits and out-of-range values
 # through the runtime error exit instead of wrapping a signed int.
 def invalid89(cc,op):return C('分支',cc,op,'containerFault')
 proc('十进制取整',[*eat('stoi','('),C('表达式'),If(Not(eq(kind,'string')),[fail('E933 stoi 需要字符串')]),take(')'),
  ins('text and sign','5831c94531c0'),mark('W'),ins('space','0fb6140883fa20'),jump('S','jz '),ins('before tab','83fa09'),branch('b','P'),ins('through CR','83fa0d'),branch('a','P'),mark('S'),ins('advance past space','ffc1'),jump('W'),
  mark('P'),ins('minus','83fa2d'),jump('M','jz '),ins('plus','83fa2b'),jump('B','jnz '),jump('I'),mark('M'),ins('negative','41b801000000'),mark('I'),ins('advance past sign','ffc1'),
  mark('B'),ins('save start and clear value','4189ca4531db'),mark('A'),ins('digit','0fb6140883ea3083fa09'),branch('a','D'),ins('accumulate','4d6bdb0a4901d3'),ins('check limit','4981fbffffff7f'),branch('g','L'),mark('N'),ins('next','ffc1'),jump('A'),
  mark('L'),ins('allow INT_MIN','4585c0'),invalid89('jz ','0f84'),ins('check INT_MIN','ba000000804939d3'),invalid89('ja ','0f87'),jump('N'),mark('D'),ins('require digits','4439d1'),invalid89('jz ','0f84'),ins('value and sign','4489d84585c0'),jump('E','jz '),*E('neg eax'),mark('E'),*E('push rax'),setv('结果类型','int')],'编号')
