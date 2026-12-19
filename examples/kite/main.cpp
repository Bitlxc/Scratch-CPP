// Kitepost: deliver a letter through two floating gardens.
#include <windows.h>
#include <iostream>
LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    // x, feet, vy, grounded, level, tick, left, right, jump, mode, outcome, camera
    static int s[12];
    if(event==WM_CREATE){s[0]=60;s[1]=368;s[3]=1;return 0;}
    if(event==WM_KILLFOCUS){s[6]=0;s[7]=0;s[8]=0;return 0;}
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==VK_LEFT || key==65)s[6]=down;
        if(key==VK_RIGHT || key==68)s[7]=down;
        if(down && key==VK_SPACE)s[8]=1;
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && (key==80 || key==82 || key==69)){
            KillTimer(hwnd,1);
            for(int i=0;i<12;++i)s[i]=0;
            s[0]=60;s[1]=368;s[3]=1;
            if(key==80)s[9]=1;
            if(key==69)s[9]=2;
            SetWindowTextA(hwnd,"Kitepost");
            SetTimer(hwnd,1,s[9]?26:55,NULL);InvalidateRect(hwnd,NULL,FALSE);
        }
        return 0;
    }
    int stage=s[4];
    int start[4]={0,408,720,1020};int end[4]={300,720,900,1500};
    int floorY[4]={368,312,368,368};
    if(stage==1){end[0]=324;start[1]=456;floorY[1]=326;end[1]=804;start[2]=804;end[2]=960;start[3]=1092;}
    int patrol=606+stage*76+std::abs(s[5]%24-12)*3-18;
    if(event==WM_TIMER && key==1 && s[10]==0){
        int dx=s[7]-s[6];int jump=s[8];s[8]=0;
        if(s[9]){
            dx=1;
            jump=s[0]==228+stage*36;
            if(s[9]==1 && (s[0]==504+stage*60 || s[0]==828+stage*60))jump=1;
        }
        if(jump && s[3]){s[2]=-30;s[3]=0;}
        int old=s[1];s[0]+=dx*12;if(s[0]<36)s[0]=36;
        s[2]+=3;s[1]+=s[2];s[3]=0;
        for(int i=0;i<4;++i){
            if(s[0]>=start[i] && s[0]<end[i] && old<=floorY[i] && s[1]>=floorY[i]){
                if(s[2]>3)std::cout<<"LAND "<<stage<<" "<<s[0]<<" "<<floorY[i]<<std::endl;
                s[1]=floorY[i];s[2]=0;s[3]=1;
            }
        }
        s[11]=s[0]-280;if(s[11]<0)s[11]=0;if(s[11]>540)s[11]=540;
        s[5]+=1;
        if(s[1]>462)s[10]=1;
        if(std::abs(s[0]-patrol)<39 && s[1]>floorY[1]-36 && s[1]-50<floorY[1])s[10]=2;
        if(s[0]>=1344){
            std::cout<<"POST "<<stage<<" "<<s[5]<<std::endl;
            if(stage==1)s[10]=3;
            else{s[4]=1;s[0]=60;s[1]=368;s[2]=0;s[3]=1;s[5]=0;s[11]=0;}
        }
        if(s[10]){
            KillTimer(hwnd,1);std::cout<<"END "<<s[10]<<" "<<s[0]<<std::endl;
            if(s[10]==1)SetWindowTextA(hwnd,"Kitepost - Fall");
            if(s[10]==2)SetWindowTextA(hwnd,"Kitepost - Bump");
            if(s[10]==3)SetWindowTextA(hwnd,"Kitepost - Delivered");
        }
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};HDC screen=BeginPaint(hwnd,&ps);
        HDC dc=CreateCompatibleDC(screen);HBITMAP frame=CreateCompatibleBitmap(screen,960,480);
        HGDIOBJ prev=SelectObject(dc,frame);
        HPEN edge=CreatePen(PS_SOLID,2,13219217);HGDIOBJ oldPen=SelectObject(dc,edge);
        HBRUSH sky=CreateSolidBrush(stage?14346236:16773596);
        HBRUSH grass=CreateSolidBrush(stage?15511733:12375924);
        HBRUSH soil=CreateSolidBrush(9992790);HBRUSH red=CreateSolidBrush(6578415);
        HGDIOBJ oldBrush=SelectObject(dc,sky);Rectangle(dc,6,6,956,474);
        SelectObject(dc,oldBrush);
        for(int i=0;i<3;++i){
            int cx=60+i*312-s[11]/4;int cy=118+i%2*35;
            if(cx>16){Ellipse(dc,cx,cy,cx+130,cy+40);Ellipse(dc,cx+32,cy-22,cx+95,cy+30);}
        }
        for(int i=0;i<4;++i){
            int a=start[i]-s[11],b=end[i]-s[11],y=floorY[i];
            if(a<8)a=8;if(b>954)b=954;
            if(b>a){
                SelectObject(dc,soil);Rectangle(dc,a,y,b,420);
                SelectObject(dc,grass);Rectangle(dc,a,y,b,y+14);
                for(int j=0;j<12;++j){int p=start[i]+j*42+16-s[11];if(p>a && p+13<b)Rectangle(dc,p,y+23,p+13,y+31);}
            }
        }
        int ex=patrol-s[11],ey=floorY[1];
        SelectObject(dc,red);Ellipse(dc,ex-25,ey-40,ex+25,ey);
        SelectObject(dc,oldBrush);Ellipse(dc,ex-15,ey-29,ex-5,ey-17);Ellipse(dc,ex+4,ey-29,ex+14,ey-17);
        int flag=1344-s[11];
        if(flag<880){SelectObject(dc,soil);Rectangle(dc,flag,250,flag+7,368);SelectObject(dc,red);Rectangle(dc,flag+7,250,flag+68,292);}
        // Two passes: retain the sky in the mask, then add the courier pixels.
        int colors[5]={0,2110550,16758101,16773580,556934};
        int left[12]={4608,41472,74240,74304,74888,74888,74816,147968,149568,148040,37376,4608};
        int right[12]={4608,5184,5257,38034,38026,42122,5851,804,6436,4900,73,72};
        if(!s[3] || s[5]%6>=3){left[11]=576;right[11]=576;}
        int mask[144],ink[144];
        for(int j=0;j<12;++j){
            int bits=left[j];
            for(int i=0;i<12;++i){
                if(i==6)bits=right[j];int idx=j*12+i;int col=bits&7;bits=bits>>3;
                mask[idx]=col==0?16777215:0;ink[idx]=colors[col];
            }
        }
        int info[11]={40,12,-12,2097153,BI_RGB,576,0,0,0,0,0};
        int px=s[0]-s[11]-30,py=s[1]-60;
        StretchDIBits(dc,px,py,60,60,0,0,12,12,mask,(BITMAPINFO*)info,DIB_RGB_COLORS,SRCAND);
        StretchDIBits(dc,px,py,60,60,0,0,12,12,ink,(BITMAPINFO*)info,DIB_RGB_COLORS,SRCPAINT);
        if(stage==0)TextOutA(dc,32,26,"KITEPOST / 01   SKY GARDEN",26);
        else TextOutA(dc,32,26,"KITEPOST / 02   PEACH RIDGE",27);
        if(s[10]==1)TextOutA(dc,624,26,"FELL  /  R RETRY",16);
        else if(s[10]==2)TextOutA(dc,624,26,"BUMP  /  R RETRY",16);
        else if(s[10]==3)TextOutA(dc,624,26,"MAIL DELIVERED",14);
        else if(s[9])TextOutA(dc,744,26,"AUTO RUN",8);
        else TextOutA(dc,624,26,"REACH THE FLAG",14);
        TextOutA(dc,26,434,"A/D MOVE    SPACE JUMP    R RETRY    P DEMO    ESC EXIT",55);
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,oldBrush);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(sky);DeleteObject(grass);DeleteObject(red);DeleteObject(soil);DeleteObject(edge);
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
    wc.lpszClassName="ScratchKite26";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchKite26","Kitepost",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
    if(!win)return 11;
    ShowWindow(win,SW_SHOW);
    InvalidateRect(win,NULL,FALSE);UpdateWindow(win);
    SetTimer(win,1,55,NULL);
    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
