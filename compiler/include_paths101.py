"""Quoted includes resolve relative to the including header, entirely in blocks."""
def install_include_paths(env):
    globals().update({k:v for k,v in env.items() if not k.startswith('_')})
    parent=arg('包含者'); requested=arg('相对名'); parts='包含路径段'
    at_path=V('包含路径位'); part=V('包含目录段'); c=char(a,at_path)
    proc('包含路径',[
        clear(parts),C('分割包含路径',parent),
        If(gt(size(parts),0),[pop(parts)]),
        If(Or(eq(length(requested),0),eq(char(requested),'/')),[fail('E1010 需要相对头文件名')]),
        C('分割包含路径',requested),
        If(Or(eq(size(parts),0),anyof(part,['','.','..'])),[fail('E1010 缺少头文件名')]),
        setv('文件名',''),setv('包含路径位',1),
        loop(gt(at_path,size(parts)),If(gt(at_path,1),[append('文件名','/')]),
             append('文件名',item(parts,at_path)),inc('包含路径位')),
        clear(parts)],'包含者','相对名')
    proc('分割包含路径',[
        setv('包含路径位',1),setv('包含目录段',''),
        loop(gt(at_path,length(a)),
             If(exact(c,'/'),[C('收集路径段'),setv('包含目录段','')],[append('包含目录段',c)]),
             inc('包含路径位')),If(ok,[C('收集路径段')])],'值')
    proc('收集路径段',choose(
        exact(part,'..'),[If(gt(size(parts),0),[pop(parts)],[fail('E1011 头文件超出项目目录')])],
        Or(exact(part,''),exact(part,'.')),[],
        [add(parts,part),If(gt(size(parts),33),[fail('E1012 包含路径过深')])]))
