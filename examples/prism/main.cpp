// PRISM / Find the key, then reach the eastern airlock.
#include <iostream>
#include <cmath>
#include <conio.h>
#include <windows.h>
#include <cstdlib>
using namespace std;

int replay(int mode,int tick){
    int direct[21]={'s','w','w','d','d','w','w','a','a','w','w','w','a','a','w','w','d','d','w','w','w'};
    int detour[37]={'s','w','w','d','d','w','w','d','d','w','w','a','a','w','w','a','a','w','w','w','w','a','a','w','w','d','d','w','a','a','w','w','d','d','w','w','w'};
    if(mode==2 && tick<37)return detour[tick];
    if(mode==3 && tick<21)return direct[tick];
    return 'x';
}

int main(){
    cout<<" PRISM / Retrieve K and enter the exit E"<<endl;
    cout<<" 1 Explore   2 Escape replay   3 Locked replay: ";
    int mode;cin>>mode;
    if(mode<1 || mode>3)return 0;
    int walls[9]={2047,1057,1463,1153,1757,1089,1309,1089,2047};
    int dx[8]={1,1,0,-1,-1,-1,0,1};
    int dy[8]={0,1,1,1,0,-1,-1,-1};
    double depth[39];
    double camera[2][39];
    int x=1,y=1,h=0,tick=0,key=0,hits=0,gate=0;
    double lens=std::tan(0.6);
    while(true){
        int cmd=0;
        if(mode==1){if(_kbhit())cmd=_getch();}
        else cmd=replay(mode,tick);
        if(cmd=='x'){cout<<"ABORTED"<<endl;return 0;}
        if(cmd=='a')h=(h+7)%8;
        if(cmd=='d')h=(h+1)%8;
        if(cmd=='w' || cmd=='s'){
            int step=cmd=='w'?1:-1;
            int nx=x+dx[h]*step,ny=y+dy[h]*step;
            gate=0;
            // Reject diagonal corner cutting as well as direct impact.
            if((walls[ny]&(1<<nx)) || (walls[y]&(1<<nx)) || (walls[ny]&(1<<x)))++hits;
            else if(nx==9 && ny==1 && key==0)gate=1;
            else{x=nx;y=ny;}
            if(x==3 && y==5)key=1;
        }
        ++tick;
        double angle=h*0.7853981633974483;
        double fx=std::cos(angle);
        double fy=std::sin(angle);
        for(int col=0;col<39;++col){
            double u=(col-19)*lens/19;
            camera[0][col]=fx-u*fy;
            camera[1][col]=fy+u*fx;
            double rx=camera[0][col];
            double ry=camera[1][col];
            int sx=1,sy=1;
            double tx=0.54;
            double ty=0.5;
            if(rx<0.0){sx=-1;rx=-rx;tx=0.46;}
            if(ry<0.0){sy=-1;ry=-ry;}
            if(rx<0.0000001)rx=0.0000001;
            if(ry<0.0000001)ry=0.0000001;
            tx/=rx;ty/=ry;
            int gx=x,gy=y;
            // Cross the next vertical or horizontal cell boundary until a wall is hit.
            do{
                if(tx<ty){gx+=sx;depth[col]=tx;tx+=1.0/rx;}
                else{gy+=sy;depth[col]=ty;ty+=1.0/ry;}
            }while((walls[gy]&(1<<gx))==0);
        }
        system("cls");
        cout<<" PRISM  X "<<x<<" Y "<<y<<" DIR "<<h*45<<" KEY "<<key<<" HITS "<<hits<<endl;
        cout<<" +---------------------------------------+"<<endl;
        for(int r=0;r<15;++r){
            cout<<" |";
            for(int c=0;c<39;++c){
                int half=static_cast<int>(5.8/depth[c]);
                int dist=std::abs(r-7);
                if(r==7 && c==19)cout<<"+";
                else if(dist>half){
                    if(r>7 && (r+c)%4==0)cout<<".";
                    else cout<<" ";
                }else if(dist==half)cout<<"=";
                else if(depth[c]<1.2)cout<<"#";
                else if(depth[c]<2.4)cout<<"%";
                else if(depth[c]<4.0)cout<<":";
                else cout<<".";
            }
            cout<<"|  ";
            if(r<9){
                for(int m=0;m<11;++m){
                    if(m==x && r==y)cout<<"@";
                    else if(m==3 && r==5 && key==0)cout<<"K";
                    else if(m==9 && r==1)cout<<"E";
                    else if(walls[r]&(1<<m))cout<<"#";
                    else cout<<" ";
                }
            }
            if(r==10)cout<<"W/S move";
            if(r==11)cout<<"A/D turn";
            if(r==12)cout<<"X quit";
            if(r==14 && gate==1)cout<<"LOCKED";
            cout<<endl;
        }
        cout<<" +---------------------------------------+"<<endl;
        if(x==9 && y==1){cout<<"ESCAPED"<<endl;return 0;}
        if(mode==3 && gate==1){cout<<"KEY REQUIRED"<<endl;return 0;}
        Sleep(mode==1?110:12);
    }
}
