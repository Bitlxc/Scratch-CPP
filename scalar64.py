"""Scratch generation: binary64 encoding, scalar SSE2 arithmetic and Win64 COFF calls."""
def install_scalars(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 def im(h,x):return [C('小端32',x),ins('displacement',disp(h))]
 def floor(x):return node('operator_mathop',{'NUM':x},{'OPERATOR':['floor',None]})
 div=math('divide');rem=math('mod');v=V('规范数');e=V('指数');mant=V('尾数');i=V('参数位');fp=V('浮参数');slotid=arg('槽号')
 proc('编码双精度',[setv('规范数',mul(1,a)),setv('指数',1023),setv('符号字',0),If(lt(v,0),[setv('符号字',2147483648),setv('规范数',minus(0,v))]),If(eq(v,0),[setv('指数',0)],[loop(Or(lt(v,2),gt(e,2046)),setv('规范数',div(v,2)),inc('指数')),loop(Or(Not(lt(v,1)),eq(e,1)),setv('规范数',mul(v,2)),inc('指数',-1)),If(gt(e,2046),[fail('浮点常数超出范围')]),If(lt(v,1),[setv('指数',0)],[setv('规范数',minus(v,1))])]),setv('尾数',mul(v,4503599627370496)),C('小端32',rem(mant,4294967296)),setv('双精度位',V('小端')),C('小端32',plus(V('符号字'),plus(mul(e,1048576),floor(div(mant,4294967296))))),append('双精度位',V('小端'))],'值')
 proc('浮点常量',[C('编码双精度',a),ins(cat('literal ',a),'eb08'),C('追加机器码',V('双精度位')),ins('load literal','f20f1005f0ffffff'),C('压入小数')],'值')
 proc('压入小数',[ins('push xmm0','4883ec08f20f110424'),setv('结果类型','double')])
 proc('弹出小数',[ins('pop xmm0','f20f1004244883c408')])
 proc('提升小数',[If(Not(eq(kind,'double')),[ins('int to double','f20f2a0424f20f110424'),setv('结果类型','double')])])
 # Keep binary64 values in XMM0 across the Win64 call, including nested calls.
 proc('数学函数',[adv,take('('),C('表达式'),take(')'),C('标量转换','double'),C('弹出小数'),*choose(eq(a,'sqrt'),[ins('sqrtsd xmm0, xmm0','f20f51c0')],eq(a,'tan'),E('save and align stack','call tan','restore stack'),eq(a,'sin'),E('save and align stack','call sin','restore stack'),E('save and align stack','call cos','restore stack')),C('压入小数')],'值')
 proc('标量转换',[If(eq(a,'double'),[If(Not(anyof(kind,['int','char','bool','double'])),[fail('需要数值参数')]),C('提升小数')],[If(eq(kind,'double'),[If(Not(eq(a,'int')),[fail('浮点数仅支持转换为 int')]),C('弹出小数'),ins('cvttsd2si eax, xmm0','f20f2cc0'),*E('push rax')]),setv('结果类型',a)])],'值')
 proc('小数声明',[If(gt(rank,0),[If(Or(isT('='),isT('{')),[If(isT('='),[adv]),*eat('{','}'),C('浮点清零',count,a)])],[C('小数标量声明',a)])],'值')
 proc('浮点清零',[*E('xor eax, eax'),setv('清零偏移',minus(0,item('偏移',b))),repeat(a,*im('488985',V('清零偏移')),inc('清零偏移',8))],'值','操作')
 proc('小数标量声明',[If(isT('='),[adv,C('表达式'),C('提升小数')],[C('浮点常量',0)]),C('弹出小数'),*im('f20f1185',minus(0,item('偏移',a)))],'值')
 # Evaluate the lvalue once. Its pointer stays below the operands, including across calls.
 proc('浮点读',[If(gt(item('维数',a),0),[If(Not(isT('[')),[fail('浮点数组需要下标')]),C('寻址',a),*E('pop rax'),ins('load double element','f20f1000')],[If(eq(item('引用',a),9),[access('address',a),ins('read member double','f20f1000')],[*im('f20f1085',minus(0,item('偏移',a)))])]),C('压入小数')],'值')
 proc('写小数元素',[If(Not(anyof(b,['=','+=','-=','*=','/='])),[fail('不支持的浮点元素赋值')]),If(Not(eq(b,'=')),[ins('read saved double element','488b0424f20f1000'),C('压入小数')]),adv,C('表达式'),If(Not(eq(b,'=')),[C('浮点运算',char(b),'double',kind)]),C('标量转换','double'),C('弹出小数'),*E('pop rax'),ins('store double element','f20f1100')],'操作')
 proc('小数赋值',[If(Not(eq(b,'=')),[C('浮点读',a)]),adv,C('表达式'),If(Not(eq(b,'=')),[C('浮点运算',char(b),'double',kind)]),C('提升小数'),C('弹出小数'),If(eq(item('引用',a),9),[access('address',a),ins('write member double','f20f1100')],[*im('f20f1185',minus(0,item('偏移',a)))])],'值','操作')
 ops={'+':'58','-':'5c','*':'59','/':'5e'};cc={'<':'92','<=':'96','>':'97','>=':'93','==':'94','!=':'95'}
 proc('浮点运算',[If(eq(arg('右'),'double'),[ins('rhs','f20f100c24')],[ins('convert rhs','f20f2a0c24')]),If(eq(arg('左'),'double'),[ins('lhs','f20f10442408')],[ins('convert lhs','f20f2a442408')]),ins('remove operands','4883c410'),*choose(*[x for op,h in ops.items() for x in (eq(b,op),[ins(op,'f20f'+h+'c1'),C('压入小数')])],*[x for op,h in cc.items() for x in (eq(b,op),[ins('ucomisd','660f2ec10f'+h+'c00fb6c050'),setv('结果类型','bool')])],[fail('不支持的浮点运算')])],'操作','左','右')
 proc('输出小数',[ins('printf double','f20f100c24488b14244883c408'),C('相对寻址','format %g','488d0d',0x170c),*E('call printf')])
 # R11 points at expression stack. 64 bytes for home + extra args, then saved rsp and padding.
 proc('准备参数',[If(gt(a,8),[fail('最多八个标量参数')]),ins('win64 outgoing frame','4989e34883e4f04883ec504c895c2440'),setv('参数位',1),repeat(a,setv('浮参数',item('参数队列',plus(minus(size('参数队列'),a),i))),C('小端32',mul(8,minus(a,i))),*choose(*[x for k,(r,m) in enumerate(zip(['498b8b','498b93','4d8b83','4d8b8b'],['83','8b','93','9b']),1) for x in (eq(i,k),[If(eq(fp,'double'),[ins('load xmm'+str(k-1),disp('f2410f10'+m))],[ins('load arg '+str(k),disp(r))])])],[ins('load stack argument',disp('f2410f10a3')),*im('f20f11a424',mul(8,minus(i,1)))]),inc('参数位')),repeat(a,pop('参数队列'))],'值')
 proc('接收参数',[setv('参数位',1),repeat(a,C('小端32',minus(0,item('偏移',i))),*choose(*[x for k,(r,m) in enumerate(zip(['48898d','488995','4c8985','4c898d'],['85','8d','95','9d']),1) for x in (eq(i,k),[If(eq(item('类型',i),'double'),[ins('spill xmm'+str(k-1),disp('f20f11'+m))],[ins('spill arg '+str(k),disp(r))])])],[*im('f20f10a5',plus(16,mul(8,minus(i,1)))),*im('f20f11a5',minus(0,item('偏移',i)))]),inc('参数位'))],'值')
