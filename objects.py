"""Scratch procedures for records, bounded string storage, containers and integer indirection."""
def install(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 # Raw string literals may use a bounded C++ delimiter; encode source backslashes
 # doubled so the common literal decoder preserves them byte-for-byte.
 rawDelim=V('原始定界符');rawEnd=V('原始结束符');rawMatch=V('原始匹配');rawIdx=V('原始匹配位')
 proc('原始结束匹配',[
  setv('原始匹配',0),
  If(exact(ch,')'),[
   setv('原始匹配',1),setv('原始匹配位',2),
   loop(Or(eq(rawMatch,0),gt(rawIdx,length(rawEnd))),
    If(Not(exact(char(src,plus(pos,minus(rawIdx,1))),char(rawEnd,rawIdx))),[setv('原始匹配',0)]),
    inc('原始匹配位'))])
 ])
 proc('原始字面量',[
  inc('字符位置',2),setv('原始定界符',''),
  loop(Or(gt(pos,length(src)),exact(ch,'(')),
   If(eq(length(rawDelim),16),[fail('E951 原始字符串定界符超过16个字符')]),
   If(Not(one(ch,letter+digit+"_{}[]#<>%:;.?*+-/^&|~!=,\"'")),[fail('E952 原始字符串定界符含非法字符')]),
   append('原始定界符',ch),step),
  If(gt(pos,length(src)),[fail('E953 原始字符串缺少左括号')]),
  step,setv('原始结束符',cat(')',rawDelim,quote)),setv('单词',quote),C('原始结束匹配'),
  loop(Or(gt(pos,length(src)),eq(rawMatch,1)),
   If(Or(exact(ch,'\\'),exact(ch,quote)),[append('单词','\\')]),
   append('单词',ch),step,C('原始结束匹配')),
  If(gt(pos,length(src)),[fail('E954 原始字符串未闭合')]),
  inc('字符位置',length(rawEnd)),append('单词',quote)
 ])
 def rt(name):return E('save and align stack','call '+name,'restore stack')
 def result(k):return setv('结果类型',k)
 def imm(op,h,val):return [C('小端32',val),ins(op,disp(h))]
 proc('字符函数',[adv,take('('),C('表达式'),take(')'),*E('pop rcx'),*choose(*[v for name in ['tolower','toupper','isalpha'] for v in (eq(a,name),rt(name))],[fail('未知字符函数')]),*E('push rax'),result('int')],'值')
 proc('字符串比较',[If(Not(And(eq(kind,'string'),anyof(b,['==','!=']))),[fail('需要两个字符串和相等运算符')]),*E('pop rdx','pop rcx'),*rt('strcmp'),*E('test eax, eax'),If(eq(b,'=='),E('sete al'),E('setne al')),*E('movzx eax, al','push rax'),result('int')],'操作')
 proc('新浮点数组',[*eat('new','double','['),C('表达式'),If(Not(eq(kind,'int')),[fail('需要整数长度')]),take(']'),*E('pop rcx'),ins('bytes for double[]','48c1e103'),*rt('malloc'),*E('push rax'),result('dptr')])
 proc('新整数',[*eat('new','int'),If(isT('['),[adv,C('表达式'),If(Not(anyof(kind,['int','char','bool'])),[fail('E732 整数数组需要整型长度')]),take(']'),*E('pop rcx'),ins('bytes for int[]','48c1e102'),*rt('malloc'),*E('push rax')],[If(isT('('),[adv,C('表达式'),take(')')],[C('立即数',0),*E('push rax')]),ins('sizeof int','b904000000'),*rt('malloc'),ins('initialize integer','59890850')]),result('ptr')])
 proc('静态初始化',[setv('静态序号',1),repeat(size('静态声明'),setv('游标',item('静态声明',V('静态序号'))),C('声明'),take(';'),inc('静态序号')),setv('游标',a)],'值')
 name=V('类型记号');field=V('字段键');fid=index('字段表',field); rec=arg('记录');obj=arg('对象');base=arg('基址');off=V('占用')
 proc('类型记号',[setv('类型记号',t),adv,*choose(eq(name,'vector'),[take('<'),setv('类型记号',cat('vector:',t)),add('向量名称',name),add('元素类型',t),adv,take('>')],eq(name,'set'),eat('<','char','>'),And(eq(name,'double'),isT('*')),[setv('类型记号','dptr'),adv],And(eq(name,'int'),anyof(t,['&','*'])),[If(isT('&'),[setv('类型记号','ref')],[If(eq(nextT,'*'),[adv,setv('类型记号','pptr')],[setv('类型记号','ptr')])]),adv],[])])
 proc('记录定义',[adv,C('字段定义',t)])
 proc('字段定义',[
  add('记录名',rec),add('可复制',1),add('字段起点',plus(size('字段表'),1)),adv,take('{'),setv('字段号',0),
  setv('方法开始',plus(size('成员名'),1)),setv('本类静态起点',plus(size('静态方法键'),1)),
  loop(isT('}'),*choose(
   isT('struct'),[C('嵌套类型声明',rec)],isT('enum'),[C('类内枚举',rec)],isT('static'),[adv,C('静态声明分派',rec)],
   isT('~'),[adv,take(rec),add('成员名',cat(rec,'::~',rec)),add('方法类型','void'),add('方法位置',idx),*eat('(',')'),C('跳过配对','{','}')],
   And(Or(eq(t,rec),isT('bool')),eq(nextT,'operator')),[C('登记二元成员',rec,t)],
   And(eq(t,rec),eq(nextT,'&')),[C('登记记录运算符',rec)],
   And(eq(t,rec),eq(nextT,'(')),[C('登记构造',rec)],
   And(Or(gt(index('记录名',t),0),anyof(t,['void','int','bool','char','double'])),eq(at(2),'(')),[C('记录方法',rec)],
   [If(isT('std'),eat('std','::')),C('类型记号'),C('记录字段',rec,name),loop(isT(';'),take(','),C('记录字段',rec,name)),take(';')])),
  add('字段数',V('字段号')),take('}'),If(eq(V('记录别名结束'),rec),[take(rec)]),take(';'),C('生成静态函数组',rec,idx),C('生成方法组',rec,idx)
 ],'记录')
 def vec(x):return gt(index('向量名称',x),0)
 def Cplain(x):return eq(item('可复制',index('记录名',x)),1)
 def record(x):return gt(index('记录名',x),0)
 proc('对象声明',[C('类型记号'),If(And(vec(name),Cplain(item('元素类型',index('向量名称',name)))),[C('背包声明',item('元素类型',index('向量名称',name)))],[C('已有对象声明')])])
 proc('已有对象声明',[If(Or(And(eq(name,'string'),Not(eq(nextT,'['))),anyof(name,['vector:int','vector:char'])),[C('动态声明',name)],[C('常规对象')])])
 proc('常规对象',[If(And(eq(name,'string'),eq(nextT,'[')),[setv('类型记号','vector:string'),add('向量名称',name),add('元素类型','string'),C('绑定',name,1)],[C('绑定',name,0)]),If(And(record(name),Cplain(name)),[C('值声明',size(sym),name,count)],[C('对象初值',name,size(sym))])])
 # Locals and initializer backing storage live in the active frame. Disp32 uses rbp, not rsp.
 proc('分配区',[inc('占用',a),If(gt(used,2048),[fail('对象空间超过 2048 字节')]),*imm('lea rax, frame block','488d85',minus(0,used))],'值')
 proc('对象初值',[If(isT('='),[adv]),*choose(eq(typ,'set'),[C('分配区',128),access('wide',obj),ins('zero ASCII set','4889c2b98000000031c088440affe2fa')],And(eq(typ,'string'),isT('(')),[adv,C('表达式'),take(','),C('表达式'),take(')'),C('分配区',256),access('wide',obj),ins('fill bounded string','5a594881f9ff0000007605b9ff000000c60408004885c97406885408ffe2fa')],eq(typ,'ref'),[C('引用实值',0),*E('pop rax'),access('wide',obj)],eq(typ,'dptr'),[C('指针右值',typ),If(Not(eq(kind,'dptr')),[fail('需要 double 指针')]),*E('pop rax'),access('wide',obj)],anyof(typ,['ptr','pptr']),[C('表达式'),C('校验指针',obj),If(Not(eq(kind,typ)),[fail('指针初始化类型不符')]),*E('pop rax'),access('wide',obj)],[C('聚合值',typ),*E('pop rax'),access('wide',obj)])],'类型名','对象')
 # Build a table of qwords after all child expressions have left one value each on the stack.
 proc('聚合值',[If(isT('{'),[adv,add('初值数',0),loop(isT('}'),C('初值成员',typ,item('初值数')),setv('暂数',plus(item('初值数'),1)),pop('初值数'),add('初值数',V('暂数')),If(Not(isT('}')),[take(',')])),take('}'),C('完成对象',item('初值数'),typ),pop('初值数')],[C('表达式')])],'类型名')
 proc('初值成员',[If(vec(typ),[C('聚合值',item('元素类型',index('向量名称',typ)))],[If(Not(record(typ)),[fail('需要结构体或向量')]),If(isT('.'),[adv,take(item('成员变量',index('成员键',cat(typ,'::',t)))),If(Not(eq(index('字段表',cat(typ,'.',item('Token',minus(idx,1)))),plus(a,item('字段起点',index('记录名',typ))))),[fail('E917 指定成员与声明顺序不一致')]),take('=')]),C('初始化字段',item('字段类型',plus(a,item('字段起点',index('记录名',typ)))))])],'类型名','值')
 proc('初始化字段',[C('聚合值',typ),If(eq(typ,'double'),[C('标量转换','double')])],'类型名')
 proc('完成对象',[If(And(record(typ),Not(eq(a,item('字段数',index('记录名',typ))))),[fail('结构体初值数量错误')]),C('分配区',mul(8,plus(a,1))),*imm('store count','48c700',a),setv('写偏移',mul(8,a)),repeat(a,*imm('copy aggregate slot','f20f1004244883c408f20f1180',V('写偏移')),inc('写偏移',-8)),*E('push rax')],'值','类型名')
 proc('对象值',[access('reference',a),*E('push rax'),result(item('类型',a)),If(eq(kind,'ref'),[ins('read int reference','588b0050'),result('int')]),loop(Not(anyof(t,['.','['])),If(isT('['),[C('对象索引',kind)],[adv,C('成员读取',kind)]))],'值')
 proc('对象索引',[adv,C('表达式'),take(']'),*E('pop rcx','pop rax'),*choose(eq(typ,'string'),[ins('read char','0fb60408'),result('char')],eq(typ,'ptr'),[ins('read int','4863c98b0488'),result('int')],vec(typ),[ins('read vector element','488b44c808'),result(item('元素类型',index('向量名称',typ)))],[fail('不支持此索引')]),*E('push rax')],'类型名')
 proc('成员读取',choose(And(record(typ),eq(nextT,'(')),[C('分派',typ,t)],And(eq(typ,'string'),isT('empty')),[*eat('empty','(',')'),ins('string empty','588038000f94c00fb6c050'),result('bool')],And(eq(typ,'string'),isT('find_last_not_of')),[fresh,C('末尾非空',label)],record(typ),[setv('字段键',cat(typ,'.',t)),If(eq(fid,0),[fail('未知结构体字段')]),If(eq(item('字段类型',fid),'double'),[*imm('load double field','58f20f1080',plus(8,item('字段偏移',fid))),C('压入小数')],[*imm('load field','58488b80',plus(8,item('字段偏移',fid))),*E('push rax')]),result(item('字段类型',fid)),adv],anyof(t,['length','size']),[adv,*eat('(',')'),If(eq(typ,'string'),[*E('pop rcx'),*rt('strlen')],[ins('read count','588b00')]),*E('push rax'),result('int')],And(eq(typ,'set'),isT('count')),[adv,take('('),C('表达式'),take(')'),ins('set count','59580fb6040850'),result('int')],[fail('未知成员操作')]),'类型名')
 proc('对象赋值',[access('reference',a),*E('push rax'),adv,*choose(eq(item('类型',a),'set'),[*eat('.','insert','('),C('表达式'),take(')'),ins('set insert','5958c6040801')],eq(item('类型',a),'ref'),[C('写元素',t)],isT('['),[adv,C('表达式'),take(']'),If(eq(item('类型',a),'string'),[take('='),C('表达式'),ins('write byte','58595a88040a')],[ins('int subscript address','59584863c9488d048850'),C('写元素',t)])],[fail('不支持的对象写入')])],'值')
 proc('范围循环',[*eat('for','(','char'),C('进作用域'),C('绑定','char',0),take(':'),C('查变量',t),C('遍历主体',slot,q),C('出作用域')],'编号')
 proc('遍历主体',[adv,take(')'),add('跳出边界',size(sym)),add('循环出口',lab('E')),add('继续边界',size(sym)),add('继续位置',lab('U')),inc('占用',8),add('迭代偏移',minus(0,used)),*imm('clear iterator','31c08985',item('迭代偏移')),mark('A'),access('reference',a),*imm('read iterator','8b8d',item('迭代偏移')),If(eq(item('类型',a),'set'),[ins('end ASCII','81f980000000'),jump('E','jz ')]),ins('next byte','0fb6040885c0'),If(eq(item('类型',a),'set'),[jump('U','jz '),ins('character index','89c8')],[jump('E','jz ')]),access('store',size(sym)),body,mark('U'),*imm('advance iterator','ff85',item('迭代偏移')),jump('A'),mark('E'),pop('迭代偏移'),pop('继续位置'),pop('继续边界'),pop('循环出口'),pop('跳出边界')],'值','编号')
