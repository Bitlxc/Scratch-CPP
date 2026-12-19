"""Build the VM sprite. Python translates this restricted notation to real Scratch
blocks only at build time. No CPU or host primitives are registered in the VM."""
import os,ast,sys,zipfile,json,hashlib,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
from compiler import sb3 as b
from compiler.sb3 import *
sys.setrecursionlimit(10000)
def v(n):return V('VM.'+n)
def ls(n):return 'VM.'+n
def repeat(n,*seq):return node('control_repeat',dict(TIMES=n,SUBSTACK=list(seq)))
def idx(x):return plus(1,x)
def replace(n,i,x):return node('data_replaceitemoflist',dict(INDEX=idx(i),ITEM=x),L(ls(n)))
def mathop(n,x):return node('operator_mathop',dict(NUM=x),{'OPERATOR':[n,None]})
# Fixed register reads use variables. The normal indexed list remains authoritative
# for decoded operands and the debugger; both forms are written in one warp stack.
HOT={0:'rax',1:'rcx',4:'rsp',5:'rbp'}
def reg_write(index,rhs):
 if isinstance(index,ast.Constant):
  i=index.value
  if i in HOT:return [setv(ls(HOT[i]),rhs),replace('reg',i,v(HOT[i]))]
  return [replace('reg',i,rhs)]
 i=v('writeIndex');val=v('writeValue')
 return [setv(ls('writeIndex'),exp(index)),setv(ls('writeValue'),rhs),replace('reg',i,val),
         If(lt(i,2),[If(eq(i,0),[setv(ls('rax'),val)],[If(eq(i,1),[setv(ls('rcx'),val)])])],
            [If(eq(i,4),[setv(ls('rsp'),val)],[If(eq(i,5),[setv(ls('rbp'),val)])])])]

def exp(x):
 if isinstance(x,ast.Constant):return x.value
 if isinstance(x,ast.Name):return arg(x.id) if x.id in params else v(x.id)
 if isinstance(x,ast.Subscript) and x.value.id=='reg' and isinstance(x.slice,ast.Constant) and x.slice.value in HOT:return v(HOT[x.slice.value])
 if isinstance(x,ast.Subscript):return item(ls(x.value.id),idx(exp(x.slice)))
 if isinstance(x,ast.UnaryOp):return Not(exp(x.operand)) if isinstance(x.op,ast.Not) else minus(0,exp(x.operand))
 if isinstance(x,ast.BoolOp):
  from functools import reduce
  return reduce(And if isinstance(x.op,ast.And) else Or,map(exp,x.values))
 if isinstance(x,ast.BinOp):
  a,y=exp(x.left),exp(x.right)
  if isinstance(x.op,ast.FloorDiv):return mathop('floor',math('divide')(a,y))
  return {ast.Add:plus,ast.Sub:minus,ast.Mult:mul,ast.Div:math('divide'),ast.Mod:math('mod')}[type(x.op)](a,y)
 if isinstance(x,ast.Compare):
  assert len(x.ops)==1
  op1=x.ops[0];a=exp(x.left);z=x.comparators[0]
  if isinstance(op1,ast.In):
   from functools import reduce
   return reduce(Or,[eq(a,exp(e)) for e in z.elts])
  y=exp(z);q={ast.Eq:eq,ast.NotEq:eq,ast.Lt:lt,ast.Gt:gt,ast.LtE:gt,ast.GtE:lt}[type(op1)](a,y)
  return Not(q) if type(op1) in [ast.NotEq,ast.LtE,ast.GtE] else q
 if isinstance(x,ast.Call):
  n=x.func.id
  if n in ['size','find','tail']:
   name=ls(x.args[0].id)
   if n=='size':return size(name)
   if n=='tail':return item(name)
   return minus(node('data_itemnumoflist',dict(ITEM=exp(x.args[1])),L(name)),1)
  a=list(map(exp,x.args))
  if n in ['sqrt','abs','floor','ceiling','sin','cos','tan','ln','e ^']:return mathop(n,*a)
  if n=='round':return node('operator_round',dict(NUM=a[0]))
  if n=='clock':return node('sensing_timer')
  if n=='timerDate':return node('sensing_dayssince2000')
  if n=='letter':return char(a[0],idx(a[1]))
  if n=='streq':return eq(cat('x',a[0]),cat('x',a[1]))
  if n=='join':return cat(*a)
  if n=='length':return length(*a)
  if n=='contains':return has(*a)
  if n=='mouseX':return node('sensing_mousex')
  if n=='mouseY':return node('sensing_mousey')
  if n=='mouseDown':return node('sensing_mousedown')
  if n=='key':return node('sensing_keypressed',{'KEY_OPTION':node('sensing_keyoptions',fields={'KEY_OPTION':[a[0],None]},shadow=True)})
 raise ValueError(ast.dump(x))
def seq(body):
 out=[]
 for x in body:
  if isinstance(x,ast.Assign):
   t=x.targets[0];value=exp(x.value)
   if isinstance(t,ast.Name):
    assert t.id not in params,t.id
    out.append(setv(ls(t.id),value))
   elif t.value.id=='reg':out.extend(reg_write(t.slice,value))
   else:out.append(replace(t.value.id,exp(t.slice),value))
  elif isinstance(x,ast.AugAssign):out.append(inc(ls(x.target.id),exp(x.value) if isinstance(x.op,ast.Add) else minus(0,exp(x.value))))
  elif isinstance(x,ast.If):out.append(If(exp(x.test),seq(x.body),seq(x.orelse)))
  elif isinstance(x,ast.While):out.append(until(Not(exp(x.test)) if not params and ast.unparse(x.test)=='1 == 1' else Or(Not(exp(x.test)),Not(eq(v('error'),''))),*seq(x.body)))
  elif isinstance(x,ast.For):out.append(repeat(exp(x.iter.args[0]),*seq(x.body)))
  elif isinstance(x,ast.Expr):
   n=x.value.func.id;args=x.value.args
   if n in inline:
    assert not args
    out.extend(seq(inline[n]))
   elif n in ('append','pop','clear','drop'):
    key=ls(args[0].id)
    if n=='append':out.append(add(key,exp(args[1])))
    if n=='pop':out.append(pop(key))
    if n=='clear':
     out.append(clear(key))
     if args[0].id=='reg':out.extend(setv(ls(name),0) for name in HOT.values())
    if n=='drop':out.append(node('data_deleteoflist',dict(INDEX=idx(exp(args[1]))),L(key)))
   elif n=='wait':out.append(node('control_wait',dict(DURATION=exp(args[0]))))
   elif n=='go':out.append(node('motion_gotoxy',dict(X=exp(args[0]),Y=exp(args[1]))))
   elif n=='color':out.append(node('pen_setPenColorToColor',dict(COLOR=exp(args[0]))))
   elif n=='width':out.append(node('pen_setPenSizeTo',dict(SIZE=exp(args[0]))))
   elif n in ('penDown','penUp','erase'):out.append(node('pen_'+('clear' if n=='erase' else n)))
   elif n=='fail':out.append(If(eq(v('error'),''),[setv(ls('error'),exp(args[0]))]))
   else:out.append(call('VM '+n,*map(exp,args)))
  else:raise ValueError(ast.dump(x))
 return out

# Inline the single no-argument dispatch site inside batch. The DSL's locals are
# global already, and both routines run without screen refresh.
inline={}
def emit(source):
 global params
 for f in ast.parse(source).body:
  params=[p.arg for p in f.args.args]
  if f.name=='dispatch':
   assert not params
   inline[f.name]=f.body
   continue
  body=seq(f.body)
  if f.name=='scheduler':
   root=stack([node('event_whenflagclicked'),*body]);blocks[root].update(x=10,y=10)
  else:proc('VM '+f.name,body,*params)

def write_project(z, doc, assets):
 # Stable ZIP member order and metadata make a rebuild comparable byte for byte.
 def member(name, data):
  info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
  info.create_system=0
  info.external_attr=0x20
  info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,data)
 member('project.json',js(doc))
 for key in sorted(assets):member(key,assets[key])

def build():
 emit((ROOT/'vm/scratch_cpu.blocks').read_text(encoding='utf8'))
 emit((ROOT/'vm/scratch_runtime.blocks').read_text(encoding='utf8'))
 emit((ROOT/'vm/scratch_display.blocks').read_text(encoding='utf8'))
 assert calls<=set(procedures.items()),calls-set(procedures.items())
 # Build the current compiler in isolation, leaving the archived editor project intact.
 import tempfile,subprocess
 with tempfile.TemporaryDirectory() as tmp:
  subprocess.run([sys.executable,'-X','utf8','-m','compiler.generate'],cwd=tmp,env=dict(os.environ,PYTHONPATH=str(ROOT)),check=True)
  with zipfile.ZipFile(Path(tmp)/'Compiler.sb3') as z:
   doc=json.loads(z.read('project.json'));stage=doc['targets'][0];assets={k:z.read(k) for k in z.namelist() if k!='project.json'}
 # Stage variables are global. The invisible sprite owns the stack and uses native pen blocks.
 for k,val in variables.items():stage['variables'][k]=val
 for k,val in lists.items():stage['lists'][k]=val
 for k,s in initial.items():stage['lists']['lVM.'+k]=['VM.'+k,s]
 for key,block in stage['blocks'].items():
  if block['opcode']=='localio_launch':
   block['opcode']='data_setvariableto';block['fields']=var('VM.load');block['inputs']={'VALUE':block['inputs']['HEX']}
 for k,block in blocks.items():
  if block.get('parent') is not None:block['parent']='u'+block['parent']
  if block['next']:block['next']='u'+block['next']
  for val in block['inputs'].values():
   if isinstance(val[1],str):val[1]='u'+val[1]
 # Do not let the compiler clear the font tables, or collide with interpreter state.
 svg=b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"></svg>';h=hashlib.md5(svg).hexdigest();assets[h+'.svg']=svg
 sprite=dict(isStage=False,name='Block VM',variables={},lists={},broadcasts={},blocks={'u'+k:v for k,v in blocks.items()},comments={},currentCostume=0,costumes=[dict(assetId=h,name='VM',dataFormat='svg',md5ext=h+'.svg',rotationCenterX=0,rotationCenterY=0)],sounds=[],volume=100,layerOrder=1,visible=False,x=0,y=0,size=100,direction=90,draggable=False,rotationStyle='all around')
 doc['targets'].append(sprite);doc['extensions'].append('pen')
 with zipfile.ZipFile('ScratchVM.sb3','w',zipfile.ZIP_DEFLATED) as z:
  write_project(z,doc,assets)
 # A pen-only, self-contained demonstration, without the compiler or any local extension.
 sample=Path('out/pointers48/Pointers.exe')
 if sample.exists():
  stage['blocks']={}
  for field,prefix in [('variables','vVM.'),('lists','lVM.')]:
   stage[field]={k:v for k,v in stage[field].items() if k.startswith(prefix)}
  stage['variables']['vVM.demo'][1]=sample.read_bytes().hex()
  doc['extensions']=['pen']
  with zipfile.ZipFile('BlockVM-only.sb3','w',zipfile.ZIP_DEFLATED) as z:
   write_project(z,doc,assets)
 print('VM:',len(blocks),'blocks',len(procedures),'procedures')
initial={'ascii':[chr(i) for i in range(256)],'hex':list('0123456789abcdef'),'pow2':[str(2**i) for i in range(64)]}
# Map one UTF-16 unit at a time. Multi-character uppercase expansions do not fit.
from vm.upper138 import uppercase_pairs
initial['upperFrom138'],initial['upperTo138']=uppercase_pairs()

from PIL import Image,ImageFont,ImageDraw
font=ImageFont.truetype('consola.ttf',17)
cjk=ImageFont.truetype('msyh.ttc',16)
# Scratch's equality ignores case and may coerce digits. Keep separate glyph tokens.
extra='你好世界中文测试编译器程序输出输入结果成功失败错误文件运行开始结束欢迎使用虚拟机积木终端计算机，。！？：、（）【】'+''.join(sorted(set(''.join(p.read_text(encoding='utf8',errors='ignore') for p in Path('files').glob('*.cpp')))))
extra=''.join(dict.fromkeys(c for c in extra if 0x3000<=ord(c)<0xd800 or 0xff00<=ord(c)<0xfff0))[:2048]
initial['unicode']=[''.join(chr(j) if not 0xd800<=j<=0xdfff else '�' for j in range(i,i+256)) for i in range(0,65536,256)]
# ASCII controls can be normalized by the project loader. Byte values below
# 128 are dispatched through the separate ASCII table, not this page.
initial['unicode'][0]=' '*128+''.join(chr(i) for i in range(128,256))
initial['marks']=[chr(0xe000+i) if 97<=i<=122 else chr(i) for i in range(128)]+list(extra)
initial['glyphKeys']=['@'+c for c in initial['marks']]
for key in ['fontStart','fontCount','fontX','fontY','fontEnd']:initial[key]=[]
for i in range(len(initial['marks'])):
 im=Image.new('L',(10 if i<128 else 19,19));draw=ImageDraw.Draw(im)
 if i>=128:draw.text((0,-2),extra[i-128],font=cjk,fill=255)
 elif i>=32:draw.text((0,0),chr(i),font=font,fill=255)
 start=len(initial['fontX']);initial['fontStart'].append(start)
 for y in range(19):
  x=0
  while x<im.width:
   if im.getpixel((x,y))<82:x+=1;continue
   initial['fontX'].append(x);initial['fontY'].append(y)
   while x<im.width and im.getpixel((x,y))>=82:x+=1
   initial['fontEnd'].append(x-1)
 initial['fontCount'].append(len(initial['fontX'])-start)
build()
