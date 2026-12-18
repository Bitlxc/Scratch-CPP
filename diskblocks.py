"""Emit real Win64 CRT calls for a restricted integer stream grammar."""
def install_disk(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def load(i):return access('reference',i)
 def flag(i):return access('load',plus(i,1))
 def storeflag(i):return access('store',plus(i,1))
 def rdx(addr):return C('相对寻址','lea rdx, [format]','488d15',addr)
 def addflag():return [add(sym,'@io'),add('类型','int'),add('引用',0),add('行数',1),add('维数',0),add('列宽',1),inc('占用',8),add('偏移',used),If(gt(used,2048),[fail('文件句柄空间不足')])]
 proc('文件声明',[If(isT('std'),eat('std','::')),C('打开流',t)])
 proc('打开流',[adv,add('文件名表',cat(V('函数标记'),':',t)),C('绑定',typ,0),*addflag(),take('('),If(Not(eq(char(t),quote)),[fail('需要存档文件名常量')]),C('路径检查',t),C('字符串常量',t),ins('filename to rcx','4889d1'),adv,*eat(')',';'),If(eq(typ,'ifstream'),[rdx(0x1700)],[rdx(0x1704)]),*E('call fopen'),access('wide',minus(size(sym),1)),ins('file opened','4885c00f95c00fb6c0'),storeflag(minus(size(sym),1))],'类型名')
 proc('路径检查',[setv('字位',2),If(Or(lt(length(a),7),gt(length(a),54)),[fail('需要短文件名和 .sav 后缀')]),loop(Not(lt(V('字位'),minus(length(a),4))),If(Not(one(char(a,V('字位')),letter+digit+'-')),[fail('存档名只允许字母数字和下划线')]),inc('字位')),If(Not(exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.sav')),[fail('只允许 .sav 文件')])],'值')
 proc('资源路径',[setv('字位',2),If(Or(lt(length(a),7),gt(length(a),54)),[fail('需要短资源文件名')]),loop(Not(lt(V('字位'),minus(length(a),4))),If(Not(one(char(a,V('字位')),letter+digit+'-')),[fail('存档名只允许字母数字和下划线')]),inc('字位')),If(Not(Or(exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.bmp'),exact(cat(char(a,minus(length(a),4)),char(a,minus(length(a),3)),char(a,minus(length(a),2)),char(a,minus(length(a),1))),'.map'))),[fail('只允许 .bmp 和 .map')])],'值')
 proc('文件状态',[If(isT('.'),eat('.','good','(',')')),flag(a),*E('push rax'),setv('结果类型','bool')],'值')
 proc('文件动作',[adv,If(isT('.'),[*eat('.','close','(',')'),fresh,C('关流',a,label)],[loop(isT(';'),fresh,C('文件一项',a,label))]),take(';')],'值')
 proc('关流',[load(a),ins('if open','4885c0'),jump('E','jz '),ins('handle','4889c1'),*E('call fclose','test eax, eax','sete al','movzx eax, al'),ins('retain earlier errors','89c1'),flag(a),*E('and eax, ecx'),storeflag(a),*E('xor eax, eax'),access('wide',a),mark('E')],'值','编号')
 proc('文件一项',[flag(a),*E('test eax, eax'),jump('E','jz '),load(a),ins('stream guard','4885c0'),jump('E','jz '),If(eq(item('类型',a),'ofstream'),[take('<<'),C('加减'),*E('pop rax'),ins('integer to r8d','4189c0'),rdx(0x1708),load(a),ins('handle','4889c1'),*E('call fprintf','test eax, eax','setg al','movzx eax, al')],[take('>>'),C('查变量',t),If(Not(eq(item('类型',slot),'int')),[fail('仅支持整数文件输入')]),adv,If(isT('['),[C('寻址',slot),*E('pop rax')],[access('address',slot)]),ins('destination to r8','4989c0'),rdx(0x16ec),load(a),ins('handle','4889c1'),*E('call fscanf','cmp eax, 1','sete al','movzx eax, al')]),storeflag(a),mark('E')],'值','编号')
