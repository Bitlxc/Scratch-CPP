// Cloud Atlas. Two 28 x 7 maps followed by one disposable playfield.
#include <windows.h>
#include <iostream>
#include <cstdio>
#include <string>
#include <utility>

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
// Closest point of the relative motion segment to the origin. Tangency counts.
bool swept(Vec start,Vec finish){
    Vec travel=finish-start;
    double span=travel.length();
    if(span==0.0)return start.dot(start)<=784.0;
    Vec axis=travel.normalized();
    double along=0.0-start.dot(axis);
    if(along<0.0)along=0.0;
    if(along>span)along=span;
    Vec nearest=start+axis*along;
    return nearest.dot(nearest)<=784.0;
}
Vec screenPosition(Vec world,int cameraColumn){
    Vec camera(cameraColumn,0);
    Vec offset=camera*50;
    Vec origin(20,58);
    return world-offset+origin;
}

// The callback owns one resizable pool shared by all frames.
struct Patrol {
    int home;
    double x;
    double previousX;
    int row;
    double speed;
    int range;

    Patrol():home(0),x(0),previousX(0),row(0),speed(1.5),range(18){}
    Patrol(int cell,int index)
        : home(cell%28*50+25), x(home), previousX(home), row{cell/28}, speed(1.5), range(18) {
        if(index%2!=0){speed=0.0-3.5;range=21;}
    }
    Patrol& operator=(const Patrol& src){
        home=src.home;x=src.x;previousX=src.previousX;row=src.row;speed=src.speed;range=src.range;
        return *this;
    }
    Patrol& operator=(Patrol&& src){
        home=src.home;x=src.x;previousX=src.previousX;row=src.row;speed=src.speed;range=src.range;
        src.speed=0.0;
        return *this;
    }
    Patrol& operator+=(int ticks){
        for(int tick=0;tick<ticks;++tick)step();
        return *this;
    }
    void step(){
        previousX=x;x+=speed;
        double delta=x-home;
        if(delta>=range || delta<=-range)speed=0.0-speed;
    }
    bool touches(Vec before,Vec after) const {
        Vec from(previousX,row*50+29);Vec to(x,row*50+29);
        return swept(before-from,after-to);
    }
};
int checksum(int a[],int offset){
    int sum=30;
    for(int i=0;i<392;++i)sum=(sum*131+a[offset+i]*(i+1))%1000003;
    return sum;
}
int saveGrid(int cells[],int slot){
    int header[4]={302807,1,392,checksum(cells,0)};
    int ok=0;
    if(slot==0){
        FILE* f=fopen("atlasA.sav","wb");if(!f)return 0;
        ok=fwrite(header,4,4,f)==4 && fwrite(cells,4,392,f)==392;
        if(fclose(f)!=0)return 0;
    }else{
        FILE* f=fopen("atlasB.sav","wb");if(!f)return 0;
        ok=fwrite(header,4,4,f)==4 && fwrite(cells,4,392,f)==392;
        if(fclose(f)!=0)return 0;
    }
    return ok;
}
int loadGrid(int cells[],int slot){
    int buf[397];int count=0;
    if(slot==0){
        FILE* f=fopen("atlasA.sav","rb");if(!f)return 0;
        count=fread(buf,1,1585,f);fclose(f);
    }else{
        FILE* f=fopen("atlasB.sav","rb");if(!f)return 0;
        count=fread(buf,1,1585,f);fclose(f);
    }
    if(count!=1584 || buf[0]!=302807 || buf[1]!=1 || buf[2]!=392)return -1;
    for(int level=0;level<2;++level){
        int starts=0,goals=0;
        for(int i=0;i<196;++i){
            int t=buf[4+level*196+i];if(t<0 || t>7)return -1;
            if(t==3)++starts;if(t==4)++goals;
        }
        if(starts>1 || goals>1)return -1;
    }
    if(checksum(buf,4)!=buf[3])return -1;
    for(int i=0;i<392;++i)cells[i]=buf[i+4];
    return 1;
}
int seed(int a[]){
    for(int i=0;i<392;++i)a[i]=0;
    for(int l=0;l<2;++l){
        int base=l*196;
        for(int c=0;c<28;++c)a[base+168+c]=1;
        a[base+141]=3;a[base+166]=4;
        a[base+143]=5;a[base+164]=5;
        a[base+145+l*3]=6;a[base+150+l*4]=7;
        a[base+155+l*4]=2;
        a[base+161-l*10]=2;
        a[base+61+l*3]=2;
        for(int i=0;i<3;++i){a[base+88+i+l*3]=1;a[base+102+i-l*5]=1;}
    }
    return 0;
}
int playable(int a[]){
    for(int l=0;l<2;++l){
        int start=0,goal=0;
        for(int i=0;i<196;++i){int t=a[l*196+i];if(t==3)++start;if(t==4)++goal;}
        if(start!=1 || goal!=1)return 0;
    }
    return 1;
}
// s: tool, undo, count, slot, mode, note, x, feet, vy, ground, left, right, jump,
//    level, camera column, coins, gate open, patrol count, blocked, demo, ticks.
int camera(int s[]){
    int c=s[6]/50-6;if(c<0)c=0;if(c>14)c=14;s[14]=c;return 0;
}
int advanceMap(int a[],int s[],Patrol* enemies){
    for(int i=0;i<s[17];++i)enemies[i]+=1;s[20]+=1;
    if(s[20]==12 && s[17]>=3){
        std::cout<<"PATROL "<<s[13]+1<<" "<<s[17]<<" "<<enemies[1].x<<" "<<enemies[2].x<<std::endl;
    }
    Vec position(s[6],s[7]);
    // One timer tick is 32 ms; keep the subpixel result until collision checks.
    Vec velocity((s[11]-s[10])*312.5,0);
    if(s[19])velocity.x=312.5;
    Vec proposed=position+velocity*32/1000;
    int nx=proposed.x;
    if(proposed==position)s[18]=0;
    else if(nx>=14 && nx<1386){
        int blocked=0;
        if(!s[16]){
            for(int r=0;r<7;++r)if(a[392+r*28+nx/50]==7)blocked=1;
        }
        if(blocked){
            if(!s[18])std::cout<<"BLOCK "<<s[13]+1<<" "<<nx/50<<std::endl;
            s[18]=1;
        }else{s[6]=nx;s[18]=0;}
    }
    camera(s);
    int col=s[6]/50,old=s[7];
    if(s[19] && col<26 && a[532+col+1]==2)s[12]=1;
    if(s[12] && s[9])s[8]=-23;
    s[12]=0;s[8]+=3;s[7]+=s[8];s[9]=0;
    for(int r=0;r<7;++r){
        int top=r*50;
        if(a[392+r*28+col]==1 && old<=top && s[7]>=top && s[8]>=0){s[7]=top;s[8]=0;s[9]=1;}
    }
    if(s[7]>374)s[4]=3;
    int row=(s[7]-16)/50;
    Vec before(position.x,position.y-16);Vec after(s[6],s[7]-16);
    for(int i=0;i<s[17];++i){
        if(enemies[i].touches(before,after))s[4]=3;
    }
    if(row>=0 && row<7){
        int p=392+row*28+col,t=a[p];
        if(t==5){s[15]+=1;a[p]=0;}
        if(t==6 && !s[16]){s[16]=1;std::cout<<"OPEN "<<s[13]+1<<std::endl;}
        if(t==4 && s[4]==1){
            std::cout<<"FLAG "<<s[13]+1<<" "<<s[15]<<std::endl;
            if(s[13]==0){s[13]=1;s[4]=4;}else s[4]=2;
        }
    }
    if(s[4]==2 || s[4]==3)std::cout<<"END "<<s[4]<<" "<<s[13]+1<<" "<<s[15]<<std::endl;
    return 0;
}
LRESULT CALLBACK WndProc(HWND hwnd,UINT event,WPARAM key,LPARAM data){
    static int history[32][4];
    static int s[22]; // s[21] is the current pool capacity; mode 4 loads a level.
    static int* grid=new int[588];
    static Patrol* enemies=new Patrol[2];
    if(event==WM_CREATE){s[0]=1;s[21]=2;seed(grid);return 0;}
    if(event==WM_KILLFOCUS){s[10]=0;s[11]=0;s[12]=0;return 0;}
    int cmd=-1;
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==65 || key==VK_LEFT)s[10]=down;
        if(key==68 || key==VK_RIGHT)s[11]=down;
        if(down && key==VK_SPACE)s[12]=1;
        if(down && key==69){KillTimer(hwnd,1);s[4]=0;s[5]=0;SetWindowTextA(hwnd,"Cloud Atlas");InvalidateRect(hwnd,NULL,FALSE);}
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && key==82)cmd=5;
        if(down && key==80)cmd=9;
    }
    if(event==WM_LBUTTONDOWN){
        int x=data&65535,y=(data>>16)&65535;
        if(s[4]!=0){KillTimer(hwnd,1);s[4]=0;s[5]=0;SetWindowTextA(hwnd,"Cloud Atlas");}
        else if(x>=20 && x<720 && y>=58 && y<408){
            int base=s[13]*196,pos=base+(y-58)/50*28+s[14]+(x-20)/50;
            int before=grid[pos],after=s[0],other=-1;
            if(before!=after){
                if(after==3 || after==4){
                    for(int i=base;i<base+196;++i)if(grid[i]==after){other=i;grid[i]=0;}
                }
                if(s[1]==32){
                    for(int k=1;k<32;++k){for(int j=0;j<4;++j)history[k-1][j]=history[k][j];}
                    s[1]=31;
                }
                int h=s[1];history[h][0]=pos;history[h][1]=before;history[h][2]=after;history[h][3]=other;
                s[1]+=1;s[2]=s[1];grid[pos]=after;s[5]=1;
            }
        }else if(x>=744 && x<940 && y>=58 && y<402)s[0]=(1+(y-58)/43)%8;
        else if(y>=420 && y<468 && x>=20 && x<944)cmd=(x-20)/154;
        else if(y>=10 && y<48 && x>=20 && x<320)cmd=6+(x-20)/100;
        InvalidateRect(hwnd,NULL,FALSE);
    }
    if(cmd>=0){
        if((cmd==0 && s[1]>0) || (cmd==1 && s[1]<s[2])){
            if(cmd==0)s[1]-=1;
            int h=s[1],pos=history[h][0],other=history[h][3];
            s[13]=pos/196;s[14]=pos%28<14?0:14;grid[pos]=history[h][1+cmd];
            if(other>=0)grid[other]=cmd==0?history[h][2]:0;
            if(cmd==1)s[1]+=1;
            s[5]=1;
        }
        if(cmd==2){s[3]=1-s[3];s[5]=0;}
        if(cmd==3)s[5]=saveGrid(grid,s[3])?2:3;
        if(cmd==4){int ok=loadGrid(grid,s[3]);if(ok==1){s[1]=0;s[2]=0;s[5]=4;}else{s[5]=ok==0?5:6;std::cout<<"LOAD ERROR "<<s[5]<<std::endl;}}
        if(cmd==6){s[13]=1-s[13];s[14]=0;}
        if(cmd==7 && s[14]>0)s[14]-=1;
        if(cmd==8 && s[14]<14)s[14]+=1;
        if(cmd==5 || cmd==9){
            if(!playable(grid))s[5]=7;
            else{
                s[10]=0;s[11]=0;s[5]=0;s[13]=0;s[15]=0;s[19]=cmd==9;
                s[4]=4;
            }
        }
        if(s[4]!=4){InvalidateRect(hwnd,NULL,FALSE);return 0;}
    }
    if(event==WM_TIMER && key==1 && s[4]==1){
        int wasBlocked=s[18];advanceMap(grid,s,enemies);
        if(s[18] && !wasBlocked)SetWindowTextA(hwnd,"Cloud Atlas - Locked");
        else if(wasBlocked && !s[18] && s[4]==1)SetWindowTextA(hwnd,"Cloud Atlas - Play");
        if(s[4]==2 || s[4]==3){
            KillTimer(hwnd,1);
            if(s[4]==2)SetWindowTextA(hwnd,"Cloud Atlas - Clear");else SetWindowTextA(hwnd,"Cloud Atlas - Retry");
        }
        if(s[4]!=4){InvalidateRect(hwnd,NULL,FALSE);return 0;}
    }
    if(s[4]==4){
        int count=0;
        for(int i=0;i<196;++i){
            int tile=grid[196*s[13]+i];grid[392+i]=tile;
            if(tile==2){
                if(count==s[21]){
                    int capacity=count*2;if(capacity>196)capacity=196;
                    Patrol* bigger=new Patrol[capacity];
                    for(int j=0;j<count;++j)bigger[j]=std::move(enemies[j]);
                    delete[] enemies;enemies=bigger;s[21]=capacity;
                    std::cout<<"POOL "<<count<<" "<<capacity<<std::endl;
                }
                Patrol spawned(i,count);
                enemies[count]=spawned;++count;
            }
            if(tile==3){s[6]=i%28*50+25;s[7]=i/28*50+50;}
        }
        s[8]=0;s[9]=0;s[12]=0;s[16]=0;s[17]=count;s[18]=0;s[20]=0;
        camera(s);s[4]=1;SetWindowTextA(hwnd,"Cloud Atlas - Play");SetTimer(hwnd,1,32,NULL);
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
        int base=s[4]==0?s[13]*196:392;
        if(s[4]==0){
            SelectObject(dc,paper);for(int i=0;i<3;++i)Rectangle(dc,20+100*i,10,114+100*i,48);
            if(s[13])TextOutA(dc,34,17,"Map 2",5);else TextOutA(dc,34,17,"Map 1",5);
            TextOutA(dc,137,17,"Left",4);TextOutA(dc,234,17,"Right",5);
            SelectObject(dc,blue);Rectangle(dc,324+s[14]*4,24,380+s[14]*4,34);
            TextOutA(dc,754,16,"CLOUD ATLAS",11);
            if(s[5]==0)TextOutA(dc,464,16,"P: auto travel",14);
            if(s[5]==1)TextOutA(dc,464,16,"Edited",6);
            if(s[5]==2)TextOutA(dc,464,16,"Saved",5);
            if(s[5]==3)TextOutA(dc,464,16,"Write failed",12);
            if(s[5]==4)TextOutA(dc,464,16,"Loaded",6);
            if(s[5]==5)TextOutA(dc,464,16,"Empty slot",10);
            if(s[5]==6)TextOutA(dc,464,16,"Invalid map",11);
            if(s[5]==7)TextOutA(dc,464,16,"Need start + goal",17);
        }else{
            if(s[13])TextOutA(dc,28,16,"Map 2",5);else TextOutA(dc,28,16,"Map 1",5);
            TextOutA(dc,166,16,"A/D Move   Space Jump   E Edit",30);
        }
        for(int r=0;r<7;++r){
            for(int c=0;c<14;++c){
                int x=20+c*50,y=58+r*50,t=grid[base+r*28+c+s[14]];
                if(s[4]==0){SelectObject(dc,paper);Rectangle(dc,x,y,x+50,y+50);}
                if(t==1){SelectObject(dc,blue);Rectangle(dc,x+1,y+1,x+49,y+49);SelectObject(dc,mint);Rectangle(dc,x+1,y+1,x+49,y+12);}
                if(t==2 && !s[4]){SelectObject(dc,red);Ellipse(dc,x+5,y+10,x+45,y+48);SelectObject(dc,paper);Ellipse(dc,x+12,y+22,x+19,y+31);Ellipse(dc,x+30,y+22,x+37,y+31);}
                if(t==3 && s[4]==0){SelectObject(dc,mint);Ellipse(dc,x+6,y+6,x+44,y+44);SelectObject(dc,blue);Rectangle(dc,x+18,y+16,x+32,y+34);}
                if(t==4){SelectObject(dc,blue);Rectangle(dc,x+9,y+5,x+14,y+48);SelectObject(dc,gold);Rectangle(dc,x+14,y+6,x+44,y+29);}
                if(t==5){SelectObject(dc,gold);Ellipse(dc,x+11,y+8,x+39,y+42);SelectObject(dc,paper);Rectangle(dc,x+23,y+17,x+27,y+33);}
                if(t==6){SelectObject(dc,blue);Rectangle(dc,x+4,y+39,x+46,y+48);SelectObject(dc,mint);Rectangle(dc,x+10,y+27,x+40,y+40);}
                if(t==7){
                    if(s[4] && s[16]){SelectObject(dc,mint);Rectangle(dc,x+6,y+42,x+44,y+48);}
                    else{if(s[4]){SelectObject(dc,red);Rectangle(dc,x+23,58,x+27,408);}SelectObject(dc,red);Rectangle(dc,x+10,y+2,x+40,y+48);SelectObject(dc,gold);Ellipse(dc,x+21,y+17,x+31,y+28);}
                }
            }
        }
        if(s[4]==0){
            for(int i=0;i<8;++i){
                int y=58+i*43;
                if(s[0]==(i+1)%8)SelectObject(dc,mint);else SelectObject(dc,paper);
                Rectangle(dc,744,y,940,y+40);
                if(i==0)TextOutA(dc,788,y+7,"Tile",4);
                if(i==1)TextOutA(dc,788,y+7,"Patrol",6);
                if(i==2)TextOutA(dc,788,y+7,"Start",5);
                if(i==3)TextOutA(dc,788,y+7,"Flag",4);
                if(i==4)TextOutA(dc,788,y+7,"Coin",4);
                if(i==5)TextOutA(dc,788,y+7,"Switch",6);
                if(i==6)TextOutA(dc,788,y+7,"Gate",4);
                if(i==7)TextOutA(dc,788,y+7,"Erase",5);
            }
            for(int i=0;i<6;++i){
                int x=20+i*154;
                if(i==5)SelectObject(dc,mint);else SelectObject(dc,paper);
                Rectangle(dc,x,420,x+146,468);
                if(i==0)TextOutA(dc,x+38,429,"Undo",4);
                if(i==1)TextOutA(dc,x+38,429,"Redo",4);
                if(i==2){if(s[3])TextOutA(dc,x+24,429,"Slot B",6);else TextOutA(dc,x+24,429,"Slot A",6);}
                if(i==3)TextOutA(dc,x+38,429,"Save",4);
                if(i==4)TextOutA(dc,x+38,429,"Load",4);
                if(i==5)TextOutA(dc,x+38,429,"Play",4);
            }
        }else{
            for(int i=0;i<s[17];++i){
                int px=20+enemies[i].x-s[14]*50;int py=58+enemies[i].row*50;
                if(px>=35 && px<705){
                    SelectObject(dc,red);Ellipse(dc,px-19,py+10,px+19,py+48);
                    SelectObject(dc,paper);Ellipse(dc,px-12,py+21,px-5,py+31);Ellipse(dc,px+5,py+21,px+12,py+31);
                    int look=enemies[i].speed>0?2:-2;
                    SelectObject(dc,blue);Rectangle(dc,px-10+look,py+24,px-6+look,py+29);Rectangle(dc,px+7+look,py+24,px+11+look,py+29);
                }
            }
            TextOutA(dc,755,72,"COINS",5);
            int coins=s[15];
            TextOutA(dc,848,72,std::to_string(coins).c_str(),coins<10?1:coins<100?2:3);
            if(s[16])TextOutA(dc,755,125,"Gate open",9);else TextOutA(dc,755,125,"Gate shut",9);
            if(s[18])TextOutA(dc,755,180,"Find switch",11);
            int active=s[17];TextOutA(dc,755,218,"Patrols",7);
            TextOutA(dc,867,218,std::to_string(active).c_str(),active<10?1:active<100?2:3);
            if(s[19])TextOutA(dc,755,264,"Auto run",8);
            Vec player(s[6],s[7]);
            Vec screenPoint=screenPosition(player,s[14]);
            int x=screenPoint.x,y=screenPoint.y;
            if(y>=40 && y<=430){SelectObject(dc,blue);Rectangle(dc,x-14,y-32,x+14,y);SelectObject(dc,mint);Rectangle(dc,x-11,y-26,x+11,y-16);}
            if(s[4]==2)TextOutA(dc,260,428,"CLEAR  /  E to edit",19);
            else if(s[4]==3)TextOutA(dc,260,428,"RETRY  /  R to play",19);
            else TextOutA(dc,230,428,"Reach the yellow flag",21);
        }
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,paper);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(line);DeleteObject(sky);DeleteObject(mint);DeleteObject(blue);DeleteObject(red);DeleteObject(gold);DeleteDC(dc);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){KillTimer(hwnd,1);delete[] enemies;delete[] grid;PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchAtlas30";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchAtlas30","Cloud Atlas",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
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
