#include <windows.h>
// Static storage: state, then packed start/end points, ink and stroke ID.
LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    static int s[256];
    if(event==WM_CREATE){s[1]=10;s[2]=13920808;return 0;}
    if(event==WM_COMMAND){
        int cmd=key&65535;
        if(cmd>=10 && cmd<=12)s[1]=cmd;
        if(cmd==13)s[2]=13920808;
        if(cmd==14)s[2]=6319822;
        if(cmd==15)s[2]=7576072;
        if(cmd==16 && s[0]>0){
            int last=s[7+s[0]*4];
            while(s[0]>0 && s[7+s[0]*4]==last)s[0]-=1;
        }
        if(cmd==17)s[0]=0;
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_LBUTTONDOWN || event==WM_MOUSEMOVE || event==WM_LBUTTONUP){
        int x=data&65535,y=(data>>16)&65535;
        if(x>32767)x=22;
        if(y>32767)y=98;
        if(x<22)x=22;if(x>950)x=950;
        if(y<98)y=98;if(y>430)y=430;
        int pt=x+(y<<16);
        if(event==WM_LBUTTONDOWN){
            if(((data>>16)&65535)<94)return 0;
            s[3]=pt;s[5]=1;s[6]+=1;SetCapture(hwnd);return 0;
        }
        if(s[5]==0)return 0;
        if(event==WM_LBUTTONUP){ReleaseCapture();s[5]=0;}
        if(s[1]!=10 && event==WM_MOUSEMOVE)return 0;
        if(pt==s[3] || s[0]>=62)return 0;
        int slot=8+s[0]*4;
        s[slot]=s[3];s[slot+1]=pt;
        s[slot+2]=s[2]+((s[1]-10)<<24);s[slot+3]=s[6];
        s[0]+=1;s[3]=pt;
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};
        HDC dc=BeginPaint(hwnd,&ps);
        HPEN edge=CreatePen(PS_SOLID,2,14995651);
        HGDIOBJ original=SelectObject(dc,edge);
        Rectangle(dc,14,90,960,438);
        HGDIOBJ brush=SelectObject(dc,GetStockObject(NULL_BRUSH));
        for(int i=0;i<s[0];++i){
            int k=8+i*4;
            int x1=s[k]&65535,y1=s[k]>>16,x2=s[k+1]&65535,y2=s[k+1]>>16;
            int tool=s[k+2]>>24;
            HPEN pen=CreatePen(PS_SOLID,6,s[k+2]&16777215);
            SelectObject(dc,pen);
            if(tool==0){MoveToEx(dc,x1,y1,NULL);LineTo(dc,x2,y2);}
            else{
                if(x1>x2){int tmp=x1;x1=x2;x2=tmp;}
                if(y1>y2){int tmp=y1;y1=y2;y2=tmp;}
                if(tool==1)Rectangle(dc,x1,y1,x2,y2);
                else Ellipse(dc,x1,y1,x2,y2);
            }
            SelectObject(dc,edge);DeleteObject(pen);
        }
        SelectObject(dc,brush);
        HBRUSH ink=CreateSolidBrush(s[2]);SelectObject(dc,ink);
        Rectangle(dc,22,451,58,481);
        SelectObject(dc,brush);DeleteObject(ink);
        if(s[1]==10)TextOutA(dc,80,451,"Pen  ",5);
        if(s[1]==11)TextOutA(dc,80,451,"Box  ",5);
        if(s[1]==12)TextOutA(dc,80,451,"Oval ",5);
        if(s[0]>=62)TextOutA(dc,200,451,"Full - undo or clear",20);
        else TextOutA(dc,200,451,"Drag on the canvas  ",20);
        SelectObject(dc,original);DeleteObject(edge);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchSketch23";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchSketch23","Sketchpad",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
    if(!win)return 11;
    CreateWindowExA(0,"BUTTON","Pen",WS_VISIBLE | WS_CHILD,22,16,108,54,win,(HMENU)10,app,NULL);
    CreateWindowExA(0,"BUTTON","Box",WS_VISIBLE | WS_CHILD,140,16,108,54,win,(HMENU)11,app,NULL);
    CreateWindowExA(0,"BUTTON","Oval",WS_VISIBLE | WS_CHILD,258,16,108,54,win,(HMENU)12,app,NULL);
    CreateWindowExA(0,"BUTTON","Blue",WS_VISIBLE | WS_CHILD,376,16,108,54,win,(HMENU)13,app,NULL);
    CreateWindowExA(0,"BUTTON","Rose",WS_VISIBLE | WS_CHILD,494,16,108,54,win,(HMENU)14,app,NULL);
    CreateWindowExA(0,"BUTTON","Jade",WS_VISIBLE | WS_CHILD,612,16,108,54,win,(HMENU)15,app,NULL);
    CreateWindowExA(0,"BUTTON","Undo",WS_VISIBLE | WS_CHILD,730,16,108,54,win,(HMENU)16,app,NULL);
    CreateWindowExA(0,"BUTTON","Clear",WS_VISIBLE | WS_CHILD,848,16,108,54,win,(HMENU)17,app,NULL);
    ShowWindow(win,SW_SHOW);
    InvalidateRect(win,NULL,FALSE);
    UpdateWindow(win);
    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
