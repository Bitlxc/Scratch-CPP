// Tide Courier - collect eight waves of energy, avoid the two red buoys.
#include <windows.h>
#include <iostream>
LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    // state: running, tick, lane, lives, points, left, right, autopilot, cooldown, finish
    static int s[10];
    int route[8]={0,3,1,4,0,2,4,1};
    if(event==WM_CREATE){s[2]=2;s[3]=3;return 0;}
    if(event==WM_KILLFOCUS){s[5]=0;s[6]=0;return 0;}
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==VK_LEFT || key==65)s[5]=down;
        if(key==VK_RIGHT || key==68)s[6]=down;
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && (key==VK_SPACE || key==82 || key==80)){
            if(s[0])KillTimer(hwnd,1);
            for(int i=0;i<10;++i)s[i]=0;
            s[2]=2;s[3]=3;s[0]=1;
            if(key==80)s[7]=1;
            SetTimer(hwnd,1,s[7]?32:90,NULL);
            InvalidateRect(hwnd,NULL,FALSE);
        }
        return 0;
    }
    if(event==WM_TIMER && key==1 && s[0]){
        int wave=s[1]/20;
        int goal=route[wave];
        int direction=s[6]-s[5];
        if(s[7])direction=(goal>s[2])-(goal<s[2]);
        if(direction==0)s[8]=0;
        if(s[8]==0 && direction!=0){
            s[2]+=direction;
            if(s[2]<0)s[2]=0;
            if(s[2]>4)s[2]=4;
            s[8]=3;
        }
        if(s[8]>0)s[8]-=1;
        s[1]+=1;
        if(s[1]%20==17){
            if(s[2]==goal)s[4]+=10;
            else if(s[2]==(goal+2)%5 || s[2]==(goal+1)%5)s[3]-=1;
            std::cout<<wave<<","<<s[2]<<","<<s[3]<<","<<s[4]<<std::endl;
        }
        if(s[3]==0 || s[1]==160){
            KillTimer(hwnd,1);s[0]=0;s[9]=1;
            if(s[3]==0)SetWindowTextA(hwnd,"Tide Courier - Lost");
            else SetWindowTextA(hwnd,"Tide Courier - Delivered");
        }else if(s[1]==1)SetWindowTextA(hwnd,"Tide Courier");
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};
        HDC screen=BeginPaint(hwnd,&ps);
        HDC dc=CreateCompatibleDC(screen);
        HBITMAP frame=CreateCompatibleBitmap(screen,960,480);
        HGDIOBJ prev=SelectObject(dc,frame);
        HPEN border=CreatePen(PS_SOLID,2,14995651);
        HGDIOBJ oldPen=SelectObject(dc,border);
        HBRUSH sea=CreateSolidBrush(16643046);
        HBRUSH red=CreateSolidBrush(6575341);
        HBRUSH green=CreateSolidBrush(9160462);
        HBRUSH blue=CreateSolidBrush(13920808);
        HGDIOBJ oldBrush=SelectObject(dc,sea);
        Rectangle(dc,6,6,956,474);
        for(int lane=0;lane<5;++lane){
            int x=22+lane*118;
            Rectangle(dc,x,22,x+108,454);
            for(int mark=0;mark<6;++mark){
                int y=30+(mark*70+s[1]*5)%416;
                MoveToEx(dc,x+49,y,NULL);LineTo(dc,x+59,y);
            }
        }
        int goal=route[(s[1]/20)%8];
        int y=54+(s[1]%20)*20;
        if(!s[9] && s[1]%20<=17){
            if(!s[0])y=176;
            for(int j=0;j<3;++j){
                int x=76+((goal+j)%5)*118;
                if(j==0){SelectObject(dc,green);Ellipse(dc,x-23,y-23,x+23,y+23);}
                else{SelectObject(dc,red);Rectangle(dc,x-25,y-21,x+25,y+21);}
            }
        }
        int ship=76+s[2]*118;
        SelectObject(dc,blue);Rectangle(dc,ship-36,388,ship+36,420);
        Ellipse(dc,ship-20,370,ship+20,410);
        TextOutA(dc,642,38,"TIDE COURIER",12);
        TextOutA(dc,642,102,"HULL",4);SelectObject(dc,red);
        for(int i=0;i<s[3];++i)Ellipse(dc,750+i*46,102,780+i*46,132);
        TextOutA(dc,642,163,"CARGO  /  10 each",17);SelectObject(dc,green);
        for(int i=0;i<8;++i){
            if(i*10>=s[4])SelectObject(dc,oldBrush);
            Rectangle(dc,642+i*36,206,671+i*36,236);
        }
        if(s[9]){
            if(s[3]==0)TextOutA(dc,642,269,"HULL LOST",9);
            else TextOutA(dc,642,269,"DELIVERED",9);
        }else if(s[7])TextOutA(dc,642,269,"AUTOPILOT",9);
        else if(s[0])TextOutA(dc,642,269,"IN TRANSIT",10);
        else TextOutA(dc,642,269,"SPACE TO START",14);
        TextOutA(dc,642,336,"A / D   Move",12);
        TextOutA(dc,642,375,"P Demo   R Retry",16);
        TextOutA(dc,642,414,"Esc     Exit",12);
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,oldBrush);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(sea);DeleteObject(red);DeleteObject(green);DeleteObject(blue);DeleteObject(border);
        DeleteDC(dc);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){KillTimer(hwnd,1);PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchTide24";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchTide24","Tide Courier",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
    if(!win)return 11;
    ShowWindow(win,SW_SHOW);
    InvalidateRect(win,NULL,FALSE);UpdateWindow(win);
    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
