"""Generate token preprocessing in Scratch; keep positions and sources paired with tokens."""
def install_preprocessor(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 # Freeze the lexer reporters here: the generator reuses short names in later passes.
 src=V('源码');pos=V('字符位置');ch=char(src,pos);word=V('单词');end=gt(pos,length(src));step=inc('字符位置')
 a=arg('值');f=arg('函数');idx=V('游标');t=item('Token',idx);adv=inc('游标');ok=eq(V('错误'),'')
 cols=('Token','词地址','词源')
 def remove(i):return [node('data_deleteoflist',dict(INDEX=i),L(n)) for n in cols]
 def insert(i,x,p,s):return [node('data_insertatlist',dict(INDEX=i,ITEM=v),L(n)) for n,v in zip(cols,(x,p,s))]
 def change(n,i,x):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=x),L(n))
 def discard():return [pop(n) for n in cols]
 live=V('预启用');begin=V('预起点');line=V('指令起点');tail=size('Token');name=V('预名称');found=V('预宏号');scan=V('预扫描');arity=V('预元数');directive=V('预指令')
 def atline(i):return item('Token',plus(line,i))
 def diag(msg):return [setv('游标',line),fail(msg)]
 def reset():return setv('预起点',plus(tail,1))
 def dropdir():return loop(lt(tail,line),*discard())
 # Before a directive changes the macro table, finish the preceding run of tokens.
 # Provide target properties, without claiming an MSVC or GCC frontend.
 proc('目标宏初始化',[
  # A fresh macro table must reset all index-aligned columns before adding builtins.
  *[clear(k) for k in ('预宏名','预参数数','预正文始','预正文末','预正文','预形参号','预父态','预条件位','预否则','预命中')],
  setv('包含深度',0),
  *[C('定义目标宏',key,value) for key,value in [('_WIN32','1'),('_WIN64','1'),('_M_X64','100'),('_M_AMD64','100'),('__cplusplus','199711L')]]])
 proc('定义目标宏',[
  add('预宏名',a),add('预参数数',-1),add('预正文始',size('预正文')),
  add('预正文',f),add('预形参号',0),add('预正文末',size('预正文'))],'值','函数')
 proc('文件词流',[C('预处理文件',size('预父态'),V('文件名'))])
 proc('预处理文件',[setv('字符位置',1),loop(end,
  If(exact(ch,'#'),[C('展开前段'),If(ok,[C('读预指令',a,f)])],
   [C('分词一步'),If(And(eq(live,0),gt(length(word),0)),discard())])),
  If(ok,[C('展开前段')]),If(And(ok,gt(size('预父态'),a)),[add('Token','#'),add('词地址',item('预条件位')),add('词源',src),setv('游标',tail),fail('E811 缺少 #endif')]),If(And(Not(ok),eq(V('预诊断文件'),'')),[setv('预诊断文件',f)]),setv('文件名',f)],'值','函数')
 # Keep the original source offsets while consuming escaped physical newlines
 # between tokens in preprocessor directives (both LF and CRLF).
 following=char(src,plus(pos,1))
 # LocalIO reads UTF-8 text in universal-newline mode. Consume the backslash
 # and one LF only. Never treat the next LF as half of a second line ending.
 continuation=And(exact(ch,'\\'),exact(following,'\n'))
 proc('指令续行',[inc('字符位置',2)])
 proc('读预指令',[setv('指令起点',plus(tail,1)),loop(Or(end,Or(exact(ch,'\n'),exact(ch,'\r'))),
  If(continuation,[C('指令续行')],[If(one(ch,digit),[C('预数字记号')],[C('分词一步')])])) ,
  setv('预指令',atline(1)),setv('预名称',atline(2)),C('查预宏',name),
  *choose(anyof(directive,['ifdef','ifndef','if']),[C('预条件入栈'),dropdir()],
   anyof(directive,['elif','else']),[C('预条件续支',a),dropdir()],
   eq(directive,'endif'),[If(Not(gt(size('预父态'),a)),diag('E811 多余的 #endif'),
    [If(Not(eq(tail,plus(line,1))),diag('E811 #endif 后有多余内容')),setv('预启用',item('预父态')),pop('预父态'),pop('预条件位'),pop('预否则'),pop('预命中')]),dropdir()],
   eq(live,0),[dropdir()],eq(directive,'define'),[C('定义预宏'),dropdir()],
   eq(directive,'undef'),[If(gt(found,0),[change('预宏名',found,'')]),dropdir()],
   And(eq(directive,'pragma'),eq(name,'once')),[add('单次包含',f),dropdir()],
   eq(directive,'error'),diag(cat('E829 #error ',name)),
   eq(directive,'include'),[If(eq(char(name),quote),[If(Not(eq(tail,plus(line,2))),diag('E816 头文件指令格式错误')),
    If(ok,[setv('预起点',line),C('展开文件',name,src,pos,f)])])],
   diag('E816 不支持的预处理指令')),reset()],'值','函数')
 # Scratch list lookup folds case. Compare macro and formal names exactly.
 proc('查预宏',[setv('预宏号',size('预宏名')),loop(Or(eq(found,0),exact(item('预宏名',found),a)),inc('预宏号',-1))],'值')
 proc('定义预宏',[If(Not(one(char(name),letter)),diag('E812 宏名无效')),
  If(gt(found,0),[change('预宏名',found,'')]),add('预宏名',name),setv('预扫描',plus(line,3)),setv('预元数',-1),clear('预形参'),
  If(And(eq(item('Token',scan),'('),eq(item('词地址',scan),plus(item('词地址',plus(line,2)),length(name)))),[
   inc('预扫描'),setv('预元数',0),If(Not(eq(item('Token',scan),')')),[C('预形参一项'),loop(Not(eq(item('Token',scan),',')),inc('预扫描'),C('预形参一项'))]),
   If(Not(eq(item('Token',scan),')')),diag('E812 宏形参不完整')),inc('预扫描')]),
  add('预参数数',arity),add('预正文始',size('预正文')),loop(gt(scan,tail),
   If(exact(item('Token',scan),'#'),[C('宏运算定义')]),
   add('预正文',item('Token',scan)),C('查预形参',item('Token',scan)),add('预形参号',V('预参号')),inc('预扫描')),
  add('预正文末',size('预正文'))])
 proc('查预形参',[setv('预参号',size('预形参')),loop(Or(eq(V('预参号'),0),exact(item('预形参',V('预参号')),a)),inc('预参号',-1))],'值')
 proc('预形参一项',[C('查预形参',item('Token',scan)),If(Or(Not(one(char(item('Token',scan)),letter)),gt(V('预参号'),0)),diag('E812 无效或重复的宏形参')),
  add('预形参',item('Token',scan)),inc('预扫描'),inc('预元数')])
 # Rescan replacements at the invocation position. Limit total work and chains.
 proc('展开前段',[If(gt(size('预宏名'),0),[setv('游标',begin),setv('预链长',0),loop(gt(idx,tail),
  If(one(char(t),letter),[C('查预宏',t)],[setv('预宏号',0)]),
  If(And(gt(found,0),Or(lt(item('预参数数',found),0),eq(nextT,'('))),[C('替换预宏',found,item('词地址',idx),item('词源',idx))],[adv,setv('预链长',0)]))]),reset()])
 level=V('预括号');cur=item('Token',scan);body=V('预正文位');argno=item('预形参号',body)
 proc('替换预宏',[inc('预链长'),inc('预展开数'),If(Or(gt(V('预链长'),64),Or(gt(V('预展开数'),8192),gt(tail,100000))),[fail('E814 宏展开过深或过大')]),
  setv('预扫描',plus(idx,1)),clear('预实参始'),clear('预实参末'),
  If(Not(lt(item('预参数数',a),0)),[inc('预扫描'),setv('预括号',0),
   If(Or(Not(eq(cur,')')),eq(item('预参数数',a),1)),[add('预实参始',scan),loop(Or(gt(scan,tail),And(eq(level,0),eq(cur,')'))),
    If(And(eq(level,0),eq(cur,',')),[add('预实参末',scan),add('预实参始',plus(scan,1))]),
    If(eq(cur,'('),[inc('预括号')]),If(eq(cur,')'),[inc('预括号',-1)]),inc('预扫描')),add('预实参末',scan)]),
   If(Or(gt(scan,tail),Not(eq(size('预实参始'),item('预参数数',a)))),[fail('E813 宏实参数量或括号错误')]),inc('预扫描')]),
  clear('预替换词'),setv('待拼接',0),setv('左空元',0),setv('预正文位',plus(item('预正文始',a),1)),loop(gt(body,item('预正文末',a)),
   C('宏正文一项'),
   If(gt(size('预替换词'),16384),[fail('E814 宏展开过大')]),inc('预正文位')),
  If(ok,[repeat(minus(scan,idx),*remove(idx)),repeat(size('预替换词'),*insert(idx,item('预替换词'),arg('原位置'),arg('原文件')),pop('预替换词'))])],'值','原位置','原文件')

 # Track whether any prior branch in this conditional group was taken.
 parent=item('预父态');hit=item('预命中')
 proc('预条件入栈',[add('预父态',live),add('预条件位',item('词地址',line)),add('预否则',0),
  If(eq(live,1),[If(eq(directive,'if'),[C('预条件求值')],[
   If(Or(Not(eq(tail,plus(line,2))),Not(one(char(name),letter))),diag('E811 条件指令需要宏名')),
   If(Or(And(eq(directive,'ifdef'),eq(found,0)),And(eq(directive,'ifndef'),gt(found,0))),[setv('预启用',0)])])]),
  add('预命中',live)])
 proc('预条件续支',[If(Or(Not(gt(size('预父态'),a)),eq(item('预否则'),1)),diag('E811 多余的 #elif 或 #else'),[
  If(eq(directive,'else'),[If(Not(eq(tail,plus(line,1))),diag('E811 #else 后有多余内容')),change('预否则',size('预否则'),1)]),
  setv('预启用',0),If(And(eq(parent,1),eq(hit,0)),[
   If(eq(directive,'else'),[setv('预启用',1)],[C('预条件求值')]),change('预命中',size('预命中'),live)])])],'值')
 from compiler.macro_ops102 import install_macro_ops
 install_macro_ops(globals(),locals())
 from compiler.condition82 import install_conditions
 install_conditions(globals(),locals())
