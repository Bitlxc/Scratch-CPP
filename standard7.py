"""SB3 lowering for header guards, bounded streams, record vectors, and nested iteration."""
def install_standard(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def imm(op,h,x):return [C('小端32',x),ins(op,disp(h))]
 proc('包含基名',[If(has(a,'/'),[setv('文件名',''),setv('基名位',1),repeat(length(a),If(eq(char(a,V('基名位')),'/'),[setv('文件名','')],[append('文件名',char(a,V('基名位')))]),inc('基名位'))])],'值')
 proc('保护宏',[adv,If(isT('endif'),[adv],[If(isT('ifndef'),[add('保护名',nextT)],[If(eq(index('保护名',nextT),0),[fail('只支持头文件保护宏')])]),inc('游标',2)])])
 proc('简单转换',[adv,*eat('>','('),C('表达式'),take(')'),C('标量转换',a)],'值')
 proc('标准返回类型',[*eat('std','::'),If(isT('string'),[adv,setv('标准类型','string')],[*eat('vector','<','std','::','pair','<','int',',','int'),If(isT('>>'),[adv],eat('>','>')),setv('标准类型','pairs')])])
 proc('局部向量',[C('标准返回类型'),C('绑定','seq:pair',0),take(';'),inc('占用',8),node('data_replaceitemoflist',dict(INDEX=size(sym),ITEM=used),L('偏移')),access('address',size(sym)),ins('empty vector','31c948890848894808')])
 proc('返回列表',[C('相对寻址','vector return slot','488d15',0x1500),ins('move pair vector','488b0848890a488b480848894a084889d0')])
 proc('临时列表查询',[*eat('.','empty','(',')'),*E('pop rax'),ins('retain size and data','8b480851488b08'),*E('save and align stack','call free','restore stack'),ins('test previous size','5885c00f94c00fb6c050'),setv('结果类型','bool')])
 proc('遍历行值',[*eat('for','('),adv,C('进作用域'),C('绑定','int',0),take(':'),C('查变量',t),C('行值循环',slot,q),C('出作用域')],'编号')
 proc('行值循环',[adv,take(')'),add('跳出边界',size(sym)),add('循环出口',lab('E')),add('继续边界',size(sym)),add('继续位置',lab('U')),inc('占用',8),add('迭代偏移',minus(0,used)),*imm('index=0','31c08985',item('迭代偏移')),mark('A'),*imm('index','8b8d',item('迭代偏移')),*imm('extent','81f9',item('列宽',a)),jump('E','jz '),access('reference',a),ins('read row item','8b0488'),access('store',size(sym)),body,mark('U'),*imm('advance','ff85',item('迭代偏移')),jump('A'),mark('E'),pop('迭代偏移'),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],'值','编号')
 proc('新串流',[*eat('std','::','stringstream'),C('绑定','stream',0),If(isT('('),[adv,C('表达式'),take(')'),*E('pop rax')],[C('分配区',256),ins('clear stream','c60000')]),access('wide',size(sym)),take(';')])
 proc('流追加',[C('查变量',t),If(Not(eq(item('类型',slot),'stream')),[fail('需要输出流')]),adv,C('插入流',slot),take(';')])
 proc('插入流',[loop(Not(isT('<<')),adv,C('加减'),access('reference',a),*E('pop rdx'),If(eq(kind,'string'),[ins('delimiter','0fb612')]),ins('append byte','31c9803c08007404ffc1ebf681f9ff0000007308881408c644080100'))],'值')
 proc('返回文本',[C('相对寻址','stream output buffer','488d15',0x1400),ins('copy through nul','31c9448a04084488040affc14584c075f14889d0')])
 proc('串流分割',[*eat('std','::','getline','('),C('查变量',t),adv,take(','),C('提取字段',slot),*eat(')',';')])
 proc('提取字段',[C('查变量',t),C('检查写入',slot),If(Not(eq(item('类型',slot),'heap:string')),[fail('E862 getline 需要可写 string')]),
  If(ok,[C('分隔到文本',a,slot)])],'值')
 dest=arg('对象')
 proc('分隔到文本',[access('reference',a),*E('mov rcx, rax','save and align stack','call strlen','restore stack','mov rcx, rax'),
  fresh,C('保留容量',dest,'heap:string',label),adv,If(isT(','),[adv,C('字符常量'),*E('pop rcx')],[ins('newline','b90a000000')]),
  access('reference',dest),ins('destination','4889c2'),access('reference',a),fresh,C('流复制',label),access('wide',a),
  access('address',dest),ins('set field length','44894008')],'值','对象')
 proc('流复制',[ins('index','4531c0'),mark('A'),ins('read','448a084584c9'),jump('E','jz '),ins('delimiter','48ffc04138c9'),jump('E','jz '),ins('copy byte','46880c0241ffc0'),jump('A'),mark('E'),ins('nul','42c6040200')],'编号')
