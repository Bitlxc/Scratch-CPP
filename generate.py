"""Generate the compiler's Scratch scripts. No source C++ is read by this generator."""
from sb3 import *
from functools import reduce
C=call
src=V('源码');pos=V('字符位置');ch=char(src,pos);nx=char(src,plus(pos,1));word=V('单词');idx=V('游标');t=item('Token',idx);err=V('错误');label=V('标签号');asm=V('汇编');slot=V('槽');sym='符号表';depth=V('作用域');a=arg('值');b=arg('操作');q=arg('编号')
def exact(x,y):return node('localio_same',dict(A=x,B=y))
def anyof(x,choices):return reduce(Or,[eq(x,k) for k in choices])
def isT(x):return eq(t,x)
def take(x):return C('匹配',x)
def fail(x):return C('报错',x)
from native import E, access, backend, codes
def eat(*ts):return [take(x) for x in ts]
def loop(stop,*body):return until(Or(Not(eq(err,'')),stop),*body)
def append(n,x):return setv(n,cat(V(n),x))
def one(c,chars):return And(gt(length(c),0),has(chars,c))
adv=inc('游标');step=inc('字符位置');end=gt(pos,length(src));bad=Not(eq(err,''));ok=eq(err,'');letter='_abcdefghijklmnopqrstuvwxyz';digit='0123456789';quote='"'
proc('报错',[If(ok,[C('诊断位置'),setv('错误',cat('Token ',idx,' 「',t,'」: ',a,' · ',V('诊断点')))])],'值')
proc('匹配',[If(exact(t,a),[adv],[fail(cat('需要 ',a))])],'值')
def ins(text,h):return C('指令',text,h)
def index(n,x):return node('data_itemnumoflist',dict(ITEM=x),L(n))
backend()
proc('扫描字符',[step,setv('单词',"'"),If(eq(ch,'\\'),[append('单词',ch),step,If(Not(one(ch,"nrt0\\'\"")),[fail('不支持的字符转义')])]),append('单词',ch),append('单词',"'"),step,If(Not(eq(ch,"'")),[fail('仅支持单个 ASCII 字符')]),step])
proc('扫描串',[setv('单词',quote),step,loop(Or(end,eq(ch,quote)),If(eq(ch,'\\'),[append('单词',ch),step]),append('单词',ch),step),If(end,[fail('字符串未闭合')]),append('单词',quote),step])
proc('连续字符',[loop(Not(one(ch,a)),append('单词',ch),step)],'值')
pairs=['&=','|=','^=','->','>>','++','--','<=','>=','==','!=','+=','-=','*=','/=','%=','<<','::','&&','||']
proc('分词一步',[setv('词起点',pos),setv('单词',''),*choose(And(exact(ch,'R'),eq(nx,quote)),[C('原始字面量')],one(ch,' \t\n\r'),[step],eq(cat(ch,nx),'//'),[loop(Or(end,eq(ch,'\n')),step)],eq(cat(ch,nx),'/*'),[inc('字符位置',2),loop(Or(end,eq(cat(ch,nx),'*/')),step),If(end,[fail('注释未闭合')]),inc('字符位置',2)],eq(ch,"'"),[C('扫描字符')],eq(ch,quote),[C('扫描串')],one(ch,letter),[C('连续字符',letter+digit)],one(ch,digit),[C('连续字符',digit),If(And(eq(ch,'.'),one(nx,digit)),[append('单词','.'),step,C('连续字符',digit)])],anyof(cat(ch,nx),pairs),[setv('单词',cat(ch,nx)),inc('字符位置',2)],[setv('单词',ch),step]),If(gt(length(word),0),[add('Token',word),add('词地址',V('词起点')),add('词源',src)])])
# stage4: resolve quoted project includes in the running VM, in lexical order.
proc('分词',[setv('预启用',1),setv('预起点',1),setv('预展开数',0),C('文件词流'),setv('游标',1),add('Token','<EOF>'),add('词地址',plus(length(src),1)),add('词源',src)])
# Conditional inclusion and macro expansion: preprocess81.py
proc('展开文件',[setv('文件名',''),setv('字位',2),node('control_repeat',dict(TIMES=minus(length(a),2),SUBSTACK=[append('文件名',char(a,V('字位'))),inc('字位')])),pop('Token'),pop('词地址'),pop('词源'),pop('Token'),pop('词地址'),pop('词源'),pop('Token'),pop('词地址'),pop('词源'),C('包含基名',V('文件名')),If(eq(index('单次包含',V('文件名')),0),[add('已读文件',V('文件名')),If(Or(gt(size('已读文件'),16),eq(V('文件名'),'main.cpp')),[fail('包含过多或循环引用')],[setv('源码',node('localio_read',dict(FILE=V('文件名')))),If(Not(eq(node('localio_error'),'')),[fail(node('localio_error'))],[C('文件词流')])])]),setv('源码',arg('父文件')),setv('字符位置',arg('断点'))],'值','父文件','断点')
proc('查名字',[setv('槽',size(sym)),until(Or(eq(slot,0),exact(item(sym,slot),a)),inc('槽',-1))],'值')
proc('查变量',[C('查名字',a),If(eq(slot,0),[fail(cat('未声明的变量 ',a))])],'值')
proc('进作用域',[add('边界',size(sym)),inc('作用域')])
proc('出作用域',[C('清除限定'),C('释放至',item('边界')),until(Not(gt(size(sym),item('边界'))),pop(sym),pop('类型'),pop('偏移'),pop('维数'),pop('列宽'),pop('引用'),pop('行数')),pop('边界'),inc('作用域',-1)])
nextT=item('Token',plus(idx,1))
def at(n):return item('Token',plus(idx,n))
def constid(x):return node('data_itemnumoflist',dict(ITEM=x),L('常量名'))
ascii_chars=''.join(chr(i) for i in range(32,127))
proc('字符常量',[If(eq(char(t,2),'\\'),choose(*[v for esc,code in [('n',10),('r',13),('t',9),('0',0),('\\',92),("'",39),('"',34)] for v in (exact(char(t,3),esc),[setv('字符码',code)])],[fail('字符转义无效')]),[C('普通字符码')]),C('立即数',V('字符码')),*E('push rax'),adv])
proc('普通字符码',[setv('字符码',32),until(Or(gt(V('字符码'),126),exact(char(t,2),char(ascii_chars,minus(V('字符码'),31)))),inc('字符码')),If(gt(V('字符码'),126),[fail('字符超出 ASCII 范围')])])
# User32 calls: only a null owner, string arguments and integer flags.
win_constants={'MB_OK':0,'MB_OKCANCEL':1,'MB_YESNOCANCEL':3,'MB_YESNO':4,'MB_ICONERROR':16,'MB_ICONQUESTION':32,'MB_ICONWARNING':48,'MB_ICONINFORMATION':64,'IDOK':1,'IDCANCEL':2,'IDYES':6,'IDNO':7}
from window21 import apis, constants, wide, install_window
win_constants.update(constants)
proc('窗口常量', [If(eq(constid('MB_OK'),0),[op for k,v in win_constants.items() for op in (add('常量名',k),add('常量值',v))])])
proc('消息框', [*eat('MessageBoxA','('),If(anyof(t,['NULL','nullptr','0']),[adv],[fail('消息框只支持空父窗口')]),take(','),C('表达式'),If(Not(eq(V('结果类型'),'string')),[fail('需要消息文本')]),take(','),C('表达式'),If(Not(eq(V('结果类型'),'string')),[fail('需要窗口标题')]),take(','),C('表达式'),If(Not(eq(V('结果类型'),'int')),[fail('需要整数标志')]),take(')'),ins('flags r9d, caption r8, message rdx','448b0c244c8b442408488b5424104883c418'),*E('xor ecx, ecx','save and align stack','call MessageBoxA','restore stack','push rax'),setv('结果类型','int')])
# Expression forms shared by standalone command-line programs.
proc('数值构造',[adv,take('('),C('表达式'),take(')'),If(Not(anyof(V('结果类型'),['char','bool','int','double'])),[fail('数值转换需要标量')]),If(eq(a,'char'),[C('标量转换','int'),ins('narrow to byte','580fb6c050'),setv('结果类型','char')],[C('标量转换',a)])],'值')
proc('自动标量',[adv,C('绑定','auto',0),If(gt(V('数组维数'),0),[fail('auto 仅支持单个标量')]),take('='),C('表达式'),If(Not(anyof(V('结果类型'),['int','char','bool','double'])),[fail('auto 初始化需要数值标量')]),node('data_replaceitemoflist',dict(INDEX=size(sym),ITEM=V('结果类型')),L('类型')),*E('pop rax'),access('wide',size(sym)),take(';')])
proc('写出字符',[If(isT('std'),eat('std','::')),*eat('cout','.','put','('),C('表达式'),*eat(')',';'),*E('pop rcx','call putchar')])
# Branches consume exactly one stack word. Shift the upper DWORD left once
# to discard only the binary64 sign, then OR the lower DWORD. Both zeros
# are false; subnormals, infinities and NaNs have non-zero magnitude bits.
proc('条件标志',[
 If(eq(V('结果类型'),'double'),[
  ins('load high half, discard sign','8b44240401c0'),
  ins('merge low half and pop double','8b0c244883c40809c8'),*E('test eax, eax')
 ],[*E('pop rax'),If(Or(anyof(V('结果类型'),['ptr','pptr','dptr','string','argv84','roargv89','cp80','cstr']),has(V('结果类型'),'rptr:')),[ins('test full pointer','4885c0')],E('test eax, eax'))])
])
proc('布尔化',[C('条件标志'),*E('setne al','movzx eax, al','push rax'),setv('结果类型','bool')])
# int* arithmetic and lvalues. Keep the address in a Win64 register even when
# the signed element index and the arithmetic result use 32-bit integers.
def intpointer(x):return anyof(x,['ptr','pptr'])
proc('指针偏移',[
 If(Not(anyof(V('结果类型'),['int','bool','char'])),[fail('指针偏移需要整数')]),
 *E('pop rcx','pop rax'),If(eq(b,'-'),[ins('negative offset','89ca31c929d1')]),
 ins('sign extend index','4863c9'),
 If(eq(a,'pptr'),[ins('offset int**','488d04c8')],[ins('offset int*','488d0488')]),*E('push rax'),setv('结果类型',a)
],'值','操作')
proc('指针算术',[
 *choose(And(intpointer(a),intpointer(V('结果类型'))),[
  If(Not(And(eq(b,'-'),eq(a,V('结果类型')))),[fail('指针相减需要相同类型')]),
  ins('difference in bytes','59584829c8'),If(eq(a,'pptr'),[ins('pointer size','b908000000')],[ins('integer size','b904000000')]),
  *E('cdq','idiv ecx','push rax'),setv('结果类型','int')],
  intpointer(a),[C('指针偏移',a,b)],
  [If(Not(And(eq(b,'+'),anyof(a,['int','bool','char']))),[fail('指针仅支持整数加法')]),ins('swap offset and base','58595051'),C('交换指针偏移',V('结果类型'))])
],'值','操作')
proc('交换指针偏移',[setv('结果类型','int'),C('指针偏移',a,'+')],'值')
proc('整数左值地址',[
 *choose(Or(eq(item('类型',a),'ref'),has(item('类型',a),'tplref:')),[access('reference',a),*E('push rax')],
  And(eq(item('类型',a),'ptr'),isT('[')),[access('reference',a),*E('push rax'),adv,C('表达式'),take(']'),C('指针偏移','ptr','+')],
  gt(item('维数',a),0),[C('寻址',a)],
  [access('address',a),*E('push rax')]),
 If(And(eq(item('类型',a),'ptr'),Not(eq(item('Token',minus(idx,1)),']'))),[setv('结果类型','pptr'),If(Or(gt(index('只读槽',a),0),gt(index('只读目标',a),0)),[fail('E509 暂不支持多层 const 指针')])],[setv('结果类型','ptr')]),setv('目标限定',plus(0,Or(gt(index('只读槽',a),0),gt(index('只读目标',a),0))))
],'值')
proc('绑定整数引用',[
 If(isT('*'),[adv,C('原子'),If(Not(eq(V('结果类型'),'ptr')),[fail('引用需要整数左值')])],[C('查变量',t),adv,C('引用地址',slot)])
])
proc('引用地址',[
 If(Or(And(eq(item('类型',a),'ptr'),Not(isT('['))),And(gt(item('维数',a),0),Not(isT('[')))),[fail('引用需要整数左值')]),
 If(Not(anyof(item('类型',a),['int','bool','ref','ptr'])),[fail('引用需要整数左值')]),C('整数左值地址',a),setv('结果类型','ptr')
],'值')
proc('间接写入',[
 adv,C('原子'),If(eq(V('目标限定'),1),[fail('E502 不可通过指针写入 const 目标')]),*choose(eq(V('结果类型'),'pptr'),[take('='),C('表达式'),If(Not(eq(V('结果类型'),'ptr')),[fail('需要 int 指针')]),ins('store pointer through pointer','5859488901')],
 eq(V('结果类型'),'ptr'),[C('写元素',t)],[fail('写入需要整数指针')])
])
# Only the nullptr literal can adopt a double* destination; never reinterpret int*.
proc('指针右值',[If(And(eq(a,'dptr'),And(isT('nullptr'),anyof(nextT,[';',',',')']))),
 [adv,*E('xor eax, eax','push rax'),setv('目标限定',0),setv('结果类型','dptr')],[C('表达式')])],'值')
proc('重绑指针',[
 If(isT('='),[adv,C('指针右值',item('类型',a)),C('校验指针',a),If(Not(eq(V('结果类型'),item('类型',a))),[fail('指针赋值类型不符')])],[
  access('reference',a),*E('push rax'),C('指针步进',item('类型',a),t)]),*E('pop rax'),access('wide',a)
],'值')
proc('指针步进',[
 If(Not(anyof(b,['++','--','+=','-='])),[fail('不支持的指针操作')]),adv,
 If(anyof(b,['++','--']),[C('立即数',1),*E('push rax'),setv('结果类型','int')],[C('表达式')]),C('指针偏移',a,char(b))
],'值','操作')
proc('指针前置步进',[access('reference',a),*E('push rax'),C('指针步进',item('类型',a),t),adv,*E('pop rax'),access('wide',a)],'值')
proc('整数指针形参',[adv,take('*'),If(isT('const'),[adv,setv('指针自身限定',1)]),If(isT('*'),[If(Or(eq(V('形参限定'),1),eq(V('指针自身限定'),1)),[fail('E509 暂不支持多层 const 指针')]),adv,C('绑定','pptr',1)],[C('绑定','ptr',1)])])
# Only fold decimal int literals; floats, names, calls and overloaded expressions use the usual path.
proc('一元负号',[If(And(eq(V('模式'),'single'),And(Not(eq(V('关闭优化'),1)),And(one(char(t),digit),Not(has(t,'.'))))),[
 If(Or(gt(t,2147483647),And(gt(length(t),1),eq(char(t),'0'))),[fail('仅支持 int 范围的十进制常数')]),
 C('立即数',minus(0,t)),*E('push rax'),setv('结果类型','int'),inc('负常量折叠'),adv
],[C('原子'),If(eq(V('结果类型'),'double'),[ins('toggle double sign','8174240400000080')],E('pop rax','neg eax','push rax'))])])
from static96 import install_static96
static_cases=install_static96(globals())
from nested97 import install_nested97
nested97=install_nested97(globals())
proc('原子节点',choose(*static_cases,nested97,[C('嵌套枚举值')],And(isT('stoi'),eq(nextT,'(')),[inc('标签号'),C('十进制取整',label)],And(isT('std'),eq(at(2),'find')),[inc('标签号'),C('查找向量元素',label)],And(isT('std'),anyof(at(2),['isalpha','isdigit'])),[inc('游标',2),C('区域字符分类',t)],And(eq(V('COFF开关'),1),gt(index('静态成员名',cat(V('当前类'),'::',t)),0)),[C('静态成员取值',cat(V('当前类'),'::',t))],And(eq(nextT,'::'),gt(index('静态成员名',cat(t,'::',at(2))),0)),[inc('游标',2),C('静态成员取值',cat(item('Token',minus(idx,2)),'::',t))],anyof(t,['EXIT_FAILURE','EXIT_SUCCESS']),[C('立即数',eq(t,'EXIT_FAILURE')),*E('push rax'),adv],Or(And(isT('string'),eq(nextT,'::')),And(isT('std'),And(eq(at(2),'string'),eq(at(4),'npos')))),[If(isT('std'),eat('std','::')),*eat('string','::','npos'),ins('npos','b8ffffffff50')],Or(isT('atoi'),And(isT('std'),eq(at(2),'atoi'))),[inc('标签号'),C('十进制文本',label)],isT('getline'),[inc('标签号'),C('读整行',label)],And(isT('('),And(eq(nextT,'char'),eq(at(2),')'))),[inc('游标',3),C('原子'),*E('pop rax','movzx eax, al','push rax'),setv('结果类型','char')],exact(t,'EOF'),[adv,*E('xor eax, eax'),ins('EOF','83e801'),*E('push rax')],And(isT('std'),And(eq(nextT,'::'),anyof(at(2),['strlen','strcmp','strcpy','strcat']))),[inc('游标',2),C('字串库调用',t)],And(anyof(t,['int','double','char']),eq(nextT,'(')),[C('数值构造',t)],Or(And(isT('cin'),eq(nextT,'.')),And(isT('std'),eq(at(2),'cin'))),[C('读取输入字节')],And(isT('('),eq(nextT,'BITMAPINFO')),[*eat('(','BITMAPINFO','*',')'),C('原子')],And(anyof(t,list(apis)),eq(nextT,'(')),[C('窗口调用',t)],isT('MessageBoxA'),[C('消息框')],And(one(char(t),digit),has(t,'.')),[C('浮点常量',t),adv],And(eq(V('COFF开关'),1),gt(index('外部变量',t),0)),[C('全局取值',t),adv],And(isT('('),And(eq(at(2),')'),Or(gt(index('枚举名',nextT),0),anyof(nextT,['unsigned','int','HMENU'])))),[inc('游标',3),C('原子')],isT('~'),[adv,C('原子'),*E('pop rax','not eax','push rax'),setv('结果类型','int')],anyof(t,['_kbhit','_getch']),[C('按键函数',t)],isT('nullptr'),[adv,*E('xor eax, eax','push rax'),setv('结果类型','ptr')],isT('NULL'),[adv,*E('xor eax, eax','push rax')],isT('static_cast'),[adv,take('<'),C('简单转换',t)],gt(index('全局数组',t),0),[C('全局读取',index('全局数组',t))],eq(nextT,'::'),[C('限定值')],And(eq(nextT,'('),gt(index('成员名',cat(V('当前类'),'::',t)),0)),[C('隐式调用')],isT('this'),[C('显式自身')],eq(char(t),quote),[C('字符串常量',t),ins('push string','52'),setv('结果类型','string'),adv],isT('&'),[adv,C('查变量',t),If(has(item('类型',slot),'rptr:'),[C('取记录地址',slot)],[If(anyof(item('类型',slot),['WNDCLASSA','MSG','PAINTSTRUCT']),[access('reference',slot),*E('push rax'),adv,setv('结果类型','ptr')],[adv,C('整数左值地址',slot)])])],And(And(isT('*'),eq(nextT,'this')),Or(has(V('函数标记'),'::operator#'),eq(V('本函数返回'),'self_ref'))),[*eat('*','this'),ins('return this reference','ff75f8'),setv('结果类型',V('当前类'))],isT('*'),[adv,C('原子'),*E('pop rax'),C('解引用指针'),*E('push rax')],isT('new'),[If(eq(nextT,'double'),[C('新浮点数组')],[C('新整数')])],anyof(t,['isalpha','tolower','toupper']),[C('字符函数',t)],isT('std'),[*eat('std','::'),C('内建函数',t)],gt(constid(t),0),[C('立即数',item('常量值',constid(t))),*E('push rax'),adv],isT('true'),[C('立即数',1),*E('push rax'),setv('结果类型','bool'),adv],isT('false'),[C('立即数',0),*E('push rax'),setv('结果类型','bool'),adv],eq(char(t),"'"),[C('字符常量')],anyof(t,['sin','cos','sqrt','tan']),[C('数学函数',t)],isT('rand'),[*eat('rand','(',')'),*E('save and align stack','call rand','restore stack','push rax')],isT('time'),[*eat('time','('),If(isT('NULL'),[adv],[take('0')]),take(')'),*E('save and align stack','xor ecx, ecx','call _time64','restore stack','push rax')],isT('('),[adv,C('表达式'),take(')'),C('括号类后缀')],isT('-'),[adv,C('一元负号')],isT('+'),[adv,C('原子')],isT('!'),[adv,C('原子'),C('条件标志'),*E('sete al','movzx eax, al','push rax'),setv('结果类型','bool')],one(char(t),digit),[If(Or(gt(t,2147483647),And(gt(length(t),1),eq(char(t),'0'))),[fail('仅支持 int 范围的十进制常数')]),*E(C('立即数',t),'push rax'),adv],And(one(char(t),letter),Or(eq(nextT,'('),And(eq(nextT,'<'),gt(index('模板名',t),0)))),[C('调用',t)],[C('查变量',t),adv,C('取变量',slot)]))
calc={'&':['and eax, ecx'],'|':['or eax, ecx'],'^':['xor eax, ecx'],'<<':['shl eax, cl'],'>>':['sar eax, cl'],'+':['add eax, ecx'],'-':['sub eax, ecx'],'*':['imul eax, ecx'],'/':['cdq','idiv ecx'],'%':['cdq','idiv ecx','mov eax, edx']}
for k,cc in zip(['<','<=','>','>=','==','!='],['l','le','g','ge','e','ne']):
 name='set'+cc+' al';ccnum=int(codes[name][2:4],16)-16
 calc[k]=['cmp eax, ecx',C('比较结果',name,codes[name],f'0f{ccnum:02x}',f'0f{ccnum^1:02x}')]
proc('二元运算',[If(anyof(b,['<','>','<=','>=','==','!=']),[setv('结果类型','bool')],[setv('结果类型','int')]),C('直接整数运算',b),
 If(eq(V('已运算'),1),[*choose(*[v for k,lines in calc.items() if lines[0]=='cmp eax, ecx' for v in (eq(b,k),E(*lines[1:]))],[])],
 [*E('pop rcx','pop rax'),*choose(*[v for k,lines in calc.items() for v in (eq(b,k),E(*lines))],[fail('不支持的运算符')])]),*E('push rax')],'操作')
prev='原子'
for name,ops in [('乘除',['*','/','%']),('加减',['+','-']),('移位',['<<','>>']),('比较',['<','>','<=','>=']),('相等',['==','!=']),('按位与',['&']),('按位异或',['^']),('按位或',['|'])]:
 proc(name,[C(prev),loop(Not(anyof(t,ops)),add('运算词栈',idx),add('算符',t),add('左值类型',V('结果类型')),add('左限定',V('目标限定')),adv,C(prev),If(Or(gt(index('类名',item('左值类型')),0),gt(index('类名',V('结果类型')),0)),[C('类二元运算',item('左值类型'),item('算符'))],[If(And(anyof(item('算符'),['+','-']),Or(intpointer(item('左值类型')),intpointer(V('结果类型')))),[C('指针算术',item('左值类型'),item('算符'))],[If(gt(index('记录名',item('左值类型')),0),[C('二元记录运算',item('左值类型'),item('算符'))],[If(eq(item('左值类型'),'string'),[If(eq(item('算符'),'+'),[C('拼接')],[C('字符串比较',item('算符'))])],[If(Or(eq(item('左值类型'),'double'),eq(V('结果类型'),'double')),[C('浮点运算',item('算符'),item('左值类型'),V('结果类型'))],[If(Or(anyof(item('左值类型'),['argv84','roargv89','sit89']),anyof(V('结果类型'),['argv84','roargv89','sit89'])),[If(Or(eq(item('左值类型'),'sit89'),eq(V('结果类型'),'sit89')),[C('文本位置运算',item('算符'),item('左值类型'))],[C('参数表运算',item('算符'),item('左值类型'))])],[If(And(anyof(item('算符'),['==','!=']),Or(anyof(item('左值类型'),['cp80','cstr']),anyof(V('结果类型'),['cp80','cstr']))),[C('比较地址',item('算符'))],[C('二元运算',item('算符'))])])])])])])]),pop('运算词栈'),If(And(eq(V('结果类型'),'ptr'),eq(item('左值类型'),'ptr')),[setv('目标限定',item('左限定'))]),pop('左限定'),pop('左值类型'),pop('算符'))]);prev=name
# An operator consumes the left operand before deciding whether to execute its RHS.
for name,lower,optext,cc,opcode,constant in [('逻辑与','按位或','&&','jz ','0f84',0),('逻辑或','逻辑与','||','jnz ','0f85',1)]:
 end=cat('logic',q,'E');shortcut=cat('logic',q,'S')
 proc(name+'右侧',[adv,C('条件标志'),C('分支',cc,opcode,shortcut),add('短路起点',size('待析构类')),C(lower),C('条件标志'),*E('setne al','movzx eax, al'),C('分支','jmp ','e9',end),C('定位',shortcut),C('标记未构造',item('短路起点')),pop('短路起点'),C('立即数',constant),C('定位',end),*E('push rax'),setv('结果类型','bool')],'编号')
 proc(name,[C(lower),loop(Not(isT(optext)),inc('标签号'),C(name+'右侧',label))])
proc('输入一项',[take('>>'),C('查变量',t),C('检查写入',slot),If(eq(item('类型',slot),'double'),[fail('暂不支持浮点输入')]),*E('xor ecx, ecx','call fflush'),access('input',slot),If(eq(item('类型',slot),'char'),E('lea rcx, [rip+fmtchar]'),E('lea rcx, [rip+fmtint]')),*E('call scanf','cmp eax, 1'),C('分支','jnz ','0f85','inputEnd'),adv])
proc('输入',[take('cin'),If(isT('.'),[adv,If(anyof(t,['get','ignore']),[adv],[fail('不支持的输入操作')]),*eat('(',')'),*E('xor ecx, ecx','call fflush','call getchar')],[C('输入一项'),loop(isT(';'),C('输入一项'))]),take(';')])
proc('随机种子',[*eat('srand','('),C('表达式'),*eat(')',';'),*E('pop rcx','call srand')])
proc('清屏',[*eat('system','('),If(anyof(t,['"cls"','"clear"']),[adv],[fail('只允许清屏')]),*eat(')',';'),*E('lea rcx, [rip+clear]','call printf')])
proc('跳出',[If(eq(size('循环出口'),0),[fail('break 不在循环内')],[C('释放至',item('跳出边界')),C('分支','jmp ','e9',item('循环出口'))]),*eat('break',';')])
proc('存入',[If(eq(item('类型',a),'double'),[If(gt(item('维数',a),0),[fail('浮点数组需要下标')]),C('小数赋值',a,b)],[C('普通存入',a,b)])],'值','操作')
# A compound operation promotes the left operand before arithmetic. Narrow only the result.
proc('整型写入运算',[
 If(eq(V('结果类型'),'double'),[
  If(Not(eq(b,'=')),[If(Not(anyof(b,['+=','-=','*=','/='])),[fail('浮点复合赋值不支持此运算')]),C('浮点运算',char(b),'int','double')]),
  If(Not(eq(a,'bool')),[C('标量转换','int')])
 ],[If(Not(eq(b,'=')),[C('二元运算',char(b))])]),
 If(eq(a,'bool'),[C('布尔化')])
],'值','操作')
proc('普通存入',[If(Not(eq(b,'=')),E(access('load',a),'push rax')),adv,C('表达式'),C('整型写入运算',item('类型',a),b),*E('pop rax',access('store',a))],'值','操作')
proc('自增减',[C('查变量',a),C('检查写入',slot),If(eq(item('类型',slot),'double'),[fail('浮点数请用复合赋值')]),If(eq(b,'++'),E(access('inc',slot)),E(access('dec',slot))),inc('游标',2)],'值','操作')
nextT=item('Token',plus(idx,1))
def Cobj(x):return Or(anyof(x,['string','set','vector','ptr','ref']),Or(gt(node('data_itemnumoflist',dict(ITEM=x),L('记录名')),0),has(x,'vector:')))
proc('浮点指针下标',[take('['),C('表达式'),If(Not(eq(V('结果类型'),'int')),[fail('需要整数下标')]),take(']'),ins('double pointer index','5958488d04c850')])
proc('赋值',[C('查名字',t),If(eq(item('类型',slot),'cstr'),[fail('E772 只读字符指针暂不支持写入')]),C('赋值检查'),C('查名字',t),*choose(eq(item('类型',slot),'sit89'),[adv,C('位置赋值',slot)],eq(item('类型',slot),'charit89'),[adv,C('字符写入',slot)],eq(item('类型',slot),'svec89'),[adv,C('文本向量写',slot)],eq(item('类型',slot),'roargv89'),[fail('E916 不可修改只读启动参数')],eq(item('类型',slot),'argv84'),[adv,C('参数表写入',slot)],anyof(item('类型',slot),['buf80','cp80']),[adv,C('字符写入',slot)],has(item('类型',slot),'tplref:'),[C('模板引用写',slot)],And(intpointer(item('类型',slot)),Not(eq(nextT,'['))),[adv,C('重绑指针',slot)],And(anyof(t,['++','--']),intpointer(item('类型',index(sym,nextT)))),[C('查变量',nextT),C('指针前置步进',slot)],has(item('类型',slot),'rptr:'),[If(eq(nextT,'='),[C('更换记录指针',slot)],[C('记录写',slot,item('列宽',slot))])],And(eq(item('类型',slot),'dptr'),eq(nextT,'=')),[adv,C('重绑指针',slot)],eq(item('类型',slot),'dptr'),[access('reference',slot),*E('push rax'),adv,C('浮点指针下标'),C('写小数元素',t)],And(eq(slot,0),gt(index('外部变量',t),0)),[C('全局存入',t,nextT)],has(item('类型',slot),'bag:'),[adv,C('背包写',slot,item('类型',slot))],has(item('类型',slot),'heap:'),[adv,C('动态写',slot,item('类型',slot))],gt(index('记录名',item('类型',slot)),0),[C('记录写',slot,item('类型',slot))],has(item('类型',slot),'seq:'),[adv,C('序列写入',slot)],And(anyof(t,['++','--']),eq(item('Token',plus(idx,2)),'[')),[C('查名字',nextT),If(gt(index('类名',item('类型',slot)),0),[C('前置对象下标',slot,t)],[C('前置索引',t)])],gt(index('类名',item('类型',slot)),0),[C('实例写入',slot)],isT('*'),[C('间接写入')],And(gt(slot,0),Cobj(item('类型',slot))),[C('对象赋值',slot)],eq(nextT,'['),[C('查变量',t),adv,If(eq(item('类型',slot),'double'),[C('寻址',slot),C('写小数元素',t)],[C('寻址',slot),C('写元素',t)])],anyof(t,['++','--']),[C('自增减',nextT,t)],anyof(nextT,['++','--']),[C('自增减',t,nextT)],anyof(nextT,['=','+=','-=','*=','/=','%=','&=','|=','^=']),[C('查变量',t),adv,C('存入',slot,t)],[fail('需要赋值或自增减')])])
proc('输出一项',[take('<<'),If(isT('std'),eat('std','::')),*choose(isT('endl'),[adv,*E('mov ecx, 10','call putchar')],eq(char(t),quote),[C('字符串常量',t),*E('lea rcx, [rip+fmtstr]','call printf'),adv],[C('加减'),*choose(eq(V('结果类型'),'slice89'),[ins('print slice and retain pointer','488b1424'),*E('save and align stack','lea rcx, [rip+fmtstr]','call printf','restore stack'),C('释放切片')],eq(V('结果类型'),'double'),[C('输出小数')],eq(V('结果类型'),'char'),E('pop rcx','call putchar'),[If(anyof(V('结果类型'),['string','cstr','cp80']),E('pop rdx','lea rcx, [rip+fmtstr]','call printf'),E('pop rdx','lea rcx, [rip+fmtint]','call printf'))])])])
proc('输出',[If(isT('std'),eat('std','::')),take('cout'),C('输出一项'),loop(Not(isT('<<')),C('输出一项')),take(';')])
def lab(s):return cat('L',q,s)
def mark(s):return C('定位',lab(s))
def jump(s,op='jmp '):return C('分支',op,{'jmp ':'e9','jz ':'0f84','jnz ':'0f85'}[op],lab(s))
cond=[take('('),C('表达式'),C('收齐表达式'),take(')'),C('条件标志')]
body=C('语句');fresh=inc('标签号')
proc('读取输入字节',[
 If(isT('std'),eat('std','::')),*eat('cin','.','get','('),*E('save and align stack','call getchar','restore stack'),
 If(isT(')'),[*E('push rax'),setv('结果类型','int')],[C('查变量',t),fresh,C('字符流提取',slot,label),adv]),take(')')
])
# get(char&) used as a loop condition: 0 is data, -1 is EOF. Keep ch unchanged at EOF.
proc('字符流提取',[C('检查写入',a),
 If(Not(And(eq(item('类型',a),'char'),And(eq(item('维数',a),0),eq(item('引用',a),0)))),[fail('cin.get 需要局部 char 变量')]),
 ins('compare byte with EOF','83f8ff'),jump('EOF','jz '),access('store',a),C('立即数',1),jump('Done'),mark('EOF'),*E('xor eax, eax'),mark('Done'),*E('push rax'),setv('结果类型','bool')
],'值','编号')
proc('若',[adv,*cond,jump('F','jz '),body,jump('E'),mark('F'),If(isT('else'),[adv,body]),mark('E')],'编号')
proc('当',[adv,mark('A'),*cond,jump('E','jz '),body,jump('A'),mark('E')],'编号')
proc('先做后判',[adv,mark('A'),body,mark('C'),take('while'),*cond,jump('A','jnz '),mark('E'),take(';')],'编号')
proc('计数循环',[*eat('for','('),C('进作用域'),If(Not(isT(';')),[If(isT('advance'),[C('移动文本位置')],[If(Or(And(isT('std'),And(eq(at(2),'string'),eq(at(4),'iterator'))),And(isT('string'),eq(at(2),'iterator'))),[C('字符迭代声明')],[If(Or(anyof(t,['int','char','bool','size_t','double']),Cobj(t)),[C('声明')],[C('赋值')])])])]),C('标记循环体'),take(';'),C('收齐表达式'),mark('A'),If(Not(isT(';')),[C('表达式'),C('收齐表达式'),C('条件标志'),jump('E','jz ')]),take(';'),jump('B'),mark('U'),If(Not(isT(')')),[If(isT('advance'),[C('移动文本位置')],[C('赋值')]),loop(Not(isT(',')),adv,C('赋值'))]),take(')'),C('收齐表达式'),jump('A'),mark('B'),body,jump('U'),mark('E'),C('出作用域')],'编号')
proc('复合语句',[take('{'),C('进作用域'),loop(isT('}'),body),take('}'),C('出作用域')])
# Win64 static local: the zero-filled slot holds the full pointer, never its low DWORD.
proc('持久整数指针',[
 *eat('static','int','*'),C('绑定','ptr',1),
 inc('持久字节',math('mod')(V('持久字节'),8)),
 If(Or(eq(V('COFF开关'),1),Or(gt(V('持久字节'),1016),gt(V('数组维数'),0))),[fail('静态指针需要单文件和 8 字节对齐存储')]),
 *eat('=','new','int','['),
 C('相对寻址','load static int*','488b05',plus(7168,V('持久字节'))),
 ins('test rax, rax','4885c0'),jump('Ready','jnz '),
 C('表达式'),*eat(']',';'),*E('pop rcx'),ins('bytes for int[]','48c1e102'),
 *E('save and align stack','call malloc','restore stack'),
 C('相对寻址','store static int*','488905',plus(7168,V('持久字节'))),
 mark('Ready'),access('wide',size(sym)),inc('持久字节',8)
],'编号')
proc('持久整数数组',[*eat('static','int'),If(And(eq(nextT,'['),eq(at(2),']')),[fail('静态数组需要明确大小')]),C('绑定','int',1),If(Or(eq(V('数组维数'),0),Or(gt(plus(V('持久字节'),mul(4,V('元素数'))),1024),eq(V('COFF开关'),1))),[fail('静态数组仅支持单文件一维或二维 int，合计 256 项')]),C('相对寻址','static int array','488d05',plus(7168,V('持久字节'))),access('wide',size(sym)),inc('持久字节',mul(4,V('元素数'))),take(';')])
proc('语句',[setv('临时返回字节',0),C('语句主体'),C('收齐表达式')])
proc('语句主体',[If(ok,choose(And(gt(index('文本向量别名',t),0),And(eq(nextT,'::'),eq(at(2),'iterator'))),[C('文本位置声明'),take(';')],Or(And(isT('std'),eq(at(2),'advance')),isT('advance')),[C('移动文本位置'),take(';')],And(isT('std'),eq(at(2),'locale')),[*eat('std','::','locale'),C('绑定','locale89',0),take(';')],And(isT('for'),Or(And(eq(at(2),'string'),eq(at(4),':')),And(eq(at(2),'std'),And(eq(at(4),'string'),eq(at(6),':'))))),[fresh,C('逐个文本',label)],Or(isT('fstream'),And(isT('std'),eq(at(2),'fstream'))),[C('双向流声明')],And(gt(index(sym,t),0),eq(item('类型',index(sym,t)),'fstream')),[C('查变量',t),adv,C('双向流操作',slot)],And(gt(index('文本向量别名',t),0),one(char(nextT),letter)),[adv,C('文本向量局部'),take(';')],Or(And(isT('vector'),And(eq(nextT,'<'),Or(eq(at(2),'string'),And(eq(at(2),'std'),eq(at(4),'string'))))),And(isT('std'),And(eq(at(2),'vector'),Or(eq(at(4),'string'),And(eq(at(4),'std'),eq(at(6),'string')))))),[C('文本向量类型'),C('文本向量局部'),take(';')],And(isT('std'),eq(at(2),'transform')),[inc('游标',2),fresh,C('字符变换',label)],Or(isT('cerr'),And(isT('std'),eq(at(2),'cerr'))),[C('错误流')],And(isT('('),And(eq(nextT,'void'),eq(at(2),')'))),[inc('游标',3),C('表达式'),*E('pop rax'),take(';')],isT('getline'),[C('表达式'),*E('pop rax'),take(';')],And(isT('streambuf'),eq(nextT,'*')),[C('输入缓冲声明')],And(isT('cin'),eq(at(2),'rdbuf')),[C('输入缓冲设置')],isT('auto'),[C('自动标量')],Or(And(isT('cout'),eq(nextT,'.')),And(And(isT('std'),eq(at(2),'cout')),eq(at(3),'.'))),[C('写出字符')],And(isT('static'),gt(index('记录名',nextT),0)),[adv,fresh,C('记录指针声明',t,label,1)],And(eq(nextT,'*'),gt(index('记录名',t),0)),[fresh,C('记录指针声明',t,label,0)],And(isT('FILE'),eq(nextT,'*')),[adv,C('窗口局部','FILE')],And(isT('static'),eq(nextT,'int')),[If(eq(at(2),'*'),[fresh,C('持久整数指针',label)],[C('持久整数数组')])],And(anyof(t,list(apis)),eq(nextT,'(')),[C('窗口调用',t),*E('pop rax'),take(';')],And(anyof(t,['WNDCLASSA','MSG','PAINTSTRUCT','HWND','HINSTANCE','HBITMAP','HDC','HPEN','HBRUSH','HGDIOBJ']),one(char(nextT),letter)),[C('窗口局部',t)],And(eq(nextT,'.'),eq(item('类型',index(sym,t)),'WNDCLASSA')),[C('窗口字段写',index(sym,t))],isT('MessageBoxA'),[C('消息框'),*E('pop rax'),take(';')],And(isT('std'),And(eq(at(2),'vector'),Or(anyof(at(4),['int','char']),gt(index('记录名',at(4)),0)))),[*eat('std','::'),C('声明'),take(';')],And(isT('std'),And(eq(at(2),'string'),anyof(at(4),['=','(']))),[*eat('std','::'),C('声明'),take(';')],Or(anyof(t,['ifstream','ofstream']),And(isT('std'),anyof(at(2),['ifstream','ofstream']))),[C('文件声明')],gt(index('文件名表',cat(V('函数标记'),':',t)),0),[C('查变量',t),C('文件动作',slot)],isT('fflush'),[*eat('fflush','(','stdin',')',';'),*E('call __iob_func','mov rcx, rax','call fflush')],isT('Sleep'),[adv,take('('),*E('xor ecx, ecx','call fflush'),C('表达式'),*eat(')',';'),*E('pop rcx','call Sleep')],And(isT('cin'),And(eq(nextT,'.'),eq(at(2),'clear'))),eat('cin','.','clear','(',')',';'),And(isT('std'),eq(at(2),'stringstream')),[C('新串流')],And(isT('std'),eq(at(2),'getline')),[C('整行语句')],And(isT('std'),eq(at(2),'vector')),[C('局部向量')],And(Not(isT('cout')),And(one(char(t),letter),eq(nextT,'<<'))),[C('流追加')],isT('constexpr'),[adv,C('声明'),take(';')],And(isT('for'),And(gt(index('枚举名',at(2)),0),eq(at(4),':'))),[fresh,C('遍历行值',label)],isT('try'),[fresh,C('异常区',label)],And(isT('std'),eq(item('Token',plus(idx,2)),'string')),[C('空行变量')],And(isT('std'),eq(item('Token',plus(idx,2)),'size_t')),[*eat('std','::'),C('声明'),take(';')],And(isT('std'),eq(item('Token',plus(idx,2)),'array')),[C('局部定长')],And(isT('std'),eq(item('Token',plus(idx,2)),'stable_sort')),[C('稳定排序')],And(isT('for'),And(eq(item('Token',plus(idx,2)),'int'),eq(item('Token',plus(idx,4)),':'))),[fresh,C('整数遍历',label)],And(isT('const'),Or(gt(index('记录名',nextT),0),eq(nextT,'auto'))),[adv,C('记录副本')],And(isT('static'),eq(nextT,'constexpr')),[inc('游标',2),C('声明'),take(';')],And(isT('for'),eq(item('Token',plus(idx,2)),'auto')),[C('行填充')],And(isT('for'),And(eq(at(2),'const'),And(eq(at(3),'auto'),And(eq(at(4),'&'),eq(at(6),':'))))),[fresh,C('分派只读遍历',label)],And(isT('for'),eq(item('Token',plus(idx,2)),'const')),[fresh,C('行遍历',label)],isT('this'),[C('自身赋值'),take(';')],And(eq(nextT,'('),gt(index('成员名',cat(V('当前类'),'::',t)),0)),[C('隐式调用'),C('方法语句收尾'),take(';')],And(gt(index('类名',t),0),Or(one(char(nextT),letter),eq(nextT,'&'))),[C('对象局部',t,0),take(';')],gt(index('枚举名',t),0),[C('声明'),take(';')],isT('delete'),[adv,If(isT('['),[*eat('[',']'),C('查名字',t),If(has(item('类型',slot),'rptr:'),[fresh,C('释放记录数组',slot,item('列宽',slot),label)],[C('表达式'),*E('pop rcx','call free'),take(';')])],[C('表达式'),*E('pop rcx','call free'),take(';')])],And(isT('for'),eq(item('Token',plus(idx,4)),':')),[fresh,C('范围循环',label)],isT('switch'),[fresh,C('选择',label)],isT('continue'),[If(eq(size('继续位置'),0),[fail('continue 不在循环内')],[C('释放至',item('继续边界')),C('分支','jmp ','e9',item('继续位置'))]),*eat('continue',';')],And(isT('const'),gt(index('类名',nextT),0)),[adv,C('对象局部',t,1),take(';')],isT('const'),[If(anyof(nextT,['int','double','bool','char','size_t']),[C('限定声明')],[adv,C('声明')]),take(';')],isT('cin'),[C('输入')],isT('break'),[C('跳出')],isT('srand'),[C('随机种子')],isT('system'),[C('清屏')],isT('{'),[C('复合语句')],isT(';'),[adv],And(gt(index(sym,t),0),anyof(nextT,['++','--','=','+=','-=','*=','/=','%=','&=','|=','^='])),[C('赋值'),take(';')],Or(anyof(t,['int','char','bool','size_t','double']),Cobj(t)),[C('声明'),take(';')],isT('for'),[fresh,add('跳出边界',size(sym)),add('循环出口',cat('L',label,'E')),add('继续边界',size(sym)),add('继续位置',cat('L',label,'U')),C('计数循环',label),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],isT('while'),[fresh,add('跳出边界',size(sym)),add('循环出口',cat('L',label,'E')),add('继续边界',size(sym)),add('继续位置',cat('L',label,'A')),C('当',label),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],isT('do'),[fresh,add('跳出边界',size(sym)),add('循环出口',cat('L',label,'E')),add('继续边界',size(sym)),add('继续位置',cat('L',label,'C')),C('先做后判',label),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],isT('if'),[fresh,C('若',label)],And(isT('return'),gt(index('类名',V('本函数返回')),0)),[adv,C('类返回语句',V('本函数返回'))],isT('return'),[adv,If(And(eq(V('本函数返回'),'self_ref'),Not(And(isT('*'),And(eq(nextT,'this'),eq(at(2),';'))))),[fail('E583 赋值运算符需返回 *this')]),If(And(isT(';'),anyof(V('本函数返回'),['iref_rw','iref_ro','dref_rw','dref_ro'])),[fail('E552 引用返回需要字段')]),If(Not(isT(';')),[*choose(anyof(V('本函数返回'),['iref_rw','iref_ro']),[C('返回字段引用')],anyof(V('本函数返回'),['dref_rw','dref_ro']),[C('返回浮点引用')],[C('表达式')]),If(Not(And(eq(V('COFF开关'),1),eq(V('本函数返回'),'string'))),[C('收齐表达式')]),If(And(eq(V('本函数返回'),'int'),eq(V('结果类型'),'double')),[C('标量转换','int')]),If(eq(V('本函数返回'),'bool'),[C('布尔化')]),If(eq(V('本函数返回'),'double'),[C('提升小数')],E('pop rax')),If(gt(index('记录名',V('本函数返回')),0),[C('写回记录',V('本函数返回'))]),If(eq(V('本函数返回'),'fstream'),[C('返回双向流')]),If(eq(V('本函数返回'),'sret89'),[C('返回文本向量')]),If(eq(V('本函数返回'),'fixed'),[C('返回数组')]),If(eq(V('本函数返回'),'string'),[If(eq(V('COFF开关'),1),[C('独立文本返回'),*E('push rax'),C('收齐表达式'),*E('pop rax')],[C('返回文本')])]),If(eq(V('本函数返回'),'pairs'),[C('返回列表')])]),take(';'),If(eq(V('本函数返回'),'double'),[C('释放至',0),ins('return xmm0','f20f100424')],[*E('push rax'),C('释放至',0),*E('pop rax')]),ins('leave; ret','c9c3')],And(isT('std'),anyof(at(2),['strcpy','strcat'])),[inc('游标',2),C('字串库调用',t),*E('pop rax'),take(';')],anyof(t,['std','cout']),[C('输出')],And(one(char(t),letter),Or(eq(nextT,'('),And(eq(nextT,'<'),gt(index('模板名',t),0)))),[C('调用',t),If(isT(';'),E('pop rax'),[If(eq(V('结果类型'),'dref_rw'),[C('写小数元素',t)],[fail('E671 调用结果不是可写浮点引用')])]),take(';')],[C('赋值'),take(';')]))])
# Stack ABI: arguments pushed left to right; rbp restores the caller's stack.
# Keep 2 KiB for locals plus Win64 shadow space. Every scalar slot reserves 8 bytes.
kind=V('结果类型');num=V('参数数');used=V('占用');f=arg('函数');typ=arg('类型名');param=arg('形参');rank=V('数组维数');width=V('宽度');count=V('元素数')
def repeat(n,*seq):return node('control_repeat',{'TIMES':n,'SUBSTACK':list(seq)})
def disp(h):return cat(h,V('小端'))
proc('帧访问',[If(eq(item('引用',a),9),[C('成员帧',b,a)],[If(eq(item('引用',a),8),[C('文本引用帧',b,a)],[C('局部帧',b,a)])])],'操作','值')
proc('局部帧',[C('小端32',minus(0,item('偏移',a))),*choose(*[x for key,h in [('load','8b85'),('store','8985'),('inc','ff85'),('dec','ff8d'),('input','488d95'),('address','488d85'),('reference','488b85'),('wide','488985'),('parameter','488985')] for x in (eq(b,key),[C('整型局部加载',cat(b,' ',item(sym,a)),V('小端')) if key=='load' else ins(cat(b,' ',item(sym,a)),disp(h))])],[fail('帧访问无效')])],'操作','值')
proc('维度',[setv('数组维数',0),setv('元素数',1),setv('宽度',1),loop(Not(isT('[')),adv,inc('数组维数'),If(gt(rank,2),[fail('数组最多支持二维')]),If(And(isT(']'),And(eq(param,1),eq(rank,1))),[],[If(gt(constid(t),0),[setv('宽度',item('常量值',constid(t)))],[setv('宽度',t)]),If(Not(And(one(char(width),digit),gt(width,0))),[fail('需要正整数维度')]),setv('元素数',mul(count,width)),adv]),take(']'))],'形参')
proc('绑定',[If(Not(one(char(t),letter)),[fail('需要变量名')]),C('查名字',t),If(gt(slot,item('边界')),[fail('重复声明')]),add(sym,t),add('类型',typ),adv,C('维度',param),If(And(eq(typ,'double'),And(eq(param,1),gt(rank,0))),[fail('暂不支持浮点数组形参')]),add('列宽',width),add('维数',rank),add('引用',param),add('行数',math('divide')(count,width)),inc('占用',8),If(And(eq(param,0),gt(rank,0)),[If(eq(typ,'double'),[inc('占用',mul(8,count))],[If(eq(typ,'buf80'),[inc('占用',count)],[inc('占用',mul(4,count))])])]),If(gt(used,plus(2048,mul(4096,V('大入口帧')))),[fail('函数局部空间超过限制')]),add('偏移',used)],'类型名','形参')
proc('声明类型',[adv,C('声明一项',typ),loop(Not(isT(',')),adv,C('声明一项',typ))],'类型名')
proc('声明一项',[C('绑定',typ,0),If(eq(typ,'double'),[C('小数声明',size(sym))],[C('常规一项',typ)])],'类型名')
proc('常规一项',[If(eq(rank,0),[If(isT('='),[adv,C('表达式'),If(eq(typ,'bool'),[C('布尔化')]),If(And(eq(typ,'int'),eq(V('结果类型'),'double')),[C('标量转换','int')]),*E('pop rax')],E('xor eax, eax')),*E(access('store',size(sym)))],[If(Or(isT('='),isT('{')),[If(isT('='),[adv]),C('数组初值',size(sym),count)])])],'类型名')
proc('声明',[If(And(isT('string'),Not(eq(at(2),'['))),[adv,C('动态声明','string'),loop(Not(isT(',')),adv,C('动态声明','string'))],[C('非字符串声明')])])
proc('非字符串声明',[If(And(isT('char'),Or(eq(nextT,'*'),eq(at(2),'['))),[adv,C('字符局部'),loop(Not(isT(',')),adv,C('字符局部'))],[C('原声明')])])
proc('原声明',[If(Or(And(anyof(t,['int','double']),eq(nextT,'&')),Or(eq(nextT,'const'),And(isT('int'),And(eq(nextT,'*'),eq(at(2),'const'))))),[C('限定声明')],[If(Or(Cobj(t),anyof(nextT,['*','&'])),[C('对象声明')],[C('声明类型',t)])])])
proc('数组下标',[If(eq(item('引用',a),9),[C('字段整型下标')],[take('['),C('表达式'),take(']')])],'值')
proc('寻址',[If(eq(item('引用',a),1),[access('reference',a)],[access('address',a)]),*E('push rax'),If(isT('['),[If(eq(item('维数',a),0),[fail('不能索引标量')]),C('数组下标',a),If(eq(item('维数',a),2),[C('立即数',item('列宽',a)),*E('push rax'),C('二元运算','*'),C('数组下标',a),C('二元运算','+')]),*E('pop rcx','pop rax'),ins('sign extend subscript','4863c9'),If(eq(item('类型',a),'double'),[ins('lea rax,[rax+rcx*8]','488d04c8')],[ins('lea rax,[rax+rcx*4]','488d0488')]),*E('push rax')])],'值')
proc('取变量',[C('读取变量值',a),If(gt(index('内枚举名',item('类型',a)),0),[setv('结果类型',item('类型',a))]),If(eq(V('结果类型'),'ptr'),[setv('目标限定',plus(0,Or(gt(index('只读目标',a),0),And(gt(item('维数',a),0),gt(index('只读槽',a),0)))))])],'值')
proc('读取变量值',choose(eq(item('类型',a),'sit89'),[access('reference',a),*E('push rax'),setv('结果类型','sit89')],eq(item('类型',a),'charit89'),[access('reference',a),*E('push rax'),setv('结果类型','cp80')],eq(item('类型',a),'fstream'),[C('双向流状态',a)],eq(item('类型',a),'svec89'),[C('文本向量读',a)],anyof(item('类型',a),['argv84','roargv89']),[C('参数表读取',a)],eq(item('类型',a),'streambuf83'),[C('缓冲区取字节')],anyof(item('类型',a),['buf80','cp80']),[C('读可写字符',a)],eq(item('类型',a),'cstr'),[C('取只读字串',a)],eq(item('类型',a),'pptr'),[access('reference',a),*E('push rax'),setv('结果类型','pptr')],And(And(eq(item('类型',a),'int'),eq(item('维数',a),1)),Not(isT('['))),[C('寻址',a),setv('结果类型','ptr')],has(item('类型',a),'rptr:'),[If(anyof(t,['[','->']),[C('数组记录读',a,item('列宽',a))],[access('reference',a),*E('push rax'),setv('结果类型',item('类型',a))])],eq(item('类型',a),'dptr'),[access('reference',a),*E('push rax'),If(isT('['),[C('浮点指针下标'),ins('load heap double','58f20f1000'),C('压入小数')],[setv('结果类型','dptr')])],has(item('类型',a),'crefbag:'),[C('借用向量读取',a)],has(item('类型',a),'bag:'),[C('背包读',a,item('类型',a))],has(item('类型',a),'heap:'),[C('动态读',a,item('类型',a))],And(gt(index('记录名',item('类型',a)),0),gt(item('维数',a),0)),[C('数组记录读',a,item('类型',a))],anyof(item('类型',a),['ifstream','ofstream']),[C('文件状态',a)],eq(item('类型',a),'stream'),[access('reference',a),*eat('.','str','(',')'),*E('push rax'),setv('结果类型','string')],has(item('类型',a),'seq:'),[C('序列读取',a)],has(item('类型',a),'pair:'),[C('二元读取',a)],gt(index('类名',item('类型',a)),0),[C('实例读取',a)],[C('非类变量',a)]),'值')
proc('非类变量',[If(has(item('类型',a),'tplref:'),[C('模板引用读',a)],[If(Cobj(item('类型',a)),[C('对象值',a)],[C('普通取值',a)])])],'值')
proc('普通取值',choose(anyof(item('类型',a),wide),[access('reference',a),*E('push rax'),setv('结果类型','int')],eq(item('类型',a),'MSG'),[C('消息字段读',a)],eq(item('类型',a),'double'),[C('浮点读',a)],[C('整数取值',a)]),'值')
proc('整数取值',[If(gt(item('维数',a),0),[If(isT('['),[C('寻址',a),*E('pop rax'),ins('load element','8b00'),*E('push rax')],[C('寻址',a)])],[access('load',a),*E('push rax'),If(anyof(t,['++','--']),[C('检查写入',a),If(isT('++'),[access('inc',a)],[access('dec',a)]),adv])]),setv('结果类型',item('类型',a))],'值')
proc('原子',[setv('目标限定',0),setv('结果类型','int'),If(eq(char(t),"'"),[setv('结果类型','char')]),C('原子节点'),C('引用取值')])
# Delay coercion of the true arm until both types are known. No arm is re-evaluated.
proc('三元',[adv,C('条件标志'),jump('F','jz '),C('表达式'),take(':'),jump('T'),mark('F'),C('三元后支',q,kind)],'编号')
proc('三元后支',[C('表达式'),C('三元合流',q,a,kind)],'编号','值')
proc('三元合流',[
 If(And(anyof(a,['int','double','bool','char']),anyof(b,['int','double','bool','char'])),[
  If(Or(eq(a,'double'),eq(b,'double')),[
   C('提升小数'),jump('E'),mark('T'),setv('结果类型',a),C('提升小数'),mark('E')
  ],[mark('T'),If(Not(eq(a,b)),[setv('结果类型','int')])])
 ],[mark('T')])
],'编号','值','操作')
proc('表达式',[If(And(one(char(t),letter),eq(nextT,'=')),[C('赋值表达式')],[C('逻辑或'),If(isT('?'),[fresh,C('三元',label)])])])
proc('调用',[C('查名字',f),If(gt(index('类名',item('类型',slot)),0),[C('对象括号',slot)],[C('命名调用',f)])],'函数')
proc('命名调用',[If(And(anyof(f,['strlen','strcmp','strcpy','strcat']),And(eq(index('函数名',f),0),eq(index('原型名',f),0))),[C('字串库调用',f)],[C('普通命名调用',f)])],'函数')
proc('普通命名调用',[If(And(anyof(f,['getchar','putchar','exit']),And(eq(index('函数名',f),0),eq(index('原型名',f),0))),[C('标准字符调用',f)],[C('源程序调用',f)])],'函数')
proc('源程序调用',[If(gt(index('模板名',f),0),[C('模板调用',f,index('模板名',f))],[C('非模板调用',f)])],'函数')
proc('非模板调用',[If(gt(index('类工厂',f),0),[C('临时工厂',item('工厂类型',index('类工厂',f)),f)],[If(And(eq(V('模式'),'single'),gt(index('重载名',f),0)),[C('数值调用',f)],[C('原调用',f)])])],'函数')
proc('原调用',[adv,take('('),add('实参签名',''),add('调用名',f),add('实参数量',0),If(Not(isT(')')),[C('实参'),loop(Not(isT(',')),adv,C('实参'))]),take(')'),If(eq(V('COFF开关'),1),[C('签名调用',f)],[C('调用目标',f)]),pop('实参签名')],'函数')
proc('调用目标',[If(gt(index('函数名',f),0),[setv('结果类型',item('返回类型',index('函数名',f)))],[setv('结果类型',item('原型类型',index('原型名',f)))]),If(gt(index('记录名',kind),0),[C('准备记录返回',kind)]),If(eq(V('COFF开关'),1),[C('准备参数',item('实参数量'))]),C('分支','call ','e8',cat('fn:',f,'/',item('实参数量'))),If(eq(V('COFF开关'),1),[ins('restore caller stack','488b642440')]),If(gt(index('记录名',kind),0),[ins('discard result argument','4883c408')]),C('小端32',mul(item('实参数量'),8)),ins('discard arguments',disp('4881c4')),pop('实参数量'),pop('调用名'),If(gt(index('函数名',f),0),[setv('结果类型',item('返回类型',index('函数名',f)))],[setv('结果类型',item('原型类型',index('原型名',f)))]),If(And(eq(V('COFF开关'),1),eq(kind,'string')),[C('登记临时串')]),If(eq(kind,'double'),[C('压入小数')],E('push rax'))],'函数')
# The name and 1-based argument position are stable across nested calls.
# Record only value scalars: array and reference arguments carry addresses.
proc('登记数值形参',[
 setv('形参序号',1),repeat(num,
  If(And(eq(item('维数',V('形参序号')),0),anyof(item('类型',V('形参序号')),['double','int','bool'])),[
   add('数值形参键',cat(f,'/',V('形参序号'))),add('数值形参类型',item('类型',V('形参序号')))
  ]),inc('形参序号'))
],'函数')
proc('数值实参转换',[
 If(And(eq(V('COFF开关'),0),anyof(kind,['int','bool','char','double'])),[
  setv('目标形参',item('数值形参类型',index('数值形参键',cat(item('调用名'),'/',plus(item('实参数量'),1))))),
  If(eq(V('目标形参'),'bool'),[C('布尔化')]),
  If(eq(V('目标形参'),'double'),[C('提升小数')]),
  If(And(eq(V('目标形参'),'int'),eq(kind,'double')),[C('标量转换','int')])
 ])
])
proc('实参',[C('求调用实参',idx)])
proc('求调用实参',[C('一般实参'),If(And(eq(V('COFF开关'),1),gt(size('实参签名'),0)),[C('登记实参来源',a)]),C('登记实参')],'值')
proc('一般实参',[If(gt(index('引用位置',cat(item('调用名'),'/',plus(item('实参数量'),1))),0),[C('引用实值',plus(0,gt(index('只读引用参数',cat(item('调用名'),'/',plus(item('实参数量'),1))),0)))],[C('表达式'),C('检查指针参数'),C('数值实参转换')])])
proc('登记实参',[If(gt(size('实参签名'),0),[If(eq(V('COFF开关'),1),[add('参数队列',kind)]),node('data_replaceitemoflist',dict(INDEX=size('实参签名'),ITEM=cat(item('实参签名'),'_',kind)),L('实参签名'))]),setv('本次参数',plus(1,item('实参数量'))),pop('实参数量'),add('实参数量',V('本次参数'))])
proc('形参',[setv('指针自身限定',0),setv('形参限定',0),If(isT('const'),[adv,setv('形参限定',1)]),If(isT('std'),eat('std','::')),If(nested97,[C('嵌套枚举形参')],[If(And(isT('fstream'),eq(V('COFF开关'),1)),[adv,take('&'),append('签名','_fstream'),C('绑定','fstream',1)],[If(And(eq(V('COFF开关'),1),Or(isT('vector'),gt(index('文本向量别名',t),0))),[If(Or(Not(isT('vector')),Or(eq(at(2),'string'),And(eq(at(2),'std'),eq(at(4),'string')))),[C('向量传参声明')],[C('只读记录容器形参')])],[If(Not(Or(Or(gt(index('类名',t),0),gt(index('枚举名',t),0)),Or(gt(index('记录名',t),0),anyof(t,['int','bool','char','string','short','double','UINT']+wide)))),[fail('不支持的参数类型')]),If(And(eq(nextT,'*'),gt(index('记录名',t),0)),[append('签名',cat('_rptr:',t)),C('指针形参',t)],[append('签名',cat('_',t)),C('形参名',t)])])])]),C('登记限定'),inc('参数数')])
proc('指针形参',[adv,C('绑定记录指针',typ)],'类型名')
proc('形参名',[If(And(And(eq(V('COFF开关'),1),eq(V('当前类'),'')),And(eq(typ,'string'),eq(nextT,'&'))),[C('文本引用形参')],[C('非文本引用形参名',typ)])],'类型名')
proc('非文本引用形参名',[If(And(And(eq(V('COFF开关'),1),eq(V('当前类'),'')),And(eq(typ,'string'),Not(eq(nextT,'&')))),[adv,C('绑定','stringCopy89',1),inc('占用',8),node('data_replaceitemoflist',dict(INDEX=size(sym),ITEM=used),L('偏移'))],[C('基础形参名',typ)])],'类型名')
proc('基础形参名',[If(And(eq(typ,'char'),eq(nextT,'*')),[inc('游标',2),C('字符形参')],[C('非字符形参名',typ)])],'类型名')
proc('非字符形参名',[If(And(eq(typ,'int'),eq(nextT,'const')),[adv,setv('形参限定',1)]),If(And(eq(typ,'int'),eq(nextT,'*')),[C('整数指针形参')],[C('普通形参名',typ)])],'类型名')
proc('普通形参名',[adv,If(And(isT('&'),And(has(V('声明函数'),'#tpl#'),eq(index('类名',typ),0))),[adv,C('绑定模板引用',typ)],[C('非模板形参名',typ)])],'类型名')
proc('非模板形参名',[If(And(isT('&'),anyof(typ,['int','bool'])),[adv,add('引用位置',cat(V('声明函数'),'/',plus(num,1))),C('绑定','ref',1)],[If(And(isT('&&'),gt(index('类名',typ),0)),[If(eq(index('重载方法符号',V('声明函数')),0),[fail('E591 暂仅支持类重载的同类右值引用')]),adv],[If(isT('&'),[adv])]),C('绑定',typ,1)])],'类型名')
proc('函数体',[If(Not(eq(f,'main')),[setv('大入口帧',0)]),setv('直构词号',0),setv('直构槽',0),If(gt(index('类名',typ),0),[C('分析类返回',typ)]),setv('返回区峰值',0),setv('临时返回字节',0),If(gt(index('函数名',f),0),[fail('重复函数定义')]),add('函数名',f),add('返回类型',typ),setv('本函数返回',typ),setv('函数标记',f),If(And(eq(V('COFF开关'),1),Or(gt(index('内联方法名',f),0),Not(eq(V('静态作用类'),'')))),[add('内部函数标签',cat('fn:',f,'/',num))]),C('定位',cat('fn:',f,'/',num)),If(eq(V('大入口帧'),1),[ins('large entry frame','554889e54883e4f04881ec20080000'),ins('reserve additional entry storage','4881ec00100000'),C('入口取参')],[ins('frame: push rbp; mov rbp,rsp; align; reserve','554889e54883e4f04881ec20080000')]),If(eq(V('COFF开关'),1),[C('初始化临时串')]),setv('复制',1),If(Or(eq(typ,'LRESULT'),And(eq(V('COFF开关'),1),eq(V('当前类'),''))),[If(And(eq(typ,'LRESULT'),Not(eq(V('签名'),'_HWND_UINT_WPARAM_LPARAM'))),[fail('窗口过程签名不匹配')]),C('接收参数',num),C('向量参数副本',num)],[repeat(num,C('小端32',plus(16,mul(8,plus(minus(num,V('复制')),gt(index('记录名',typ),0))))),If(And(eq(item('类型',V('复制')),'double'),eq(item('维数',V('复制')),0)),[ins('receive double argument',disp('f20f1085')),C('小端32',minus(0,item('偏移',V('复制')))),ins('save double parameter',disp('f20f1185'))],[ins('load argument',disp('488b85')),access('parameter',V('复制'))]),If(And(gt(index('记录名',item('类型',V('复制'))),0),Not(Or(has(f,'#copy'),has(f,'#move')))),[C('传值记录',V('复制'),item('类型',V('复制')))]),inc('复制'))]),If(eq(f,'main'),[C('静态初始化',idx),C('全局数组初始化')]),If(Not(eq(V('当前类'),'')),[C('绑定成员',V('当前类')),If(And(isT(':'),gt(index('记录名',V('当前类')),0)),[C('构造成员',V('当前类'))])]),C('复合语句'),If(gt(plus(V('占用'),V('返回区峰值')),plus(2048,mul(4096,V('大入口帧')))),[fail('局部变量和临时返回区超过 2048 字节')]),If(eq(V('COFF开关'),1),[C('释放至',item('边界'))]),*E('xor eax, eax'),ins('leave; ret','c9c3')],'函数','类型名')
proc('函数',[setv('大入口帧',0),If(gt(index('模板名',f),0),[fail('E684 同名普通函数与模板暂不混用')]),setv('签名',''),setv('声明函数',f),inc('游标',2),take('('),C('进作用域'),setv('占用',0),setv('参数数',0),clear('本次缺省'),setv('含缺省',0),If(Not(isT(')')),[If(And(And(eq(f,'main'),Or(eq(V('模式'),'single'),eq(V('COFF开关'),1))),And(isT('int'),eq(at(2),','))),[C('入口形参')],[C('普通函数参数'),loop(Not(isT(',')),adv,C('普通函数参数'))])]),take(')'),If(And(eq(V('含缺省'),1),Or(Not(eq(V('模式'),'single')),Or(eq(f,'main'),eq(typ,'LRESULT')))),[fail('E523 此函数不支持默认参数')]),If(gt(index('类名',typ),0),[If(Not(eq(V('模式'),'single')),[fail('E601 类返回限单文件')]),If(eq(index('类工厂',f),0),[add('类工厂',f),add('工厂类型',typ),add('工厂参数数',num)],[If(Or(Not(eq(item('工厂类型',index('类工厂',f)),typ)),Not(eq(item('工厂参数数',index('类工厂',f)),num))),[fail('E601 类返回声明不匹配')])])]),If(eq(V('COFF开关'),1),[C('签名声明',f,typ)],[If(And(eq(V('模式'),'single'),And(Not(eq(f,'main')),Not(eq(typ,'LRESULT')))),[C('数值声明',f,typ)],[C('常规声明',f,typ)])]),C('出作用域')],'函数','类型名')
proc('常规声明',[C('登记数值形参',f),If(isT(';'),[add('原型名',f),add('原型类型',typ),adv],[C('函数体',f,typ)])],'函数','类型名')
# A case mismatch branches to the next comparison. A fallthrough skips that comparison.
proc('分支项',[take('case'),*choose(nested97,[C('嵌套枚举标签')],eq(nextT,'::'),[setv('枚举索引',index('枚举项',cat(t,'::',at(2)))),If(eq(V('枚举索引'),0),[fail('未知枚举标签')]),C('小端32',item('枚举数',V('枚举索引'))),inc('游标',2)],eq(char(t),"'"),[C('普通字符码'),C('小端32',V('字符码'))],gt(constid(t),0),[C('小端32',item('常量值',constid(t)))],one(char(t),digit),[C('小端32',t)],[fail('需要常量 case')]),ins('cmp eax, case',disp('3d')),adv,take(':'),jump('N','jnz '),C('分支主体'),jump('P'),mark('N'),If(isT('case'),[fresh,C('后继项',label)],[If(isT('default'),[adv,take(':'),C('分支主体')])]),mark('P')],'编号')
proc('分支主体',[loop(anyof(t,['case','default','}']),body)])
proc('后继项',[C('分支项',q)],'编号')
proc('选择',[adv,take('('),C('表达式'),C('收齐表达式'),*eat(')','{'),*E('pop rax'),add('跳出边界',size(sym)),add('循环出口',lab('E')),C('进作用域'),fresh,C('分支项',label),take('}'),C('出作用域'),pop('循环出口'),pop('跳出边界'),mark('E')],'编号')
proc('启动代码',[C('分支','call ','e8','fn:main/0'),*E('mov ecx, eax','call exit'),C('定位','containerFault'),ins('invalid operation exit code','b903000000'),C('分支','jmp ','e9','exitAligned'),C('定位','inputEnd'),*E('xor ecx, ecx'),C('定位','exitAligned'),ins('align nonreturning CRT call and reserve shadow space','4883e4f04883ec20'),*E('call exit')])
proc('编译单元',[loop(isT('<EOF>'),*choose(isT('inline'),[adv],And(eq(V('COFF开关'),1),gt(index('文本向量别名',t),0)),[C('函数',nextT,'sret89')],And(eq(V('COFF开关'),1),And(isT('std'),And(anyof(at(2),['fstream','string']),eq(at(4),'(')))),[inc('游标',2),C('函数',nextT,t)],And(isT('using'),eq(at(2),'=')),[adv,C('定义向量别名',t)],And(isT('typedef'),eq(nextT,'struct')),[inc('游标',2),setv('记录别名结束',t),C('字段定义',t),setv('记录别名结束','')],And(And(anyof(t,['void','int','bool','char','double']),gt(index('记录名',nextT),0)),And(eq(at(2),'::'),eq(at(4),'('))),[C('记录外置方法',nextT,cat(nextT,'::',at(3)),t)],And(eq(V('COFF开关'),1),And(isT('int'),And(eq(at(2),'::'),gt(index('静态成员名',cat(nextT,'::',at(3))),0)))),[C('静态成员定义',cat(nextT,'::',at(3)))],isT('template'),[C('登记函数模板')],And(gt(index('类名',t),0),And(eq(nextT,'&'),And(eq(at(2),t),eq(at(3),'::')))),[inc('游标',2),setv('类外返回','self_ref'),C('定义分派',t,at(2))],And(isT('int'),And(eq(nextT,'&'),eq(at(3),'::'))),[inc('游标',2),setv('类外返回','iref_rw'),C('定义分派',t,at(2))],And(isT('const'),And(eq(nextT,'int'),And(eq(at(2),'&'),eq(at(4),'::')))),[inc('游标',3),setv('类外返回','iref_ro'),C('定义分派',t,at(2))],isT('LRESULT'),[adv,C('函数',nextT,'LRESULT')],And(eq(V('COFF开关'),1),Or(isT('extern'),And(anyof(t,['int','double','char','bool']),anyof(at(2),[';','='])))),[C('导出数据')],And(isT('#'),anyof(nextT,['ifndef','define','endif'])),[C('保护宏')],And(isT('constexpr'),eq(at(3),'::')),[inc('游标',5),take(';')],And(isT('std'),anyof(at(2),['string','vector'])),[C('标准返回类型'),C('定义分派',t,at(2))],And(isT('std'),eq(item('Token',plus(idx,2)),'array')),[C('定长类型'),C('定长函数',t)],And(isT('const'),eq(nextT,'std')),[C('定长全局')],Or(And(isT('std'),eq(item('Token',plus(idx,2)),'optional')),Or(And(gt(index('类名',t),0),eq(nextT,'::')),And(gt(index('类名',nextT),0),eq(item('Token',plus(idx,2)),'::')))),[C('类外定义')],isT('namespace'),[adv,If(Not(isT('{')),[adv]),take('{'),inc('命名深度')],And(isT('}'),gt(V('命名深度'),0)),[adv,inc('命名深度',-1)],isT('enum'),[C('枚举声明')],isT('class'),[adv,C('声明类',t)],And(isT('constexpr'),gt(index('枚举名',nextT),0)),[adv,C('函数',nextT,t)],gt(index('枚举名',t),0),[C('函数',nextT,t)],isT('#'),[*eat('#','include','<'),If(anyof(t,['iostream','stdlib','cstdio','cstring','cmath','cstdlib','ctime','algorithm','vector','stdexcept','iomanip','limits','list','numeric','set','string','cctype','array','optional','fstream','sstream','utility','time','conio','windows']),[If(isT('windows'),[C('窗口常量')]),If(anyof(t,['conio','windows','time','stdlib']),[adv,*eat('.','h')],[adv])],[fail('不支持此头文件')]),take('>')],isT('using'),[adv,If(isT('namespace'),[adv,adv],[*eat('std','::'),If(Not(anyof(t,['cout','cin','endl','string','vector','cerr','ifstream','ofstream','getline'])),[fail('E881 不支持该 using 声明')]),adv]),take(';')],isT('struct'),[C('记录定义')],And(isT('const'),eq(nextT,'string')),[adv,add('静态声明',idx),loop(isT(';'),If(isT('<EOF>'),[fail('缺少分号')]),adv),adv],anyof(t,['constexpr','const']),[C('全局整常量')],Or(gt(index('类名',t),0),Or(gt(index('记录名',t),0),anyof(t,['int','char','void','bool','string','short','double']))),[C('函数',nextT,t)],[fail('需要函数或头文件')])),If(ok,[C('生成模板队列',idx)]),take('<EOF>')])

status=lambda s:setv('状态',s)
proc('编译',[status('分词中'),C('分词'),If(ok,[status('生成 x64'),setv('RVA',8192),If(Not(eq(V('模式'),'object')),[*E('sub rsp, 40'),C('启动代码')]),C('编译单元')])])
proc('全局整常量',[adv,take('int'),If(gt(constid(t),0),[fail('常量重复')]),add('常量名',t),adv,take('='),If(Not(one(char(t),digit)),[fail('仅支持十进制整常量')]),add('常量值',t),adv,take(';')])
proc('内建函数',[adv,take('('),C('表达式'),*choose(eq(a,'abs'),[*E('pop rax'),ins('abs eax','9931d029d0')],anyof(a,['max','min']),[take(','),C('表达式'),*E('pop rcx','pop rax','cmp eax, ecx'),If(eq(a,'max'),[ins('cmovl eax,ecx','0f4cc1')],[ins('cmovg eax,ecx','0f4fc1')])],[fail('不支持的 std 函数')]),take(')'),*E('push rax'),setv('结果类型','int')],'值')
proc('数组初值',[take('{'),access('address',a),ins('mov rdx,rax','4889c2'),C('立即数',arg('容量')),ins('zero elements','4889c131c089448afce2fa'),setv('初值索引',0),loop(isT('}'),If(isT('{'),[adv]),If(Not(lt(V('初值索引'),arg('容量'))),[fail('数组初值过多')]),C('表达式'),access('address',a),C('小端32',mul(V('初值索引'),4)),ins('pop rcx; store array initializer',disp('598988')),inc('初值索引'),If(And(eq(item('维数',a),2),isT('}')),[adv]),If(Not(isT('}')),[take(',')])),take('}')],'值','容量')
proc('写元素',[If(anyof(b,['++','--']),[*E('pop rax'),If(eq(b,'++'),[ins('inc [rax]','ff00')],[ins('dec [rax]','ff08')]),adv],[If(Not(anyof(b,['=','+=','-=','*=','/=','%=','&=','|=','^='])),[fail('需要数组赋值')]),If(Not(eq(b,'=')),[ins('load saved element','488b04248b0050')]),adv,C('表达式'),C('整型写入运算','int',b),*E('pop rax','pop rcx'),ins('store element','8901')])],'操作')
# Object grammar and storage
from streams import install_streams
install_streams(globals())
from diskblocks import install_disk
install_disk(globals())
from lines86 import install_lines86
install_lines86(globals())
from text87 import install_text87
install_text87(globals())
from stringvector89 import install_stringvector89
install_stringvector89(globals())
from fstream89 import install_fstream89
install_fstream89(globals())
from escapes89 import install_escapes89
install_escapes89(globals())
from adjacent_literals95 import install_adjacent_literals95
install_adjacent_literals95(globals())
from iterators89 import install_iterators89
install_iterators89(globals())
from arguments92 import install_arguments92
install_arguments92(globals())
from strings90 import install_strings90
install_strings90(globals())
from standard7 import install_standard
install_standard(globals())
from fixed import install_fixed
install_fixed(globals())
from containers import install_containers
install_containers(globals())
from classes import install_classes
install_classes(globals())
from records import install_records
install_records(globals())
from bags import install_bags
install_bags(globals())
from lifetime import install_lifetime
install_lifetime(globals())
from objects import install
install(globals())
proc('按键函数',[adv,*eat('(',')'),*E('save and align stack'),If(eq(a,'_kbhit'),E('call _kbhit'),E('call _getch')),*E('restore stack','push rax')],'值')
from scalar64 import install_scalars
install_scalars(globals())
install_window(globals())
from coff import install_coff
install_coff(globals())
from overload51 import install_overloads
install_overloads(globals())
from arithmetic62 import install_arithmetic
install_arithmetic(globals())
from temporary61 import install_temporaries
install_temporaries(globals())
from return60 import install_returns
install_returns(globals())
from bootstrap77 import install_stdio
install_stdio(globals())
from strings79 import install_strings79
install_strings79(globals())
from buffer80 import install_buffers
install_buffers(globals())
from preprocess81 import install_preprocessor
install_preprocessor(globals())
from stream83 import install_stream83
install_stream83(globals())
from argv84 import install_argv84
install_argv84(globals())
from template68 import install_templates
install_templates(globals())
from class71 import install_class_templates
install_class_templates(globals())
from copy58 import install_copy
install_copy(globals())
from subscript56 import install_subscript
install_subscript(globals())
from cv50 import install_cv
install_cv(globals())
proc('初始化',[setv('静态作用类',''),setv('运算写回词',0),setv('方法尾缀',''),setv('只读自身',0),setv('诊断点',''),setv('帧末端',0),setv('帧比较位置',0),setv('帧比较',0),setv('直接操作数',0),setv('负常量折叠',0),setv('比较末端',0),setv('直接分支',0),setv('寄存消除',0),setv('栈窗口',0),setv('栈消除',0),setv('窗口前缀',''),setv('压栈前缀',''),setv('持久字节',0),*[clear(n) for n in lists.copy().values() for n in [n[0]]],*[setv(n,0) for n in ['标签号','作用域','槽','命名深度']],setv('游标',1),setv('错误',''),setv('汇编',''),setv('EXE',''),setv('当前类',''),status('正在读取')])
from linker import install_linker
install_linker(globals())
save([C('构建任务'),If(And(ok,Not(eq(V('任务'),'compile'))),[status('回填跳转与构建 PE32+'),C('生成PE')]),If(And(ok,Not(eq(V('任务'),'compile'))),[node('localio_write',dict(FILE='main.s',TEXT=asm)),setv('错误',node('localio_error'))]),If(And(ok,Not(eq(V('任务'),'compile'))),[node('localio_binary',dict(HEX=V('EXE'))),setv('错误',node('localio_error'))]),If(ok,[If(eq(V('任务'),'compile'),[status('成功 · 目标模块')],[status('成功 · out/main.exe'),node('localio_launch',dict(HEX=V('EXE')))])],[status(cat('失败 · ',err))])])


