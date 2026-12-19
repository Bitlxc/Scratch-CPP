"""Build Scratch procedures for the single-window Win64 subset."""
from compiler.native import user32,paint_user,paint_gdi,timer_user,pixel_gdi
apis={'fopen':2,'fread':4,'fwrite':4,'fclose':1,'GetModuleHandleA':1,**dict(zip(user32[1:],[1,12,2,1,4,1,1,4,1,1,2,4,4,3]))}
apis.update(paint_user);apis.update(paint_gdi);apis.update(timer_user);apis.update(pixel_gdi)
constants={'DIB_RGB_COLORS':0,'BI_RGB':0,'WM_TIMER':275,'WM_KEYUP':257,'WM_KILLFOCUS':8,'VK_LEFT':37,'VK_RIGHT':39,'VK_SPACE':32,'SRCCOPY':13369376,'SRCAND':8913094,'SRCPAINT':15597702,'WM_PAINT':15,'WM_MOUSEMOVE':512,'WM_LBUTTONUP':514,'MK_LBUTTON':1,'PS_SOLID':0,'NULL_BRUSH':5,'WHITE_BRUSH':0,'BLACK_PEN':7,'WM_COMMAND':273,'BN_CLICKED':0,'WS_CHILD':1073741824,'WS_BORDER':8388608,'WS_TABSTOP':65536,'ES_AUTOHSCROLL':128,'BS_PUSHBUTTON':0,'SS_CENTER':1,'TRUE':1,'FALSE':0,'WM_CREATE':1,'WM_DESTROY':2,'WM_CLOSE':16,'WM_QUIT':18,'WM_KEYDOWN':256,'WM_LBUTTONDOWN':513,'WS_OVERLAPPEDWINDOW':13565952,'WS_VISIBLE':268435456,'SW_SHOW':5,'SW_HIDE':0,'SW_SHOWNORMAL':1,'VK_ESCAPE':27}
wide=['FILE','HBITMAP','HDC','HPEN','HBRUSH','HGDIOBJ','HWND','HINSTANCE','WPARAM','LPARAM','LRESULT']

def install_window(env):
 globals().update({k:v for k,v in env.items() if not k.startswith('_')})
 # R11 is the expression stack. Reserve shadow space, nine extra arguments and saved RSP.
 def invoke(name,n):
  seq=[adv,take('(')]
  for j in range(n):
   if j:seq.append(take(','))
   if name=='fopen' and j==0:
    seq.extend([If(Not(eq(char(t),quote)),[fail('需要文件名常量')]),If(exact(at(2),'"wb"'),[If(exact(cat(char(t,minus(length(t),4)),char(t,minus(length(t),3)),char(t,minus(length(t),2)),char(t,minus(length(t),1))),'.bmp'),[C('资源路径',t)],[C('路径检查',t)])],[If(Not(exact(at(2),'"rb"')),[fail('仅允许 rb 或 wb')]),If(exact(cat(char(t,minus(length(t),4)),char(t,minus(length(t),3)),char(t,minus(length(t),2)),char(t,minus(length(t),1))),'.sav'),[C('路径检查',t)],[C('资源路径',t)])])])
   seq.append(C('表达式'))
  seq.extend([take(')'),ins('Win64 frame','4989e34883e4f04883ec704c895c2468')])
  for j in range(n):
   load=['498b4b','498b53','4d8b43','4d8b4b'][j] if j<4 else '498b43'
   seq.append(ins('arg '+str(j+1),load+('%02x'%(8*(n-1-j)))))
   if j>=4:seq.append(ins('stack argument','48894424%02x'%(8*j)))
  return [*seq,*E('call '+name),ins('restore win64 frame','488b6424684883c4%02x50'%(8*n)),setv('结果类型','int')]
 proc('窗口调用',choose(*[v for name,n in apis.items() for v in (eq(a,name),invoke(name,n))],[fail('未知窗口接口')]),'值')
 proc('窗口局部',[adv,C('绑定',a,0),If(gt(rank,0),[fail('不支持窗口数组')]),If(anyof(a,['WNDCLASSA','MSG','PAINTSTRUCT']),[If(isT('='),[adv]),*eat('{','}'),C('分配区',80),access('wide',size(sym)),ins('zero Windows structure','31c9' + ''.join('488948%02x'%i for i in range(0,80,8)))],[take('='),C('表达式'),*E('pop rax'),access('wide',size(sym))]),take(';')],'值')
 # Native WNDCLASSA offsets on x64. The source callback is compiled with the register ABI.
 proc('窗口字段写',[access('reference',a),*E('push rax'),adv,take('.'),C('填写类字段',t),take(';')],'值')
 def store(name,offset):
  rhs=[C('表达式')] if name!='lpfnWndProc' else [If(Not(eq(item('返回类型',index('函数名',t)),'LRESULT')),[fail('需要已定义的窗口过程')]),C('分支','lea callback ','488d05',cat('fn:',t,'/4')),*E('push rax'),adv]
  return [adv,take('='),*rhs,ins('write '+name,'5859488941%02x'%offset)]
 proc('填写类字段',choose(*[v for k,o in [('lpfnWndProc',8),('hInstance',24),('lpszClassName',64)] for v in (eq(a,k),store(k,o))],[fail('不支持此窗口类字段')]),'值')
 proc('消息字段读',[access('reference',a),take('.'),*choose(*[v for k,o in [('hwnd',0),('message',8),('wParam',16),('lParam',24)] for v in (isT(k),[ins('read '+k,('8b40' if o==8 else '488b40')+'%02x50'%o)])],[fail('未知 MSG 字段')]),adv,setv('结果类型','int')],'值')
