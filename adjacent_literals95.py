"""Decode each token independently, then terminate the combined byte string once."""
def install_adjacent_literals95(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 following=item('Token',plus(idx,1))
 proc('连接相邻字面量',[
  setv('串编码',''),C('追加字面编码',a),setv('相邻字面串',a),
  loop(Or(Not(lt(plus(idx,1),size('Token'))),Not(exact(char(following),quote))),
   C('追加字面编码',following),append('相邻字面串',cat(' ',following)),inc('游标')),
  append('串编码','00')],'值')
