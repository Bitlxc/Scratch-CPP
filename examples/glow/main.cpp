// Glow Orchard: meet the golden seeds at the silver guide line.
#include <windows.h>
#include <iostream>
LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    // running, tick, height slot, catches, demo, up, down, finished, hit glow
    static int s[9];
    int route[6]={0,4,1,3,0,4};
    if(event==WM_CREATE){s[2]=2;return 0;}
    if(event==WM_KILLFOCUS){s[5]=0;s[6]=0;return 0;}
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==65 || key==VK_LEFT)s[5]=down;
        if(key==68 || key==VK_RIGHT)s[6]=down;
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && (key==VK_SPACE || key==82 || key==80)){
            if(s[0])KillTimer(hwnd,1);
            for(int k=0;k<9;++k)s[k]=0;
            s[0]=1;s[2]=2;s[4]=key==80;
            SetWindowTextA(hwnd,"Glow Orchard");
            SetTimer(hwnd,1,s[4]?48:88,NULL);
            InvalidateRect(hwnd,NULL,FALSE);
        }
        return 0;
    }
    if(event==WM_TIMER && key==1 && s[0]){
        int wave=s[1]/18;
        int goal=route[wave];
        int direction=s[6]-s[5];
        if(s[4])direction=(goal>s[2])-(goal<s[2]);
        if(s[1]%3==0){s[2]+=direction;if(s[2]<0)s[2]=0;if(s[2]>4)s[2]=4;}
        s[1]+=1;
        if(s[8]>0)s[8]-=1;
        if(s[1]%18==15){
            if(goal==s[2]){s[3]+=1;s[8]=7;}
            std::cout<<wave<<","<<s[2]<<","<<s[3]<<std::endl;
        }
        if(s[1]==108){
            s[0]=0;s[7]=1;KillTimer(hwnd,1);
            if(s[3]>=4)SetWindowTextA(hwnd,"Glow Orchard - Bloom");
            else SetWindowTextA(hwnd,"Glow Orchard - Dusk");
        }
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};
        HDC screen=BeginPaint(hwnd,&ps);
        HDC dc=CreateCompatibleDC(screen);
        HBITMAP frame=CreateCompatibleBitmap(screen,960,480);
        HGDIOBJ prev=SelectObject(dc,frame);
        HPEN edge=CreatePen(PS_SOLID,2,14668728);
        HGDIOBJ oldPen=SelectObject(dc,edge);
        HBRUSH sky=CreateSolidBrush(16774631);
        HBRUSH amber=CreateSolidBrush(4769279);
        HBRUSH leaf=CreateSolidBrush(13162088);
        HGDIOBJ oldBrush=SelectObject(dc,sky);
        Rectangle(dc,8,8,650,472);
        for(int j=0;j<5;++j){
            int cy=68+j*86;
            for(int m=0;m<8;++m){
                int x=235+((m*49+400-(s[1]*4)%392)%392);
                MoveToEx(dc,x,cy,NULL);LineTo(dc,x+9,cy);
            }
        }
        int y=68+s[2]*86;
        int sy=68+route[(s[1]/18)%6]*86;
        int sx=603-(s[1]%18)*27;
        if(s[1]%18<15 && !s[7]){
            SelectObject(dc,amber);Ellipse(dc,sx-19,sy-19,sx+19,sy+19);
            SelectObject(dc,leaf);Ellipse(dc,sx+3,sy-30,sx+24,sy-14);
        }
        // Two packed 3-bit palette halves per row. The DIB is top-down BGRX.
        int palette[7]={15201791,1521237,6870728,16762184,16777202,15958369,3767456};
        int left[10]={73728,82944,82944,74240,37448,46809,46881,4680,0,0};
        int right[10]={0,4162,4682,60849,59505,60849,4681,513,0,0};
        if((s[1]/3)%2==1){
            left[0]=0;left[1]=0;left[2]=0;left[3]=0;
            left[6]=74529;left[7]=83016;left[8]=82944;left[9]=73728;
        }
        int pixels[120];
        for(int row=0;row<10;++row){
            int bits=left[row];
            for(int col=0;col<12;++col){
                if(col==6)bits=right[row];
                pixels[row*12+col]=palette[bits&7];bits=bits>>3;
            }
        }
        int header[11]={40,12,-10,2097153,BI_RGB,480,0,0,0,0,0};
        StretchDIBits(dc,100,y-40,96,80,0,0,12,10,pixels,(BITMAPINFO*)header,DIB_RGB_COLORS,SRCCOPY);
        for(int i=0;i<8;++i){
            int px=90-((i*9+s[1]*3)%72);
            int py=y+((i*13+s[1]*2)%29)-14;
            for(int r=-2;r<=2;++r){SetPixel(dc,px+r,py,6390259);SetPixel(dc,px,py+r,6390259);}
        }
        if(s[8]>0){
            for(int n=0;n<8;++n){int d=(8-s[8])*7;int px=192+(n%3-1)*d;int py=y+(n/3-1)*d;
                for(int j=-4;j<=4;++j){SetPixel(dc,px+j,py,8820240);SetPixel(dc,px,py+j,8820240);}
            }
        }
        TextOutA(dc,684,40,"GLOW ORCHARD",12);
        TextOutA(dc,684,110,"COLLECT 4 OF 6",14);
        SelectObject(dc,amber);
        for(int i=0;i<6;++i){if(i==s[3])SelectObject(dc,oldBrush);Ellipse(dc,684+i*42,163,716+i*42,195);}
        if(s[7]){
            if(s[3]>=4)TextOutA(dc,684,230,"IN BLOOM",8);
            else TextOutA(dc,684,230,"DUSK",4);
        }else if(s[4])TextOutA(dc,684,230,"DEMO",4);
        else if(s[0])TextOutA(dc,684,230,"FLYING",6);
        else TextOutA(dc,684,230,"SPACE TO FLY",12);
        TextOutA(dc,684,315,"A Up   D Down",13);
        TextOutA(dc,684,360,"P Demo  R Retry",15);
        TextOutA(dc,684,405,"Esc     Exit",12);
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,oldBrush);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(sky);DeleteObject(amber);DeleteObject(leaf);DeleteObject(edge);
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
    wc.lpszClassName="ScratchBloom25";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchBloom25","Glow Orchard",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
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
