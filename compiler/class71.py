"""Scratch class-template lowering. Use the ordinary class layout and method emitter."""
from compiler import object_args131 as obj131
def install_class_templates(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 first=arg('首占位');second=arg('次占位');owner=arg('类模板名');start=arg('类开始');end71=arg('类末尾')
 key=V('类实例键');seq=V('类实例序');cursor=V('类替换位');tok=item('Token',cursor)
 types=['int','double','char','bool']
 def replace(i,v):return node('data_replaceitemoflist',dict(INDEX=i,ITEM=v),L('Token'))
 def erase(n):return node('data_deleteoflist',dict(INDEX=plus(idx,1)),L(n))
 proc('登记类模板',[adv,If(Or(Not(one(char(t),letter)),Or(exact(t,first),exact(t,second))),[fail('E711 非法类模板名')]),
  If(Or(gt(index('类模板名表',t),0),gt(index('类名',t),0)),[fail('E711 重复的类模板')]),
  If(ok,[add('类模板名表',t),add('类模板次参表',second),C('记录类模板',t,idx,first,second)])],'首占位','次占位')
 proc('记录类模板',[adv,C('跳过配对','{','}'),take(';'),If(ok,[C('扫描类实例',owner,start,idx,first,second)])],
  '类模板名','类开始','首占位','次占位')
 # Only shorten uses *after* the declaration. Saved offsets of earlier functions and
 # classes remain stable. The three token lists must always stay in lockstep.
 proc('扫描类实例',[clear(obj131.seen),clear(obj131.actual),setv('类实例序',plus(size('类实例名'),1)),
  setv('待定类型甲',''),setv('待定类型乙',''),
  loop(isT('<EOF>'),
   If(And(eq(V('COFF开关'),1),anyof(t,['class','typedef','using'])),[C('识别对象名131')]),
   If(isT('template'),[setv('待定类型甲',at(3)),setv('待定类型乙',''),If(eq(at(4),','),[setv('待定类型乙',at(6))])]),
   If(anyof(t,['{',';']),[setv('待定类型甲',''),setv('待定类型乙','')]),
   If(And(exact(t,owner),Not(eq(item('Token',minus(idx,1)),'::'))),[
   If(eq(nextT,'<'),[If(Not(And(eq(at(3),'>'),Or(exact(at(2),V('待定类型甲')),exact(at(2),V('待定类型乙'))))),[C('识别类实参',owner,second)])],[If(eq(item('Token',minus(idx,1)),'class'),[fail('E711 重复的类模板')])])]),adv),
  loop(gt(seq,size('类实例名')),C('生成类实例',owner,start,end71,first,second,seq),inc('类实例序')),setv('游标',end71)],
  '类模板名','类开始','类末尾','首占位','次占位')
 # Keep the main cursor at the template name until all arguments are valid.
 # The offset then points at '>' and equals the number of tokens to erase.
 offset=V('类实参偏移'); current=item('Token',plus(idx,offset))
 proc('读取类标量',[
  *choose(anyof(current,types),[setv('类实参类型',current),inc('类实参偏移')],
   And(eq(current,'void'),eq(item('Token',plus(plus(idx,offset),1)),'*')),
   [setv('类实参类型','vptr'),inc('类实参偏移',2)],
   eq(current,'unsigned'),[inc('类实参偏移'),
    *choose(eq(current,'char'),[setv('类实参类型','u8'),inc('类实参偏移')],
     eq(current,'int'),[setv('类实参类型','u32'),inc('类实参偏移')],
     anyof(current,[',','>']),[setv('类实参类型','u32')],
     [fail('E712 不支持的无符号类模板实参')])],
   And(eq(V('COFF开关'),1),one(char(current),letter)),[C('对象类实参131',current)],
   [fail('E712 类模板需要标量类型')])])
 proc('识别类实参',[setv('类实参偏移',2),C('读取类标量'),
  If(ok,[setv('类首实参',V('类实参类型')),setv('类实参类型',''),
   If(eq(second,''),[If(Not(eq(current,'>')),[fail('E713 类模板需要一个类型')])],
    [If(eq(current,','),[inc('类实参偏移'),C('读取类标量')],[fail('E713 类模板需要两个类型')]),
     If(Not(eq(current,'>')),[fail('E713 类模板需要两个类型')])]),
   If(ok,[C('登记类实例',owner,V('类首实参'),V('类实参类型'),offset)])])],'类模板名','次占位')
 x=arg('首类型');y=arg('次类型')
 proc('登记类实例',[setv('类实例键',cat(owner,'#cls#',x)),If(Not(eq(y,'')),[append('类实例键',cat(',',y))]),
  If(eq(index('类实例名',key),0),[add('类实例名',key),add('类实例首类型',x),add('类实例次类型',y)]),
  replace(idx,key),repeat(a,erase('Token'),erase('词地址'),erase('词源'))],'类模板名','首类型','次类型','值')
 def change(value):return [add('类原词',tok),add('类原位',cursor),replace(cursor,value)]
 # Rename the injected class name as well as constructors, and restore tokens
 # even on a diagnostic. A later specialization must see the original class.
 proc('生成类实例',[setv('类替换位',start),repeat(minus(end71,start),
  *choose(exact(tok,owner),change(item('类实例名',a)),exact(tok,first),change(item('类实例首类型',a)),
   And(Not(eq(second,'')),exact(tok,second)),change(item('类实例次类型',a)),[]),inc('类替换位')),
  If(eq(V('COFF开关'),1),[C('保存特化124',item('类实例名',a),start,end71)]),
  setv('游标',start),C('声明类',item('类实例名',a)),
  repeat(size('类原位'),replace(item('类原位'),item('类原词')),pop('类原词'),pop('类原位'))],
  '类模板名','类开始','类末尾','首占位','次占位','值')
