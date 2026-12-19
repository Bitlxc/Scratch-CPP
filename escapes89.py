"""Decode C++ literal escapes into UTF-8 byte strings using Scratch operations."""
def install_escapes89(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 j=V('字位');c=char(a,j);n=V('转义值');k=V('转义位');digits='0123456789abcdef'
 div=math('divide');mod=math('mod')
 def floor(x):return node('operator_mathop',{'NUM':x},{'OPERATOR':['floor',None]})
 def shift(x,bits):return floor(div(x,2**bits))
 def byte(x):return append('串编码',cat(char(digits,plus(1,shift(x,4))),char(digits,plus(1,mod(x,16)))))
 def tail(bits):return byte(plus(128,mod(shift(n,bits),64)))
 def flush():return [If(gt(length(V('字符串')),0),[append('串编码',node('localio_utf8',dict(TEXT=V('字符串')))),setv('字符串','')])]
 proc('字面量编码',[setv('串编码',''),C('追加字面编码',a),append('串编码','00')],'值')
 proc('追加字面编码',[setv('字位',2),setv('字符串',''),loop(Not(lt(j,length(a))),
  If(eq(c,'\\'),[inc('字位'),*choose(*[x for sym,code in [('n',10),('r',13),('t',9),('e',27),('a',7),('b',8),('f',12),('v',11),('\\',92),('"',34),("'",39),('?',63)] for x in (exact(c,sym),[append('字符串',chr(code))])],
   one(c,'01234567'),[*flush(),C('八进制转义',a)],exact(c,'x'),[*flush(),C('十六进制转义',a)],exact(c,'u'),[*flush(),C('通用转义',a)],[fail('不支持的转义')])],
  [append('字符串',c)]),inc('字位')),*flush()],'值')
 proc('八进制转义',[setv('转义值',0),setv('转义位',0),loop(Or(eq(k,3),Not(one(c,'01234567'))),setv('转义值',plus(mul(n,8),c)),inc('字位'),inc('转义位')),inc('字位',-1),If(gt(n,255),[fail('E918 八进制转义超过一个字节')],[byte(n)])],'值')
 proc('十六进制转义',[
  inc('字位'),setv('转义值',0),
  If(Not(one(c,digits+'ABCDEF')),[fail('E955 十六进制转义缺少数字')]),
  loop(Not(one(c,digits+'ABCDEF')),
   setv('转义位',0),loop(Or(eq(k,16),eq(c,char(digits,plus(1,k)))),inc('转义位')),
   setv('转义值',plus(mul(n,16),k)),If(gt(n,255),[fail('E956 十六进制转义超过一个字节')]),inc('字位')),
  inc('字位',-1),byte(n)],'值')
 proc('通用转义',[setv('转义值',0),repeat(4,inc('字位'),setv('转义位',0),loop(Or(eq(k,16),eq(c,char(digits,plus(1,k)))),inc('转义位')),If(eq(k,16),[fail('E919 需要四位十六进制编码')]),setv('转义值',plus(mul(n,16),k))),
  *choose(lt(n,128),[byte(n)],lt(n,2048),[byte(plus(192,shift(n,6))),tail(0)],And(gt(n,55295),lt(n,57344)),[fail('E919 无效 Unicode 代理项')],[byte(plus(224,shift(n,12))),tail(6),tail(0)])],'值')
