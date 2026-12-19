"""Emit a getline loop using the existing dynamic string descriptor and Win64 CRT."""
def install_lines86(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 obj=arg('对象')
 proc('整行语句',[C('查名字',at(4)),If(eq(item('类型',slot),'stream'),[C('串流分割')],[C('表达式'),*E('pop rax'),take(';')])])
 proc('读整行',[*eat('getline','('),If(isT('std'),eat('std','::')),If(isT('cin'),[adv,C('行目标',0,q)],
  [C('查变量',t),If(Not(anyof(item('类型',slot),['ifstream','fstream'])),[fail('E861 getline 需要输入流')]),adv,C('行目标',slot,q)]),take(')'),setv('结果类型','bool')],'编号')
 proc('行目标',[take(','),C('查变量',t),C('检查写入',slot),If(Not(eq(item('类型',slot),'heap:string')),[fail('E862 getline 需要可写 string')]),
  adv,If(ok,[C('行循环',a,slot,q)])],'值','编号')
 state=plus(a,1);scratch=plus(a,2)
 duplex=eq(item('类型',a),'fstream')
 def streamop(data,legacy):return If(duplex,[access('reference',a),ins('stream field',data)],[legacy])
 # Reset length without losing capacity. EOF succeeds once for an unterminated final line.
 proc('行循环',[access('address',obj),ins('clear line and terminator','c7400800000000488b00c60000'),
  If(eq(a,0),E('save and align stack','xor ecx, ecx','call fflush','restore stack'),[
   streamop('8b4008',access('load',state)),*E('test eax, eax'),jump('N','jz '),streamop('488b00',access('reference',a)),ins('guard closed stream','4885c0'),jump('N','jz ')]),
  mark('A'),If(eq(a,0),[*E('save and align stack','call getchar','restore stack'),ins('end of stdin','83f8ff'),jump('F','jz ')],[
   streamop('488b00',access('reference',a)),ins('file handle','4989c1'),streamop('488d4010',access('address',scratch)),ins('one byte','4889c1ba0100000041b801000000'),
   *E('save and align stack','call fread','restore stack','cmp eax, 1'),jump('F','jnz '),streamop('488d4010',access('address',scratch)),ins('unsigned byte','0fb600')]),
  ins('line feed','83f80a'),jump('D','jz '),*E('push rax'),C('追加元素',obj,'heap:string'),jump('A'),
  mark('F'),If(And(Not(eq(a,0)),duplex),[access('reference',a),ins('end of file','c7400c01000000')]),access('address',obj),ins('any bytes','83780800'),jump('Y','jnz '),mark('N'),*E('xor eax, eax'),jump('E'),
  mark('D'),access('address',obj),ins('size before newline','8b480885c9'),jump('Y','jz '),
  ins('CR before LF','488b00ffc9803c080d'),jump('Y','jnz '),ins('trim CR','c6040800'),access('address',obj),ins('update size','894808'),
  mark('Y'),ins('line available','b801000000'),mark('E'),If(Not(eq(a,0)),[If(duplex,[*E('push rax'),access('reference',a),ins('update stream status','5989480889c8')],[access('store',state)])]),*E('push rax')],'值','对象','编号')
