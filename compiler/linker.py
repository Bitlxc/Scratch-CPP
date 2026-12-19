"""SB3-only relocatable object writer, loader and linker (SBO1, Win64)."""
def install_linker(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 task=V('任务');mode=V('模式');mod=V('模块');pc=V('RVA');base=V('模块基址');offset=V('块基数');word=V('字段');buf=V('输入流');p=V('流游标');k=V('模块序号');j=V('条目号');dest=V('符号序号');total=V('体长度');token=C('取字段');num=C('自然数');io=setv('错误',node('localio_error'))
 def out(*x):return append('目标文本',cat(*x,'\n'))
 def load(x):return node('localio_read',dict(FILE=x))
 def reset(x):return [setv('输入流',x),setv('流游标',1)]
 def times(n,*seq):return [setv('条目号',1),loop(gt(j,n),*seq,inc('条目号'))]
 def must(c,msg):return If(Not(c),[fail(msg)])
 def getn(n):return [num,setv(n,plus(0,word))]
 def finite(n):return [*getn(n),must(lt(V(n),65537),'模块记录过多')]
 def public(x):return Or(Or(eq(x,'inputEnd'),eq(x,'containerFault')),eq(cat(char(x),char(x,2),char(x,3)),'fn:'))
 def resolve(x):return C('模块符号',x)
 def lit(x):return And(gt(x,4095),lt(x,8192))
 blank=has(' \n\t\r',char(buf,p));eof=gt(p,length(buf))
 proc('取字段',[setv('字段',''),loop(Or(eof,Not(blank)),inc('流游标')),loop(Or(eof,blank),append('字段',char(buf,p)),inc('流游标'))])
 proc('自然数',[token,If(Or(eq(length(word),0),Or(lt(word,0),Not(eq(plus(0,word),word)))),[fail('无效数字或文件截断')]),must(exact(cat('',math('mod')(word,1)),'0'),'需要整数')])
 proc('构建任务',[setv('入口源路径',''),setv('COFF开关',0),setv('全局数据',''),setv('任务','single'),setv('模式','single'),clear('项目模块'),clear('链接布局'),clear('外部符号'),C('初始化'),setv('构建清单',node('localio_optional',dict(FILE='project.txt'))),io,If(ok,[If(eq(length(V('构建清单')),0),[setv('源码',load('main.cpp')),io,If(ok,[C('编译')])],[C('多模块')])])])
 proc('多模块',[*reset(V('构建清单')),token,If(exact(word,'preprocess'),[C('仅预处理')],[C('处理模块清单')])])
 proc('仅预处理',[setv('任务','compile'),setv('模式','preprocess'),token,setv('入口源路径',word),token,
  must(And(gt(length(V('入口源路径')),0),eq(length(word),0)),'E1013 preprocess 需要一个源文件路径'),
  If(ok,[setv('源码',load(V('入口源路径'))),io,If(ok,[C('分词')])])])
 proc('处理模块清单',[setv('任务',word),If(anyof(word,['coff','objlink','objcompile']),[setv('COFF开关',1),*choose(eq(word,'coff'),[setv('任务','build')],eq(word,'objlink'),[setv('任务','link')],[setv('任务','compile')])]),must(anyof(task,['build','compile','link']),'清单首项需为 build、compile 或 link'),token,loop(eq(length(word),0),If(gt(index('项目模块',word),0),[fail(cat('重复模块 ',word))]),add('项目模块',word),token),must(And(gt(size('项目模块'),0),lt(size('项目模块'),65)),'清单应有 1 至 64 个模块'),If(Not(eq(task,'link')),[setv('模式','object'),C('遍历模块')]),If(And(ok,Not(eq(task,'compile'))),[C('初始化'),setv('模式','link'),setv('RVA',8192),*E('sub rsp, 40'),C('启动代码'),C('遍历模块')])])
 # Encode a relative path into one flat object name. A leading reserved prefix
 # separates nested units from ordinary basenames. Escape underscores before slashes.
 path_i=V('对象名位');path_c=char(a,path_i)
 proc('选择对象名',[If(Or(has(a,'/'),eq(cat(*[char(a,j) for j in range(1,6)]),'_dir_')),[
  setv('模块','_dir_'),setv('对象名位',1),loop(gt(path_i,length(a)),
  *choose(eq(path_c,'/'),[append('模块','_s')],eq(path_c,'_'),[append('模块','_u')],[append('模块',path_c)]),inc('对象名位')),
  If(gt(length(mod),80),[fail('E1030 对象文件名超过80字符')])])],'值')
 proc('遍历模块',[setv('模块序号',1),loop(gt(k,size('项目模块')),setv('模块',item('项目模块',k)),If(eq(mode,'object'),[C('编出模块')],[C('选择对象名',mod),If(eq(V('COFF开关'),1),[C('读COFF')],[C('载入模块')])]),If(bad,[setv('错误',cat(mod,': ',err))]),inc('模块序号'))])
 proc('编出模块',[C('初始化'),status(cat('独立编译 ',mod)),setv('入口源路径',cat(mod,'.cpp')),setv('源码',load(V('入口源路径'))),io,If(ok,[C('编译')]),If(ok,[C('选择对象名',mod)]),If(ok,[If(eq(V('COFF开关'),1),[C('写COFF')],[C('写模块'),node('localio_write',dict(FILE=cat(mod,'.sbo'),TEXT=V('目标文本'))),io])])])
 proc('写模块',[setv('目标文本',''),out('SBO1 ',minus(pc,8192),' ',size('机器码'),' ',size('标签'),' ',size('待定标签')),*times(size('机器码'),out(item('机器码',j))),*times(size('标签'),out(item('标签',j),' ',minus(item('地址',j),8192))),*times(size('待定标签'),out(item('待定标签',j),' ',item('待定位置',j),' ',minus(item('下一地址',j),8192))),out('END')])
 proc('模块符号',[If(Or(public(a),lit(a)),[setv('符号',a)],[setv('符号',cat(mod,'@',a))])],'值')
 proc('载入模块',[status(cat('链接 ',mod)),*reset(load(cat(mod,'.sbo'))),io,token,must(exact(word,'SBO1'),'目标文件版本无效'),*getn('体长度'),*finite('代码块数'),*finite('定义数'),*finite('引用数'),setv('模块基址',pc),setv('块基数',size('机器码')),add('链接布局',cat(mod,' @ ',pc,' + ',total)),append('汇编',cat('; ',mod,'.sbo\n')),clear('块末位置'),*times(V('代码块数'),C('读代码块')),must(eq(minus(pc,base),total),'代码长度不符'),*times(V('定义数'),C('读定义')),*times(V('引用数'),C('读引用')),token,must(exact(word,'END'),'目标模块截断'),token,must(eq(length(word),0),'模块有多余数据')])
 proc('读代码块',[token,must(And(gt(length(word),0),eq(math('mod')(length(word),2),0)),'机器码长度无效'),setv('字节号',1),loop(gt(V('字节号'),length(word)),must(has('0123456789abcdef',char(word,V('字节号'))),'机器码编码无效'),inc('字节号')),C('指令',cat(mod,' +',minus(pc,base),'  ',word),word),add('块末位置',minus(pc,base))])
 proc('精确查找',[setv('符号序号',size('标签')),until(Or(eq(dest,0),exact(item('标签',dest),a)),inc('符号序号',-1))],'值')
 proc('读定义',[token,resolve(word),C('精确查找',V('符号')),If(gt(dest,0),[fail(cat('重复定义 ',V('符号')))]),num,must(Not(gt(word,total)),'符号越界'),add('标签',V('符号')),add('地址',plus(base,word)),If(public(V('符号')),[add('外部符号',V('符号'))])])
 proc('读引用',[token,resolve(word),*getn('补丁号'),must(And(gt(V('补丁号'),0),Not(gt(V('补丁号'),V('代码块数')))),'补丁位置越界'),setv('补丁块',plus(offset,V('补丁号'))),must(exact(item('机器码',V('补丁块')),'00000000'),'补丁占位符损坏'),num,must(eq(word,item('块末位置',V('补丁号'))),'重定位偏移错误'),add('待定标签',V('符号')),add('待定位置',V('补丁块')),add('下一地址',plus(base,word))])
 proc('符号地址',[If(And(eq(mode,'link'),lit(a)),[setv('目标地址',a)],[If(eq(mode,'link'),[C('精确查找',a)],[setv('符号序号',index('标签',a))]),If(eq(dest,0),[fail(cat('未定义符号 ',a))]),setv('目标地址',item('地址',dest))])],'值')
