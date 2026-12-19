"""Generate full-expression lifetime handling for class-valued factory calls."""
def install_temporaries(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 cl=arg('类');temp=V('临时返回字节');off=arg('位置');flag=arg('标志');key=cat(cl,'::operator[]')
 # Reserve from the low end of the same frame arena used by record returns.
 # Keep the offset in a block parameter: arguments can construct more objects.
 proc('临时工厂',[C('构造表达式对象',cl,f,minus(2048,temp))],'类','函数')
 proc('构造表达式对象',[
  C('预留表达式对象',cl),
  C('临时类地址',off),C('工厂调用',cl,f),
  C('登记表达式对象',cl,off),
  C('临时类地址',off),*E('push rax'),*choose(
   isT('.'),[adv,C('读类成员',cl,0)],
   isT('['),[If(eq(index('重载名',key),0),[fail('E562 该类没有可用的 operator[]')],[add('接收限定',0),C('重载方法调用',key,2),pop('接收限定')])],
   [fail('E601 返回对象需要同类接收位置、成员或下标')])],'类','函数','位置')
 # Skip paths initialize only the flags of their own RHS, including nested RHSs.
 proc('设置构造标志',[C('立即数',a),C('小端32',minus(0,flag)),ins('temporary constructed',disp('8985'))],'标志','值')
 proc('标记未构造',[setv('未构造序',plus(a,1)),repeat(minus(size('构造标志'),a),C('设置构造标志',item('构造标志',V('未构造序')),0),inc('未构造序'))],'值')
 proc('收齐表达式',[If(eq(V('临时串待清理'),1),[fresh,C('清理临时串',label)]),loop(eq(size('待析构类'),0),fresh,C('析构表达式对象',item('待析构类'),item('待析构地址'),item('构造标志'),label),pop('待析构类'),pop('待析构地址'),pop('构造标志'))])
 skip=cat('skipTemp',q)
 proc('析构表达式对象',[If(gt(flag,0),[C('小端32',minus(0,flag)),ins('check temporary',disp('8b85')),ins('test temporary','85c0'),C('分支','jz ','0f84',skip)]),
  C('临时类地址',off),*E('push rax'),C('分支','call ','e8',cat('fn:',cl,'::~',cl,'/1')),ins('discard temporary receiver','4883c408'),
  If(gt(flag,0),[C('定位',skip)])],'类','位置','标志','编号')

 proc('预留表达式对象',[
  inc('临时返回字节',item('类大小',index('类名',cl))),
  If(And(gt(size('短路起点'),0),gt(index('成员名',cat(cl,'::~',cl)),0)),[inc('临时返回字节',4)]),
  If(gt(temp,V('返回区峰值')),[setv('返回区峰值',temp)]),
  If(gt(plus(temp,used),2048),[fail('E611 表达式临时对象超出帧空间')]),
 ],'类')
 proc('登记表达式对象',[
  If(gt(index('成员名',cat(cl,'::~',cl)),0),[
   add('待析构类',cl),add('待析构地址',off),
   If(gt(size('短路起点'),0),[add('构造标志',minus(off,item('类大小',index('类名',cl)))),C('设置构造标志',item('构造标志'),1)],[add('构造标志',0)])]),
 ],'类','位置')
