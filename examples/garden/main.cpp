// Kitepost: deliver a letter through two floating gardens.
#include <windows.h>
#include <iostream>
#include <cstdio>
#include <string>
// Query -1 loads both files once. Other indices return pixels or platform heights.
int asset(int index){
    static int cache[214];
    if(index>=0)return cache[index];
    FILE* bmp=fopen("courier.bmp","rb");
    if(!bmp)return 31;
    int h[14]={};int tail=0;
    int n=fread(h,1,54,bmp);
    int width=(h[4]>>16)&65535;
    int height=(h[5]>>16)&65535;
    if(width>15 || height>15){fclose(bmp);return 32;}
    int count=width*height;
    if(n!=54 || width<4 || height<4 || count>210){fclose(bmp);return 32;}
    if(h[0]!=19778+(54+4*count)*65536 || h[1]!=0 || h[2]!=3538944 || h[3]!=2621440 || (h[4]&65535)!=0 || (h[5]&65535)!=0 || h[6]!=65536 || h[7]!=32 || (h[8]&65535)!=0){fclose(bmp);return 32;}
    int pixels=fread(cache,4,count,bmp);
    int more=fread(&tail,1,1,bmp);fclose(bmp);
    if(pixels!=count || more!=0)return 32;
    cache[210]=width;cache[211]=height;
    FILE* level=fopen("levels.map","rb");
    if(!level)return 33;
    int text[3]={};int len=fread(text,1,9,level);fclose(level);
    if(len<7 || len>8 || (len==8 && ((text[1]>>24)&255)!=10) || ((text[0]>>24)&255)!=32)return 34;
    for(int i=0;i<2;++i){
        int value=0;
        for(int j=0;j<3;++j){
            int digit=(text[i]>>(8*j))&255;
            if(digit<48 || digit>57)return 34;
            value=value*10+digit-48;
        }
        if(value<288 || value>340)return 34;
        cache[212+i]=value;
    }
    return 0;
}

// Five little-endian 32-bit words: signature, version, two heights and checksum.
int saveMap(int a,int b){
    int words[5]={1263555655,1,a,b,1009*a+57*b+77};
    FILE* file=fopen("garden.sav","wb");if(!file)return 0;
    int wrote=fwrite(words,4,5,file);int closed=fclose(file);
    return wrote==5 && closed==0;
}
int readMap(){
    FILE* file=fopen("garden.sav","rb");if(!file)return 0;
    int words[5]={};int extra=0;
    int n=fread(words,4,5,file);int more=fread(&extra,1,1,file);fclose(file);
    if(n!=5 || more!=0 || words[0]!=1263555655 || words[1]!=1)return -1;
    int a=words[2],b=words[3];
    if(a<288 || a>340 || b<288 || b>340)return -1;
    if(words[4]!=1009*a+57*b+77)return -1;
    return a*1000+b;
}

LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    // x, feet, vy, grounded, level, tick, left, right, jump, mode, outcome, camera
    // 12/13: heights; 14: editor; 15: drag target; 16: status.
    static int s[17];
    if(event==WM_CREATE){
        s[0]=60;s[1]=368;s[3]=1;s[14]=1;
        int saved=readMap();
        if(saved>0){s[12]=saved/1000;s[13]=saved%1000;s[16]=2;}
        else{s[12]=asset(212);s[13]=asset(213);if(saved<0)s[16]=3;}
        std::cout<<"OPEN "<<s[12]<<" "<<s[13]<<" "<<s[16]<<std::endl;return 0;
    }
    if(s[14] && (event==WM_LBUTTONDOWN || event==WM_MOUSEMOVE || event==WM_LBUTTONUP)){
        int mx=data&65535,my=(data>>16)&65535;
        if(event==WM_LBUTTONDOWN){
            if(my>=110 && my<=310 && mx>=60 && mx<900){s[15]=mx<480?1:2;SetCapture(hwnd);}
            if(my>=358 && my<=408){
                if(mx>=60 && mx<240){s[16]=saveMap(s[12],s[13])?1:4;}
                if(mx>=260 && mx<440){int loaded=readMap();if(loaded>0){s[12]=loaded/1000;s[13]=loaded%1000;s[16]=2;}else{s[12]=asset(212);s[13]=asset(213);s[16]=loaded<0?3:0;}}
                if(mx>=460 && mx<640){s[12]=asset(212);s[13]=asset(213);s[16]=5;}
            }
        }
        if(s[15]){int val=288+(my-130+1)/3;if(val<288 || my>32767)val=288;if(val>340)val=340;s[11+s[15]]=val;s[16]=5;}
        if(event==WM_LBUTTONUP && s[15]){s[15]=0;ReleaseCapture();}
        if(event!=WM_MOUSEMOVE || s[15])InvalidateRect(hwnd,NULL,FALSE);
        return 0;
    }
    if(event==WM_KILLFOCUS){s[6]=0;s[7]=0;s[8]=0;return 0;}
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==VK_LEFT || key==65)s[6]=down;
        if(key==VK_RIGHT || key==68)s[7]=down;
        if(down && key==VK_SPACE)s[8]=1;
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && key==69){KillTimer(hwnd,1);s[14]=1;s[15]=0;SetWindowTextA(hwnd,"Kitepost Studio");InvalidateRect(hwnd,NULL,FALSE);return 0;}
        if(down && (key==80 || key==82)){
            KillTimer(hwnd,1);
            for(int i=0;i<12;++i)s[i]=0;
            s[0]=60;s[1]=368;s[3]=1;
            if(key==80)s[9]=1;
            s[14]=0;
            SetWindowTextA(hwnd,"Kitepost");
            SetTimer(hwnd,1,s[9]?26:55,NULL);InvalidateRect(hwnd,NULL,FALSE);
        }
        return 0;
    }
    int stage=s[4];
    int start[4]={0,408,720,1020};int end[4]={300,720,900,1500};
    int floorY[4]={368,312,368,368};
    if(stage==1){end[0]=324;start[1]=456;floorY[1]=326;end[1]=804;start[2]=804;end[2]=960;start[3]=1092;}
    floorY[1]=s[12+stage];
    int patrol=606+stage*76+std::abs(s[5]%24-12)*3-18;
    if(event==WM_TIMER && key==1 && !s[14] && s[10]==0){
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
        if(s[14]){
            TextOutA(dc,60,34,"KITEPOST  /  GARDEN STUDIO",26);
            TextOutA(dc,60,84,"01   SKY GARDEN",15);TextOutA(dc,510,84,"02   PEACH RIDGE",16);
            for(int j=0;j<2;++j){
                int x=60+j*450;int yy=130+(s[12+j]-288)*3;
                SelectObject(dc,oldBrush);Rectangle(dc,x,120,x+390,324);
                SelectObject(dc,soil);Rectangle(dc,x+15,290,x+91,314);Rectangle(dc,x+307,290,x+375,314);
                SelectObject(dc,grass);Rectangle(dc,x+110,yy,x+287,yy+20);
                SelectObject(dc,red);Ellipse(dc,x+186,yy-3,x+211,yy+22);
                TextOutA(dc,x+300,160,std::to_string(s[12+j]).c_str(),3);
            }
            SelectObject(dc,grass);Rectangle(dc,60,358,240,408);SelectObject(dc,oldBrush);
            Rectangle(dc,260,358,440,408);Rectangle(dc,460,358,640,408);
            TextOutA(dc,115,368,"SAVE",4);TextOutA(dc,300,368,"RELOAD",6);TextOutA(dc,485,368,"DEFAULTS",8);
            if(s[16]==1)TextOutA(dc,668,368,"SAVED",5);
            if(s[16]==2)TextOutA(dc,668,368,"LOADED",6);
            if(s[16]==3)TextOutA(dc,660,368,"BAD SAVE",8);
            if(s[16]==4)TextOutA(dc,660,368,"WRITE FAILED",12);
            if(s[16]==5)TextOutA(dc,668,368,"UNSAVED",7);
            TextOutA(dc,60,430,"DRAG HEIGHT    R PLAY    P DEMO    E EDIT    ESC EXIT",53);
        }else{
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
        int w=asset(210),h=asset(211);
        int* mask=new int[w*h];int* ink=new int[w*h];
        for(int j=0;j<h;++j){
            for(int i=0;i<w;++i){
                int idx=j*w+i;
                int col=asset((h-1-j)*w+i)&16777215;
                mask[idx]=col==16711935?16777215:0;ink[idx]=col==16711935?0:col;
            }
        }
        int info[11]={40,w,-h,2097153,BI_RGB,w*h*4,0,0,0,0,0};
        int px=s[0]-s[11]-30,py=s[1]-60;
        StretchDIBits(dc,px,py,60,60,0,0,w,h,mask,(BITMAPINFO*)info,DIB_RGB_COLORS,SRCAND);
        StretchDIBits(dc,px,py,60,60,0,0,w,h,ink,(BITMAPINFO*)info,DIB_RGB_COLORS,SRCPAINT);
        delete[] mask;delete[] ink;
        if(stage==0)TextOutA(dc,32,26,"KITEPOST / 01   SKY GARDEN",26);
        else TextOutA(dc,32,26,"KITEPOST / 02   PEACH RIDGE",27);
        if(s[10]==1)TextOutA(dc,624,26,"FELL  /  R RETRY",16);
        else if(s[10]==2)TextOutA(dc,624,26,"BUMP  /  R RETRY",16);
        else if(s[10]==3)TextOutA(dc,624,26,"MAIL DELIVERED",14);
        else if(s[9])TextOutA(dc,744,26,"AUTO RUN",8);
        else TextOutA(dc,624,26,"REACH THE FLAG",14);
        TextOutA(dc,26,434,"A/D MOVE    SPACE JUMP    R RETRY    E EDIT    ESC EXIT",55);
        }
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,oldBrush);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(sky);DeleteObject(grass);DeleteObject(red);DeleteObject(soil);DeleteObject(edge);
        DeleteDC(dc);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){KillTimer(hwnd,1);PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    int status=asset(-1);
    if(status!=0){std::cout<<"RESOURCE ERROR "<<status<<std::endl;return status;}
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchGarden28";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchGarden28","Kitepost Studio",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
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
