"""Delay COFF reference binding until all argument types identify the overload."""
def install_arguments92(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 count92=arg('个数');pos92=arg('序号');contract=arg('契约');origin=item('调用来源槽');actual=item('调用来源型')
 def stackop(h):return [C('小端32',mul(8,minus(count92,pos92))),ins('argument stack slot',disp(h))]
 # Capture after evaluating each expression: nested calls drain their own suffix first.
 proc('登记实参来源',[If(eq(idx,plus(a,1)),[C('查名字',item('Token',a)),add('调用来源槽',slot)],[add('调用来源槽',0)]),add('调用来源型',kind)],'值')
 proc('按签名准备实参',[setv('实参倒序',count92),repeat(count92,
  C('匹配实参契约',contract,count92,V('实参倒序')),pop('调用来源槽'),pop('调用来源型'),inc('实参倒序',-1))],'契约','个数')
 writable=has(contract,cat('@',pos92,'R'));readonly=has(contract,cat('@',pos92,'C'))
 proc('匹配实参契约',[If(Or(writable,readonly),[
  If(And(writable,gt(origin,0)),[C('检查写入',origin)]),
  If(eq(actual,'string'),[If(And(gt(origin,0),eq(item('类型',origin),'heap:string')),
    [access('address',origin),*stackop('48898424')],
    [If(writable,[fail('E922 字符串引用需要具名字符串')],[C('构造常文本视图',count92,pos92)])])]),
  If(And(eq(actual,'svec89'),And(writable,eq(origin,0))),[fail('E952 可写向量引用需要具名向量')])])],'契约','个数','序号')
 # A const temporary descriptor borrows the data until the surrounding full
 # expression ends. Reserve frame storage, never free or mutate borrowed bytes.
 proc('构造常文本视图',[inc('占用',16),If(gt(used,plus(2048,mul(4096,V('大入口帧')))),[fail('E953 临时引用超出局部空间')]),
  *stackop('488b8c24'),*E('save and align stack','call strlen','restore stack'),ins('preserve byte length','89c2'),
  *stackop('488b8c24'),C('小端32',minus(0,used)),ins('local const descriptor',disp('488d85')),
  ins('borrowed data size capacity','48890889500889500c'),*stackop('48898424')],'个数','序号')
