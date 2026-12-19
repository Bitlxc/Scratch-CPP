#include <windows.h>
#include <string>
#include <iostream>
#include <cmath>
struct Vec {
    double x; double y;
    Vec(double a=0,double b=0):x(a),y(b){}
    Vec operator+(const Vec& v) const {Vec r(x+v.x,y+v.y);return r;}
    Vec operator-(const Vec& v) const {Vec r(x-v.x,y-v.y);return r;}
    Vec operator*(double scale) const {Vec r(x*scale,y*scale);return r;}
    Vec operator/(double scale) const {Vec r(x/scale,y/scale);return r;}
    bool operator==(const Vec& v) const {return x==v.x && y==v.y;}
    double dot(const Vec& v) const {return x*v.x+y*v.y;}
    double length() const {return std::sqrt(x*x+y*y);}
    Vec normalized() const {
        double size=length();Vec unit;
        if(size>0.0){unit.x=x/size;unit.y=y/size;}
        return unit;
    }
};
// Reflect only when travelling into the surface. A zero normal is harmless.
Vec reflect(Vec velocity,Vec normal){
    Vec axis=normal.normalized();
    double approach=velocity.dot(axis);
    if(approach>=0.0)return velocity;
    return velocity-axis*(2.0*approach);
}
// Point to the ball centre from the nearest point of an axis-aligned brick.
Vec contact(Vec centre,int left,int top,int right,int bottom){
    Vec nearest=centre;
    if(centre.x<left)nearest.x=left;
    if(centre.x>right)nearest.x=right;
    if(centre.y<top)nearest.y=top;
    if(centre.y>bottom)nearest.y=bottom;
    return centre-nearest;
}
struct Orb {
    double x;double y;double vx;double vy;int active;
    void bounce(Vec normal){
        Vec velocity(vx,vy);Vec result=reflect(velocity,normal);
        vx=result.x;vy=result.y;
    }
};
// State: paddle, left, right, mode, auto, breaks, balls, saves, walls, ticks, paused.
int reset(Orb* balls,int bricks[],int s[]){
    for(int i=0;i<11;++i)s[i]=0;
    s[0]=368;s[6]=3;
    for(int i=0;i<21;++i)bricks[i]=1;
    for(int i=0;i<3;++i){
        balls[i].x=286+i*82;balls[i].y=348-i*18;
        balls[i].vx=i*4-4;balls[i].vy=0.0-7.0;balls[i].active=1;
    }
    balls[1].vx=2.5;return 0;
}
int advance(Orb* balls,int bricks[],int s[]){
    s[9]+=1;
    int motion=(s[2]-s[1])*14;
    if(s[4]){
        double best=0.0;int target=s[0];
        for(int i=0;i<3;++i){
            if(balls[i].active && balls[i].vy>0.0 && balls[i].y>best){best=balls[i].y;target=balls[i].x;}
        }
        motion=target-s[0];if(motion>22)motion=22;if(motion<0-22)motion=0-22;
    }
    s[0]+=motion;if(s[0]<96)s[0]=96;if(s[0]>640)s[0]=640;
    for(int i=0;i<3;++i){
        for(int part=0;part<3 && balls[i].active;++part){
            double oldY=balls[i].y;
            balls[i].x+=balls[i].vx/3.0;balls[i].y+=balls[i].vy/3.0;
            if(balls[i].x<32 || balls[i].x>704){
                int sign=1;if(balls[i].x>704)sign=0-1;
                Vec wall(sign,0);balls[i].bounce(wall);s[8]+=1;
                if(sign==1)balls[i].x=32;else balls[i].x=704;
            }
            if(balls[i].y<60){Vec ceiling(0,1);balls[i].bounce(ceiling);balls[i].y=60;s[8]+=1;}
            if(balls[i].y<=196){
                Vec centre(balls[i].x,balls[i].y);
                for(int j=0;j<21;++j){
                    if(bricks[j]){
                        int left=36+j%7*96,top=78+j/7*36;
                        if(centre.x>=left-8 && centre.x<=left+96 && centre.y>=top-8 && centre.y<=top+34){
                            Vec n=contact(centre,left,top,left+88,top+26);
                            double distance=n.dot(n);
                            if(distance<=64.0 && balls[i].vx*n.x+balls[i].vy*n.y<0.0){
                                balls[i].bounce(n);bricks[j]=0;s[5]+=1;
                                if(s[5]==1)std::cout<<"FIRST "<<i<<" "<<j<<std::endl;
                                break;
                            }
                        }
                    }
                }
            }
            if(oldY<=392 && balls[i].y>=392 && balls[i].vy>0.0){
                double offset=balls[i].x-s[0];
                if(offset>=0.0-72.0 && offset<=72.0){
                    Vec face(offset/240.0,0-1);balls[i].bounce(face);balls[i].y=392;s[7]+=1;
                    if(s[7]==1)std::cout<<"SAVE "<<i<<std::endl;
                }
            }
            if(balls[i].y>436){balls[i].active=0;s[6]-=1;}
        }
    }
    if(s[5]>=12)s[3]=2;else if(s[6]==0)s[3]=3;
    if(s[3]!=1)std::cout<<"END "<<s[3]<<" "<<s[5]<<" "<<s[6]<<" "<<s[7]<<" "<<s[8]<<" "<<s[9]<<std::endl;
    return 0;
}
LRESULT CALLBACK WndProc(HWND hwnd,UINT event,WPARAM key,LPARAM data){
    static int s[11];static int bricks[21];static Orb* balls=new Orb[3];
    if(event==WM_CREATE){reset(balls,bricks,s);return 0;}
    if(event==WM_KILLFOCUS){s[1]=0;s[2]=0;return 0;}
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==65 || key==VK_LEFT)s[1]=down;
        if(key==68 || key==VK_RIGHT)s[2]=down;
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && (key==82 || key==80 || key==VK_SPACE)){
            if(key==VK_SPACE && s[3]==1){
                s[10]=1-s[10];
                if(s[10])SetWindowTextA(hwnd,"Sky Chimes - Paused");else SetWindowTextA(hwnd,"Sky Chimes - Play");
            }else{
                reset(balls,bricks,s);s[3]=1;s[4]=key==80;
                SetWindowTextA(hwnd,"Sky Chimes - Play");SetTimer(hwnd,1,24,NULL);
            }
            InvalidateRect(hwnd,NULL,FALSE);
        }
        return 0;
    }
    if(event==WM_TIMER && key==1 && s[3]==1 && !s[10]){
        int steps=s[4]?3:1;
        for(int i=0;i<steps && s[3]==1;++i)advance(balls,bricks,s);
        if(s[3]!=1){
            KillTimer(hwnd,1);
            if(s[3]==2)SetWindowTextA(hwnd,"Sky Chimes - Clear");else SetWindowTextA(hwnd,"Sky Chimes - Retry");
        }
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};HDC screen=BeginPaint(hwnd,&ps);HDC dc=CreateCompatibleDC(screen);
        HBITMAP frame=CreateCompatibleBitmap(screen,960,480);HGDIOBJ prev=SelectObject(dc,frame);
        HPEN line=CreatePen(PS_SOLID,1,14864066);HGDIOBJ oldPen=SelectObject(dc,line);
        HBRUSH blue=CreateSolidBrush(14182948);HBRUSH red=CreateSolidBrush(6970606);
        HBRUSH gold=CreateSolidBrush(4966143);HBRUSH mint=CreateSolidBrush(12046960);
        HBRUSH sky=CreateSolidBrush(16774119);HGDIOBJ paper=SelectObject(dc,sky);
        Rectangle(dc,5,5,955,475);
        SelectObject(dc,paper);Rectangle(dc,24,52,712,436);Rectangle(dc,732,52,936,436);
        TextOutA(dc,30,17,"SKY CHIMES",10);
        TextOutA(dc,530,17,"BREAK 12",8);
        for(int j=0;j<21;++j){
            if(bricks[j]){
                int x=36+j%7*96,y=78+j/7*36;
                if(j<7)SelectObject(dc,red);else if(j<14)SelectObject(dc,gold);else SelectObject(dc,mint);
                Rectangle(dc,x,y,x+88,y+26);SelectObject(dc,paper);Rectangle(dc,x+6,y+4,x+36,y+7);
            }
        }
        for(int i=0;i<3;++i){
            if(balls[i].active){
                int x=balls[i].x,y=balls[i].y;
                if(i==0)SelectObject(dc,red);else if(i==1)SelectObject(dc,blue);else SelectObject(dc,gold);
                Ellipse(dc,x-8,y-8,x+8,y+8);SelectObject(dc,paper);Ellipse(dc,x-5,y-5,x-1,y-1);
            }
        }
        SelectObject(dc,blue);Rectangle(dc,s[0]-72,400,s[0]+72,414);
        SelectObject(dc,mint);Rectangle(dc,s[0]-27,401,s[0]+27,406);
        TextOutA(dc,752,76,"BROKEN",6);TextOutA(dc,864,76,std::to_string(s[5]).c_str(),s[5]<10?1:2);
        for(int k=0;k<12;++k){
            if(k<s[5])SelectObject(dc,blue);else SelectObject(dc,sky);
            int x=752+k*14;Rectangle(dc,x,110,x+11,127);
        }
        TextOutA(dc,752,152,"BALLS",5);TextOutA(dc,866,152,std::to_string(s[6]).c_str(),1);
        TextOutA(dc,752,195,"SAVES",5);TextOutA(dc,866,195,std::to_string(s[7]).c_str(),s[7]<10?1:2);
        SelectObject(dc,sky);Rectangle(dc,746,253,922,306);
        if(s[3]==0)TextOutA(dc,783,267,"READY",5);
        else if(s[3]==2)TextOutA(dc,783,267,"CLEAR",5);
        else if(s[3]==3)TextOutA(dc,783,267,"RETRY",5);
        else if(s[10])TextOutA(dc,776,267,"PAUSED",6);
        else if(s[4])TextOutA(dc,774,267,"DEMO",4);
        else TextOutA(dc,781,267,"PLAY",4);
        TextOutA(dc,756,333,"P   Demo",8);TextOutA(dc,756,375,"R   Retry",9);
        if(s[3]==1)TextOutA(dc,38,445,"A/D  Move     Space  Pause / Resume     Esc  Exit",49);
        else TextOutA(dc,38,445,"Space  Launch     A/D  Move     P  Auto demo",44);
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,paper);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(line);DeleteObject(sky);DeleteObject(mint);DeleteObject(blue);DeleteObject(red);DeleteObject(gold);DeleteDC(dc);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){KillTimer(hwnd,1);delete[] balls;PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchChimes40";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchChimes40","Sky Chimes",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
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
