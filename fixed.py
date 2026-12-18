"""Scalar fixed arrays, range iteration, and stable sorting with an inline binary comparator."""
def install_fixed(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def imm(text,h,x):return [C('小端32',x),ins(text,disp(h))]
 def repl(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 countA=V('定长元素');it=V('全局序号');base=V('排序槽')
 proc('定长类型',[*eat('std','::','array','<','int',','),C('模板长度'),setv('定长元素',V('模板数')),If(gt(countA,64),[fail('定长数组上限64')]),take('>')])
 proc('定长函数',[inc('游标',-1),setv('返回数量',countA),C('函数',f,'fixed')],'函数')
 proc('局部定长',[C('定长类型'),C('绑定','int',0),inc('占用',mul(countA,4)),If(gt(used,2048),[fail('数组越界')]),repl('偏移',size(sym),used),repl('维数',size(sym),1),repl('列宽',size(sym),countA),If(isT('{'),[C('数组初值',size(sym),countA)]),take(';')])
 # One 256-byte return slot and one 256-byte global in .idata; caller copies immediately.
 proc('返回数组',[C('相对寻址','array result','488d15',0x1200),*imm('count','b9',V('返回数量')),ins('copy array result','448b4488fc4489448afce2f44889d0')])
 proc('定长全局',[adv,C('定长类型'),If(gt(size('全局数组'),0),[fail('仅支持单个全局定长数组')]),add('全局数组',t),add('全局长度',countA),adv,take('='),add('全局构造',t),adv,*eat('(',')',';')])
 proc('全局数组初始化',[If(gt(size('全局数组'),0),[C('分支','call ','e8',cat('fn:',item('全局构造'),'/0')),C('相对寻址','global array','488d15',0x1300),*imm('count','b9',item('全局长度')),ins('copy global','448b4488fc4489448afce2f4')])])
 proc('全局读取',[adv,C('相对寻址','global array','488d05',0x1300),*E('push rax'),If(isT('['),[adv,C('表达式'),take(']'),ins('load global element','59588b048850')]),setv('结果类型','int')],'值')
 proc('整数遍历',[*eat('for','(','int'),C('进作用域'),C('绑定','int',0),take(':'),If(eq(index('全局数组',t),0),[fail('需要全局定长数组')]),adv,take(')'),add('跳出边界',size(sym)),add('循环出口',lab('E')),add('继续边界',size(sym)),add('继续位置',lab('U')),inc('占用',8),add('迭代偏移',minus(0,used)),*imm('index=0','31c08985',item('迭代偏移')),mark('A'),*imm('load iterator','8b8d',item('迭代偏移')),*imm('compare extent','81f9',item('全局长度')),jump('E','jz '),C('相对寻址','global array','488d05',0x1300),ins('read element','8b0488'),access('store',size(sym)),body,mark('U'),*imm('next index','ff85',item('迭代偏移')),jump('A'),mark('E'),pop('迭代偏移'),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界'),C('出作用域')],'编号')
 proc('稳定排序',[*eat('std','::','stable_sort','('),C('查变量',t),setv('排序槽',slot),adv,*eat('.','begin','(',')',','),take(item(sym,base)),*eat('.','end','(',')',',','[',']','(','int'),C('进作用域'),C('绑定','int',0),*eat(',','int'),C('绑定','int',0),*eat(')','{','return'),fresh,C('相邻交换',label),*eat(';','}',')',';'),C('出作用域')])
 # Compare adjacent elements with the user's expression; only swap on strict inversion.
 proc('相邻交换',[inc('占用',8),*imm('number of passes','b8',minus(item('列宽',base),1)),*imm('save pass','8985',minus(0,used)),mark('A'),*imm('reset cursor','31c08985',minus(4,used)),mark('B'),access('address',base),*imm('load cursor','8b8d',minus(4,used)),ins('pair','8b14888b448804'),access('store',minus(size(sym),1)),ins('left','89d0'),access('store',size(sym)),C('表达式'),*E('pop rax','test eax, eax'),jump('N','jz '),access('address',base),*imm('load cursor','8b8d',minus(4,used)),ins('swap adjacent','8b148887548804891488'),mark('N'),*imm('increment cursor','ff85',minus(4,used)),*imm('load cursor','8b85',minus(4,used)),*imm('compare pass','3b85',minus(0,used)),jump('B','jnz '),*imm('next pass','ff8d',minus(0,used)),jump('A','jnz ')],'编号')
