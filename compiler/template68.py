"""Generate Scratch procedures for lazy one- and two-type function templates with value and reference arguments."""
def install_templates(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 param=V('模板类型名');arity=V('模板参数数');name=V('模板函数名');kind68=V('推导类型');key=V('模板键')
 actual=item('调用类型串');pos68=V('模板实参位');src=char(actual,pos68)
 def replace(i,value):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=value),L('Token'))
 second=V('模板次类型名');other=arg('指定次类型');dual=Not(eq(item('模板次占位符',a),''))
 isSecond=And(Not(eq(second,'')),exact(t,second));placeholder=Or(exact(t,param),isSecond)
 proc('登记函数模板',[
  If(Not(Or(eq(V('模式'),'single'),eq(V('COFF开关'),1))),[fail('E681 模板需要单文件或 COFF 模式')]),*eat('template','<'),
  If(Not(anyof(t,['typename','class'])),[fail('E681 需要 typename 或 class')]),adv,
  If(Not(one(char(t),letter)),[fail('E681 需要模板类型名')]),setv('模板类型名',t),adv,
  setv('模板次类型名',''),If(isT(','),[adv,If(Not(anyof(t,['typename','class'])),[fail('E681 需要 typename 或 class')]),adv,
   If(Not(one(char(t),letter)),[fail('E681 需要类型名')]),If(exact(t,param),[fail('E701 重复模板类型名')]),setv('模板次类型名',t),adv]),
  If(Not(isT('>')),[fail('E681 最多两个类型参数')]),take('>'),
  # Decide after the template argument list. COFF methods use module-local symbols.
  If(isT('class'),[C('登记类模板',param,second)],
     [If(eq(V('模式'),'single'),[C('登记模板函数体')],[fail('E681 仅支持单文件函数模板')])])])
 proc('登记模板函数体',[
  If(Not(Or(placeholder,isT('void'))),[fail('E681 返回类型必须是模板类型参数或 void')]),add('模板起点',idx),adv,
  setv('模板函数名',t),If(Or(Not(one(char(t),letter)),placeholder),[fail('E681 非法模板函数名')]),
  If(Or(gt(index('模板名',name),0),Or(gt(index('函数名',name),0),gt(index('原型名',name),0))),[fail('E684 重复模板或同名函数')]),
  add('模板名',name),add('模板类参起点',size('模板参数类')),add('模板占位符',param),add('模板次占位符',second),setv('模板类型串',''),adv,take('('),setv('模板参数数',0),setv('模板形参串',''),
  If(isT(')'),[fail('E681 至少需要一个可推导的形参')]),C('模板形参'),loop(Not(isT(',')),adv,C('模板形参')),take(')'),
  add('模板类型位置',V('模板类型串')),add('模板传递方式',V('模板形参串')),add('模板元数',arity),If(Not(isT('{')),[fail('E681 需要模板函数体')]),If(ok,[C('跳过配对','{','}')]),add('模板终点',idx)])
 # Keep the parameter token as a placeholder. Erase the surrounding class syntax
 # in all three parallel lists before recording any following definition offsets.
 def erase76(n,i):return node('data_deleteoflist',dict(INDEX=i),L(n))
 def drop76(i):return [erase76(n,i) for n in ('Token','词地址','词源')]
 proc('登记依赖类参',[If(Or(Not(eq(item('类模板次参表',index('类模板名表',f)),'')),Not(And(eq(nextT,'<'),eq(at(3),'>')))),[fail('E761 仅支持单类型类模板引用')]),
  If(Not(eq(at(4),'&')),[fail('E761 类模板参数必须按引用传递')]),
  If(ok,[add('模板参数类',f),add('依赖类词位',idx),add('依赖类名称',f),*drop76(plus(idx,3)),*drop76(idx),*drop76(idx)])],'函数')
 proc('模板形参',[setv('模板只读',0),If(isT('const'),[setv('模板只读',1),adv]),
  If(gt(index('类模板名表',t),0),[C('登记依赖类参',t)],[add('模板参数类','')]),
  If(Not(placeholder),[fail('E681 需要模板类型')]),If(isSecond,[append('模板类型串','B')],[append('模板类型串','A')]),adv,
  *choose(eq(V('模板只读'),1),[If(Not(isT('&')),[fail('E681 需要 const T&')]),take('&'),append('模板形参串','k')],isT('&'),[append('模板形参串','r'),adv],[append('模板形参串','v')]),
  If(Or(Not(one(char(t),letter)),placeholder),[fail('E681 仅支持具名 T 或 T& 形参')]),adv,
  If(Not(anyof(t,[',',')'])),[fail('E681 不支持此模板形参形式')]),inc('模板参数数')])
 # Preserve explicit type and declaration index in procedure arguments across nested calls.
 types=['int','double','char','bool']; explicit=arg('指定类型');code=V('类型码')
 def top(n,x):return node('data_replaceitemoflist',dict(INDEX=size(n),ITEM=x),L(n))
 pair=And(dual,And(anyof(at(2),types),eq(at(3),'>')))
 proc('模板调用',[adv,If(isT('<'),[adv,
  If(Not(anyof(t,types)),[fail('E685 需要显式标量类型')]),
  If(eq(nextT,','),[If(Not(pair),[fail('E685 显式类型列表错误')]),If(ok,[C('模板传参',f,a,t,at(2))])],
   [If(Not(eq(nextT,'>')),[fail('E685 显式类型列表错误')]),If(ok,[C('模板传参',f,a,t,'')])])],[C('模板传参',f,a,'','')])],'函数','值')
 proc('模板传参',[If(Not(eq(explicit,'')),[adv,If(isT(','),[adv,adv]),take('>')]),take('('),add('调用名',f),add('调用类型串',''),add('实参数量',0),
  If(Not(isT(')')),[C('模板选参',a,explicit,other),loop(Not(isT(',')),adv,C('模板选参',a,explicit,other))]),
  If(Not(eq(item('实参数量'),item('模板元数',a))),[fail('E683 模板实参数量不符')]),
  If(ok,[C('推导模板',f,a,explicit,other)]),take(')'),If(ok,[C('调用目标',key)],[pop('调用名'),pop('实参数量')]),pop('调用类型串')],'函数','值','指定类型','指定次类型')
 ntharg=plus(item('实参数量'),1);mode=arg('传递方式');passing=char(item('模板传递方式',a),ntharg)
 proc('模板选参',[If(eq(char(item('模板类型位置',a),ntharg),'B'),[C('模板一参',passing,other,a)],[C('模板一参',passing,explicit,a)])],'值','指定类型','指定次类型')
 family=item('模板参数类',plus(item('模板类参起点',a),ntharg))
 proc('模板一参',[If(eq(family,''),[C('标量模板实参',mode,explicit)],[C('容器模板实参',family,mode,explicit)])],'传递方式','指定类型','值')
 proc('容器模板实参',[C('查名字',t),If(Or(eq(slot,0),Not(anyof(nextT,[',',')']))),[fail('E762 需要具名容器对象')]),
  If(And(eq(mode,'r'),gt(index('只读槽',slot),0)),[fail('E763 可写容器引用不能绑定 const 对象')]),
  If(ok,[C('核对容器实参',f,slot,explicit)])],'函数','传递方式','指定类型')
 element=item('类实例首类型',index('类实例名',item('类型',a)))
 proc('核对容器实参',[If(Not(exact(item('类型',a),cat(f,'#cls#',element))),[fail('E762 容器模板类型不匹配')]),
  If(And(Not(eq(explicit,'')),Not(eq(explicit,element))),[fail('E764 显式类型与容器元素不匹配')]),
  If(ok,[access('reference',a),*E('push rax'),adv,C('数值编码',element),top('调用类型串',cat(actual,code)),top('实参数量',ntharg)])],'函数','值','指定类型')
 proc('标量模板实参', [*choose(eq(mode,'r'),[C('模板左值')],eq(mode,'k'),[C('模板只读实参',explicit)],[C('模板数值',explicit)]),
  If(Not(anyof(kind,types)),[fail('E682 模板只支持标量')]),
  If(And(eq(mode,'r'),And(Not(eq(explicit,'')),Not(eq(kind,explicit)))),[fail('E686 引用实参与显式类型不符')]),
  C('数值编码',kind),top('调用类型串',cat(actual,code)),top('实参数量',ntharg)],'传递方式','指定类型')
 proc('模板数值',[C('表达式'),If(Not(anyof(kind,types)),[fail('E682 模板只支持标量')]),
  If(And(ok,And(Not(eq(explicit,'')),Not(eq(kind,explicit)))),[
   *choose(eq(explicit,'bool'),[C('布尔化')],eq(explicit,'char'),[fail('E685 暂不支持隐式窄化为 char')],[C('标量转换',explicit)]),setv('结果类型',explicit)])],'指定类型')
 # Reference slots hold a pointer, including when forwarding another reference.
 # Integer refs use the existing int& representation; the other three preserve their type.
 st=item('类型',a)
 proc('绑定模板引用',[If(eq(typ,'int'),[C('绑定','ref',1)],[C('绑定',cat('tplref:',typ),1)])],'类型名')
 proc('模板基础类型',choose(eq(st,'ref'),[setv('结果类型','int')],
  *[x for ty69 in types for x in (eq(st,'tplref:'+ty69),[setv('结果类型',ty69)])],[setv('结果类型',st)]),'值')
 proc('模板左值',[C('查名字',t),If(eq(slot,0),[fail('E686 T& 需要可写左值')],[C('模板左值地址',slot,0)])])
 # Bind matching names and whole array elements directly; materialize converted expressions once.
 proc('模板只读实参',[C('查名字',t),C('模板只读选择',slot,explicit)],'指定类型')
 scan=V('模板下标探针');level=V('模板下标层');tok=item('Token',scan)
 proc('模板只读选择',[setv('模板直接绑定',0),If(gt(a,0),[C('模板基础类型',a),
  If(And(anyof(kind,types),Or(eq(explicit,''),eq(explicit,kind))),[
   If(And(eq(item('维数',a),0),anyof(nextT,[',',')'])),[setv('模板直接绑定',1)]),
   If(And(gt(item('维数',a),0),eq(nextT,'[')),[setv('模板下标探针',plus(idx,1)),setv('模板下标层',0),
    loop(Or(gt(scan,size('Token')),And(eq(level,0),Not(eq(tok,'[')))),If(eq(tok,'['),[inc('模板下标层')]),If(eq(tok,']'),[inc('模板下标层',-1)]),inc('模板下标探针')),
    If(anyof(tok,[',',')']),[setv('模板直接绑定',1)])])])]),
  If(eq(V('模板直接绑定'),1),[C('模板左值地址',a,1)],[C('模板数值',explicit),If(ok,[C('模板临时地址')])])],'值','指定类型')
 proc('模板临时地址',[inc('占用',8),If(gt(used,2048),[fail('引用临时空间不足')]),C('小端32',minus(0,used)),
  If(eq(kind,'double'),[C('弹出小数'),ins('store const double temporary',disp('f20f1185'))],[*E('pop rax'),ins('store const scalar temporary',disp('8985'))]),
  ins('address const reference temporary',disp('488d85')),*E('push rax')])
 proc('模板左值地址',[If(And(eq(arg('只读'),0),gt(index('只读槽',a),0)),[fail('E686 T& 不能绑定 const 对象')]),
  *choose(And(gt(item('维数',a),0),And(eq(nextT,'['),anyof(st,types))),[adv,C('寻址',a)],
   And(eq(item('维数',a),0),anyof(nextT,[',',')'])),[adv,C('整数左值地址',a)],
   [fail('E686 T& 需要可写变量或数组元素')]),
  If(Not(anyof(t,[',',')'])),[fail('E686 T& 不能绑定临时表达式')]),C('模板基础类型',a)],'值','只读')
 proc('模板引用读',[access('reference',a),If(eq(st,'tplref:double'),[ins('read double reference','f20f1000'),C('压入小数')],
  [*E('push rax'),ins('read scalar reference','588b0050'),C('模板基础类型',a)])],'值')
 proc('模板引用写',[access('reference',a),*E('push rax'),adv,If(eq(st,'tplref:double'),[C('写小数元素',t)],[C('写元素',t)])],'值')
 # Unify each placeholder independently, in declaration order.
 last=V('次推导类型');ret=item('Token',item('模板起点',a))
 def unify(var):return [If(And(Not(eq(V(var),'')),Not(eq(V(var),V('当前实参类型')))),[fail('E682 模板类型推导冲突')]),setv(var,V('当前实参类型'))]
 proc('推导模板',[setv('推导类型',explicit),setv('次推导类型',other),setv('模板实参位',1),repeat(length(actual),
  *choose(*[z for c,ty in zip('idcb',types) for z in (eq(src,c),[setv('当前实参类型',ty)])],[fail('E682 不支持的实参类型')]),
  If(eq(char(item('模板类型位置',a),pos68),'B'),unify('次推导类型'),unify('推导类型')),inc('模板实参位')),
  If(Or(eq(kind68,''),And(dual,eq(last,''))),[fail('E702 无法推导全部模板类型，请显式指定')]),
  setv('模板键',cat(f,'#tpl#',kind68)),If(dual,[append('模板键',cat(',',last))]),
  If(And(ok,eq(index('模板实例名',key),0)),[add('模板实例名',key),add('实例定义号',a),add('实例类型',kind68),add('实例次类型',last),add('原型名',key),
   *choose(eq(ret,'void'),[add('原型类型','void')],exact(ret,item('模板次占位符',a)),[add('原型类型',last)],[add('原型类型',kind68)])])],'函数','值','指定类型','指定次类型')
 # Save original spellings so each specialization starts from the same token stream.
 cursor=V('模板扫描位');queue=V('模板队列位');seq=arg('定义号');ty=arg('具体类型');token=item('Token',cursor)
 proc('生成模板队列',[setv('模板队列位',1),loop(gt(queue,size('模板实例名')),
  C('生成模板实例',item('实例定义号',queue),item('模板实例名',queue),item('实例类型',queue),item('实例次类型',queue)),inc('模板队列位')),setv('游标',a)],'值')
 def substitute(value):
  dep=index('依赖类词位',cursor)
  return [add('替换位置',cursor),add('替换原词',token),If(gt(dep,0),[replace(cursor,cat(item('依赖类名称',dep),'#cls#',value))],[replace(cursor,value)])]
 proc('生成模板实例',[clear('替换位置'),clear('替换原词'),setv('模板扫描位',item('模板起点',seq)),
  repeat(minus(item('模板终点',seq),cursor),If(exact(token,item('模板占位符',seq)),substitute(ty),
   [If(And(Not(eq(other,'')),exact(token,item('模板次占位符',seq))),substitute(other))]),inc('模板扫描位')),
  setv('游标',item('模板起点',seq)),C('函数',f,t),
  repeat(size('替换位置'),replace(item('替换位置'),item('替换原词')),pop('替换位置'),pop('替换原词'))],'定义号','函数','具体类型','指定次类型')
