"""Small SB3 construction DSL. This module only builds the block graph."""
from pathlib import Path
from hashlib import md5
import json,zipfile
blocks={};variables={};lists={};procedures={};calls=set()
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def node(op,ins=None,fields=None,mut=None,shadow=False):return (op,ins or {},fields or {},mut,shadow)
def build(tree,parent=None):
 op,ins,fields,mut,shadow=tree
 k='b'+str(len(blocks)); b=blocks[k]=dict(opcode=op,next=None,parent=parent,inputs={},fields=fields,shadow=shadow,topLevel=not parent)
 if mut:b['mutation']=mut
 for key,val in ins.items():
  if isinstance(val,list):
   if val:b['inputs'][key]=[2,stack(val,k)]
  elif isinstance(val,tuple):
   child=build(val,k)
   if val[4]:v=[1,child]
   elif key in ('CONDITION','OPERAND','OPERAND1','OPERAND2') and op in ('control_if','control_if_else','control_repeat_until','operator_not','operator_and','operator_or'):v=[2,child]
   else:v=[3,child,[10,'']]
   b['inputs'][key]=v
  else:b['inputs'][key]=[1,[4,str(val)] if isinstance(val,int) else [10,str(val)]]
 return k
def stack(seq,parent=None):
 first=None
 for tree in seq:
  k=build(tree,parent)
  if first:blocks[parent]['next']=k
  else:first=k
  parent=k
 return first
def var(n):
 variables.setdefault('v'+n,[n,'']);return {'VARIABLE':[n,'v'+n]}
def L(n):
 lists.setdefault('l'+n,[n,[]]);return {'LIST':[n,'l'+n]}
def V(n):return node('data_variable',fields=var(n))
def setv(n,x):return node('data_setvariableto',{'VALUE':x},var(n))
def inc(n,x=1):return node('data_changevariableby',{'VALUE':x},var(n))
def item(n,i='last'):return node('data_itemoflist',{'INDEX':i},L(n))
def size(n):return node('data_lengthoflist',fields=L(n))
def add(n,x):return node('data_addtolist',{'ITEM':x},L(n))
def clear(n):return node('data_deletealloflist',fields=L(n))
def pop(n):return node('data_deleteoflist',{'INDEX':'last'},L(n))
def If(c,y,no=None):return node('control_if_else' if no else 'control_if',dict(CONDITION=c,SUBSTACK=y,**({'SUBSTACK2':no} if no else {})))
def choose(*pairs):
 result=pairs[-1]
 for c,seq in reversed(list(zip(pairs[:-1:2],pairs[1:-1:2]))):result=[If(c,seq,result)]
 return result
def until(c,*body):return node('control_repeat_until',dict(CONDITION=c,SUBSTACK=list(body)))
def op(s):return lambda a,b:node('operator_'+s,{'OPERAND1':a,'OPERAND2':b})
eq,gt,lt,And,Or=map(op,['equals','gt','lt','and','or'])
def Not(x):return node('operator_not',{'OPERAND':x})
def has(a,b):return node('operator_contains',dict(STRING1=a,STRING2=b))
def cat(a,*args):
 for b in args:a=node('operator_join',dict(STRING1=a,STRING2=b))
 return a
def char(a,i=1):return node('operator_letter_of',dict(STRING=a,LETTER=i))
def length(a):return node('operator_length',dict(STRING=a))
def math(s):return lambda a,b:node('operator_'+s,dict(NUM1=a,NUM2=b))
plus,minus,mul=map(math,['add','subtract','multiply'])
def arg(n,shadow=False):return node('argument_reporter_string_number',fields={'VALUE':[n,None]},shadow=shadow)
def mutation(name,args):return dict(tagName='mutation',children=[],proccode=name+' %s'*len(args),argumentids=js(['a'+str(i) for i in range(len(args))]),warp='true')
def call(name,*args):
 calls.add((name,len(args)));return node('procedures_call',{'a'+str(i):v for i,v in enumerate(args)},mut=mutation(name,args))
def proc(name,seq,*args):
 m=mutation(name,args);m.update(argumentnames=js(args),argumentdefaults=js(['']*len(args)))
 proto=node('procedures_prototype',{'a'+str(i):arg(a,True) for i,a in enumerate(args)},mut=m,shadow=True)
 top=stack([node('procedures_definition',{'custom_block':proto}),*seq]);i=len(procedures);blocks[top].update(x=780+i%5*1550,y=60+i//5*2650);procedures[name]=len(args)
def save(seq):
 top=stack([node('event_whenflagclicked'),*seq]);blocks[top].update(x=45,y=60)
 assert calls<=set(procedures.items()),calls-set(procedures.items())
 for b in blocks.values():
  assert not b['next'] or b['next'] in blocks
 svg='''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#eff6fd"/><rect x="44" y="134" width="1192" height="474" rx="34" fill="#fff"/><rect x="50" y="42" width="372" height="74" rx="37" fill="#cef4e9"/><g font-family="Consolas,monospace"><text x="72" y="96" font-size="36" fill="#11665e">BLOCKS / WIN64</text><text x="1200" y="96" text-anchor="end" font-size="34" fill="#11665e">1280 × 720</text><text x="66" y="248" font-size="112" font-weight="bold" fill="#173758">Scratch C++</text><path d="M72 300H1208" stroke="#cee0f1" stroke-width="3"/><g font-size="44" fill="#2d506f"><text x="72" y="396">01   files/main.cpp</text><text x="72" y="484">02   Green flag  →  x86-64</text><text x="72" y="572">03   out/main.exe</text></g><text x="72" y="664" font-size="32" fill="#11665e">C++   /   PE32+   /   BLOCK VM</text></g></svg>'''.encode();h=md5(svg).hexdigest()
 stage=dict(isStage=True,name='Stage',variables=variables,lists=lists,broadcasts={},blocks=blocks,comments={},currentCostume=0,costumes=[dict(assetId=h,name='Compiler',md5ext=h+'.svg',dataFormat='svg',rotationCenterX=640,rotationCenterY=360)],sounds=[],volume=100,layerOrder=0,tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
 stage['comments']['tw-stage']=dict(blockId=None,x=40,y=20,width=340,height=130,minimized=True,text='Stage size\n'+js(dict(width=1280,height=720,hq=True))+' // _twconfig_')
 project=dict(targets=[stage],monitors=[],extensions=['localio'],meta=dict(semver='3.0.0',vm='0.2.0',agent='Scratch C++'))
 with zipfile.ZipFile('Compiler.sb3','w',zipfile.ZIP_DEFLATED) as z:z.writestr('project.json',js(project));z.writestr(h+'.svg',svg)
 print(len(blocks),'blocks,',len(procedures),'procedures')
