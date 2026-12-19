"""Build Scratch overload resolution: scalar values, integer references and pointers."""
def install_overloads(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 codes={'int':'i','double':'d','bool':'b','char':'c'}
 def change(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def top(n,x):return change(n,size(n),x)
 seqid=V('重载序');sig=V('参数编码');symbol=V('重载符号');actual=item('调用类型串')
 proc('数值编码',choose(*[v for k,vv in codes.items() for v in (eq(a,k),[setv('类型码',vv)])],[setv('类型码','?')]),'值')
 # Store token offsets, not evaluated values. Only the selected declaration emits defaults.
 proc('普通函数参数',[C('形参'),C('读取缺省')])
 proc('读取缺省',[If(isT('='),[
  adv,setv('含缺省',1),add('本次缺省',idx),setv('带符号',0),
  If(anyof(t,['+','-']),[setv('带符号',1),adv]),
  *choose(one(char(t),digit),[If(And(Not(has(t,'.')),Or(gt(t,2147483647),And(gt(length(t),1),eq(char(t),'0')))),[fail('E523 默认整数超出范围或格式不支持')])],
   And(eq(V('带符号'),0),Or(anyof(t,['true','false']),eq(char(t),"'"))),[],[fail('E523 默认值需为数值、布尔或字符字面量')]),
  adv,If(Not(anyof(t,[',',')'])),[fail('E523 默认值暂不支持表达式')])],[add('本次缺省',0)])])
 # The same signature can acquire additional defaults at later declarations.
 pos51=V('缺省位');cursor51=plus(item('缺省起点',seqid),pos51)
 proc('合并默认参数',[setv('缺省位',1),setv('已见缺省',0),setv('必需数',0),repeat(num,
  If(gt(item('本次缺省',pos51),0),[If(gt(item('缺省词号',cursor51),0),[fail(cat('E521 重复指定默认参数: ',f,' #',pos51))],[change('缺省词号',cursor51,item('本次缺省',pos51))])]),
  If(gt(item('缺省词号',cursor51),0),[setv('已见缺省',1)],[If(eq(V('已见缺省'),1),[fail(cat('E522 默认参数后缺少默认值: ',f,' #',pos51))]),inc('必需数')]),inc('缺省位')),
  change('最少参数',seqid,V('必需数'))],'函数')
 proc('补齐数值参数',[setv('缺省位',plus(length(actual),1)),repeat(minus(length(item('重载形参',a)),length(actual)),
  C('发出默认实参',item('缺省词号',plus(item('缺省起点',a),pos51)),idx),inc('缺省位'))],'值')
 proc('发出默认实参',[setv('游标',a),C('原子'),C('数值编码',kind),top('调用类型串',cat(actual,V('类型码'))),top('实参数量',plus(item('实参数量'),1)),setv('游标',arg('恢复点'))],'值','恢复点')
 # Keep the first declaration's existing name. Later overloads carry a type suffix.
 proc('数值声明',[setv('参数编码',''),setv('重载序',1),repeat(num,
  C('数值编码',item('类型',seqid)),
  If(eq(item('类型',seqid),'ref'),[If(gt(index('只读槽',seqid),0),[setv('类型码','s')],[setv('类型码','r')])]),
  If(Or(eq(item('类型',seqid),'ptr'),And(eq(item('类型',seqid),'int'),eq(item('维数',seqid),1))),
    [If(gt(index('只读目标',seqid),0),[setv('类型码','q')],[setv('类型码','p')])],
    [If(gt(item('维数',seqid),0),[setv('类型码','?')])]),
  If(And(anyof(V('类型码'),['r','s','p','q']),gt(item('本次缺省',seqid),0)),[fail('E523 引用和指针形参暂不支持默认值')]),append('参数编码',V('类型码')),inc('重载序')),
  If(Or(has(sig,'?'),Not(anyof(typ,['int','bool','char','double','void']))),[
   If(eq(V('含缺省'),1),[fail('E523 仅数值函数支持默认参数')]),If(gt(index('重载名',f),0),[fail('E515 暂不支持此复合类型参与重载')]),add('非数值函数',f),C('常规声明',f,typ)],
  [If(gt(index('非数值函数',f),0),[fail('E515 暂不支持此复合类型参与重载')]),
   C('登记重载',f,typ),If(And(Not(isT(';')),gt(index('函数名',symbol),0)),[fail(cat('E514 重复函数定义: ',f))]),
   If(ok,[C('常规声明',symbol,typ)])])],'函数','类型名')
 # A method signature excludes the hidden receiver. Both paths share this table.
 proc('登记重载',[
   setv('重载序',index('重载键',cat(f,'@',sig,V('方法尾缀')))),If(eq(seqid,0),[
    setv('重载符号',f),If(gt(index('重载名',f),0),[setv('重载符号',cat(f,'@',sig,V('方法尾缀')))]),
    add('重载名',f),add('重载键',cat(f,'@',sig,V('方法尾缀'))),add('重载形参',sig),add('重载返回',typ),add('重载目标',symbol),setv('重载序',size('重载名')),add('最少参数',num),add('缺省起点',size('缺省词号')),repeat(num,add('缺省词号',0))],
   [setv('重载符号',item('重载目标',seqid)),If(Not(eq(item('重载返回',seqid),typ)),[fail(cat('E513 仅返回类型不同或声明冲突: ',f))])]),
   If(Or(has(sig,'r'),has(sig,'s')),[add('有引用候选',f)]),
   If(ok,[C('合并默认参数',f)])],'函数','类型名')
 # Argument types live on a stack so the inner call never overwrites its caller.
 # Actual l/k denotes a writable/readonly int lvalue passed as an address.
 # Keep addresses only for calls which may bind references. Everything else is
 # evaluated once by the ordinary expression parser, including nested calls.
 proc('一般实值',[C('表达式'),C('数值编码',kind),
  If(And(gt(index('类名',kind),0),has(cat(':',item('调用名')),cat(':',kind,'::'))),[setv('类型码','v')]),If(eq(kind,'ptr'),[If(eq(V('目标限定'),1),[setv('类型码','q')],[setv('类型码','p')])])])
 proc('左值编码',[If(eq(a,1),[setv('类型码','k')],[setv('类型码','l')])],'值')
 proc('候选左值',[adv,C('引用地址',a),C('左值编码',plus(0,Or(gt(index('只读目标',a),0),And(Not(eq(item('类型',a),'ptr')),gt(index('只读槽',a),0)))))],'值')
 # Only consume a subscript as an alias when it spans the entire argument.
 scan=V('下标探针');level=V('下标层');tok=item('Token',scan)
 proc('探测下标',[setv('下标探针',plus(idx,2)),setv('下标层',1),loop(Or(eq(level,0),gt(scan,size('Token'))),If(eq(tok,'['),[inc('下标层')]),If(eq(tok,']'),[inc('下标层',-1)]),inc('下标探针')),
  If(anyof(tok,[',',')']),[If(gt(index('类名',item('类型',a)),0),[C('下标作实参',a)],[C('候选左值',a)])],[C('一般实值')])],'值')
 proc('选取实值',[C('查名字',t),*choose(
   And(gt(slot,0),And(anyof(nextT,[',',')']),And(anyof(item('类型',slot),['int','ref']),eq(item('维数',slot),0)))),[C('候选左值',slot)],
   And(eq(nextT,'['),Or(gt(index('类名',item('类型',slot)),0),Or(eq(item('类型',slot),'ptr'),And(eq(item('类型',slot),'int'),eq(item('维数',slot),1))))),[C('探测下标',slot)],
   And(isT('*'),anyof(at(2),[',',')'])),[adv,C('原子'),If(Not(eq(kind,'ptr')),[fail('E506 引用解引用需要 int 指针')]),C('左值编码',V('目标限定'))],
   [C('一般实值')])])
 proc('数值一参',[If(And(has(item('调用名'),'::'),And(isT('std'),And(eq(nextT,'::'),eq(at(2),'move')))),[C('移动实值',0)],[If(gt(index('有引用候选',item('调用名')),0),[C('选取实值')],[C('一般实值')])]),top('调用类型串',cat(actual,V('类型码'))),top('实参数量',plus(item('实参数量'),1))])
 proc('数值调用',[adv,take('('),add('调用起点',idx),add('调用类型串',''),add('调用名',f),add('实参数量',0),
  If(Not(isT(')')),[C('数值一参'),loop(Not(isT(',')),adv,C('数值一参'))]),
  If(ok,[C('选重载',f)]),take(')'),If(ok,[C('补齐数值参数',V('胜者')),C('转换栈参数',item('重载形参',V('胜者'))),C('调用目标',item('重载目标',V('胜者')))],
   [pop('实参数量'),pop('调用名')]),pop('调用类型串'),pop('调用起点')],'函数')
 # Each viable signature competes using only explicitly supplied arguments.
 i=V('重载参数位');src=char(actual,i);target=char(item('重载形参',seqid),i);rank=V('转换代价')
 # A nonviable candidate cannot influence a different argument's best conversion.
 # Compare candidates pairwise: adding const loses to a mutable reference, but
 # both an exact by-value match and either direct reference binding can tie.
 lhs=anyof(src,['l','k']);ptr=anyof(src,['p','q'])
 proc('单参代价',choose(
  eq(src,target),[setv('转换代价',0)],
  And(eq(src,'m'),eq(target,'v')),[setv('转换代价',1)],
  Or(eq(src,'m'),eq(target,'m')),[setv('转换代价',9)],
  And(eq(src,'p'),eq(target,'q')),[setv('转换代价',1)],
  Or(Or(ptr,eq(src,'v')),anyof(target,['p','q','v'])),[setv('转换代价',9)],
  eq(target,'r'),[If(eq(src,'l'),[setv('转换代价',0)],[setv('转换代价',9)])],
  And(eq(src,'l'),eq(target,'s')),[setv('转换代价',1)],
  And(anyof(src,['i','l','k']),anyof(target,['s','i'])),[setv('转换代价',0)],
  And(anyof(src,['b','c']),anyof(target,['i','s'])),[setv('转换代价',2)],
  [setv('转换代价',3)]))
 proc('候选评分',[setv('重载参数位',1),setv('候选分',''),repeat(length(actual),C('单参代价'),append('候选分',rank),inc('重载参数位')),
  If(Not(has(V('候选分'),'9')),[add('候选序',seqid),add('候选分表',V('候选分'))])])
 j=V('对手序');left=char(item('候选分表',seqid),i);right=char(item('候选分表',j),i)
 # Only int vs const int& needs a tie override. int vs int& already scores 0:0.
 def formal(n):return char(item('重载形参',item('候选序',n)),i)
 value_tie=And(eq(src,'l'),anyof(cat(formal(seqid),formal(j)),['is','si']))
 def readonly(n):return gt(index('只读重载序',item('候选序',n)),0)
 # Rank the receiver as one more argument, not a global preference.
 proc('比较候选',[setv('更好',plus(0,And(Not(readonly(seqid)),readonly(j)))),setv('更差',plus(0,And(readonly(seqid),Not(readonly(j))))),setv('重载参数位',1),repeat(length(actual),
  If(Not(value_tie),[If(lt(left,right),[setv('更好',1)]),If(gt(left,right),[setv('更差',1)])]),inc('重载参数位')),
  If(Or(eq(V('更好'),0),eq(V('更差'),1)),[setv('优胜',0)])])
 proc('无可行函数',[setv('游标',item('调用起点')),*choose(
  And(eq(V('同名数'),1),eq(V('唯一签名'),'r')),[If(eq(actual,'k'),[fail('E505 int& 不能绑定 const 对象')],[fail('E506 int& 需要可修改的整数左值')])],
  And(eq(actual,'q'),eq(V('唯一签名'),'p')),[fail('E503 指针实参丢失 const 限定')],
  [fail(cat('E511 无匹配重载: ',f,'(',actual,')'))])],'函数')
 proc('选重载',[clear('候选序'),clear('候选分表'),setv('同名数',0),setv('唯一签名',''),setv('重载序',1),
  repeat(size('重载名'),If(And(exact(item('重载名',seqid),f),And(Not(lt(length(actual),item('最少参数',seqid))),Not(gt(length(actual),length(item('重载形参',seqid)))))),[If(Not(And(And(has(f,'::'),eq(item('接收限定'),1)),eq(index('只读重载序',seqid),0))),[inc('同名数'),setv('唯一签名',item('重载形参',seqid)),C('候选评分')])]),inc('重载序')),
  setv('胜者',0),setv('胜者数',0),setv('重载序',1),repeat(size('候选序'),setv('优胜',1),setv('对手序',1),repeat(size('候选序'),If(Not(eq(seqid,j)),[C('比较候选')]),inc('对手序')),
   If(eq(V('优胜'),1),[inc('胜者数'),setv('胜者',item('候选序',seqid))]),inc('重载序')),
  If(Or(eq(size('候选序'),0),has(actual,'?')),[C('无可行函数',f)],[If(Not(eq(V('胜者数'),1)),[fail(cat('E512 重载调用有歧义: ',f,'(',actual,')'))])])],'函数')
 # Convert already evaluated arguments in place. Recompute disp32 after conversion;
 # pop restores the original RSP before a result is stored back into its slot.
 dst=char(a,i);offset=mul(minus(length(actual),i),8)
 proc('转换栈参数',[setv('重载参数位',1),repeat(length(actual),If(Not(Or(Or(eq(src,dst),And(eq(src,'m'),eq(dst,'v'))),Or(And(lhs,anyof(dst,['r','s'])),And(eq(src,'p'),eq(dst,'q'))))),[
  C('小端32',offset),If(eq(src,'d'),[ins('load double argument',disp('f20f108424')),C('压入小数')],[ins('load scalar argument',disp('ffb424'))]),
  If(lhs,[ins('load int from alias','588b0050')]),
  If(eq(src,'d'),[setv('结果类型','double')],[setv('结果类型','int')]),
  *choose(eq(dst,'d'),[C('提升小数'),C('弹出小数'),C('小端32',offset),ins('store double argument',disp('f20f118424'))],
   [If(eq(dst,'b'),[C('布尔化')],[If(eq(src,'d'),[C('标量转换','int')])]),*E('pop rax'),
    If(eq(dst,'s'),[inc('占用',8),If(gt(used,2048),[fail('引用临时空间不足')]),C('小端32',minus(0,used)),ins('save const int temporary',disp('8985')),ins('bind const int temporary',disp('488d85'))]),
    If(eq(dst,'c'),[ins('narrow signed char','c1e018b918000000d3f8')]),C('小端32',offset),ins('store scalar argument',disp('48898424'))])]),inc('重载参数位'))],'值')
