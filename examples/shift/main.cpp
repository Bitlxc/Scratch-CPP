// Night Shift: hold a corridor against three maintenance drones.
#include <iostream>
#include <cmath>
#include <conio.h>
#include <windows.h>
#include <cstdlib>
using namespace std;
struct Drone {double x,y; int hp;};

int replay(int mode,int tick){
    if(mode==3)return 0;
    if(tick==0 || tick==1 || tick==2 || tick==3 || tick==4 || tick==20 || tick==21)return ' ';
    if(tick>=5 && tick<=7)return 'w';
    if(tick==8 || tick==9)return 'd';
    return 0;
}

int main(){
    cout<<" NIGHT SHIFT / Clear three drones. Shots stop at walls."<<endl;
    cout<<" 1 Pilot    2 Clear replay    3 Defeat replay: ";
    int mode;cin>>mode;
    if(mode<1 || mode>3)return 0;
    int walls[5]={2047,1057,1903,1025,2047};
    int dx[8]={1,1,0,-1,-1,-1,0,1};
    int dy[8]={0,1,1,1,0,-1,-1,-1};
    Drone bots[3]={{3,1,2},{4,1,2},{7,1,2}};
    int width=39;
    double* depth=new double[width];
    double* front=new double[width];
    int target[39];
    int x=1,y=1,h=0,tick=0,hp=3,kills=0;
    double lens=std::tan(0.6);
    while(hp>0 && kills<3 && tick<400){
        int cmd=0;
        if(mode==1){if(_kbhit())cmd=_getch();}
        else cmd=replay(mode,tick);
        if(cmd=='x')break;
        if(cmd=='a')h=(h+7)%8;
        if(cmd=='d')h=(h+1)%8;
        if(cmd=='w' || cmd=='s'){
            int step=cmd=='w'?1:-1;
            int nx=x+dx[h]*step,ny=y+dy[h]*step;
            bool blocked=false;
            for(int j=0;j<3;++j){if(bots[j].hp>0 && bots[j].x==nx && bots[j].y==ny)blocked=true;}
            if(!blocked && (walls[ny]&(1<<nx))==0 && (walls[y]&(1<<nx))==0 && (walls[ny]&(1<<x))==0){x=nx;y=ny;}
        }
        ++tick;
        // Follow the U-shaped corridor, choosing the next waypoint toward the pilot.
        if(tick%4==0){
            for(int k=0;k<3;++k){
                if(bots[k].hp>0){
                    int bx=static_cast<int>(bots[k].x),by=static_cast<int>(bots[k].y);
                    int tx=x,ty=y;
                    if(by<3 && (bx<=4 && x>4 || bx>=7 && x<7 || y==3)){
                        tx=bx<=4?4:7;ty=3;
                    }else if(by==3 && y<3){tx=x<=4?4:7;ty=y;}
                    if(bx<tx)++bx;
                    else if(bx>tx)--bx;
                    else if(by<ty)++by;
                    else if(by>ty)--by;
                    bool occupied=false;
                    for(int q=0;q<3;++q){if(q!=k && bots[q].hp>0 && bots[q].x==bx && bots[q].y==by)occupied=true;}
                    if(bx==x && by==y)--hp;
                    else if(!occupied && (walls[by]&(1<<bx))==0){bots[k].x=bx;bots[k].y=by;}
                }
            }
        }
        double angle=h*0.7853981633974483;
        double fx=std::cos(angle);
        double fy=std::sin(angle);
        for(int col=0;col<39;++col){
            double u=(col-19)*lens/19;
            double rx=fx-u*fy;
            double ry=fy+u*fx;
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
        for(int col=0;col<width;++col){front[col]=depth[col];target[col]=-1;}
        for(int i=0;i<3;++i){
            if(bots[i].hp>0){
                double ax=bots[i].x-x+0.04;
                double ay=bots[i].y-y;
                double z=ax*fx+ay*fy;
                double side=ay*fx-ax*fy;
                if(z>0.1){
                    for(int c=0;c<width;++c){
                        double offset=(c-19)*lens*z/19-side;
                        if(offset>=-0.34 && offset<=0.34 && z<front[c]){front[c]=z;target[c]=i;}
                    }
                }
            }
        }
        int aim=target[19];
        int hit=-1;
        if(cmd==' ' && aim>=0 && hp>0){
            hit=aim;bots[aim].hp-=1;
            if(bots[aim].hp==0)++kills;
        }
        system("cls");
        cout<<" NIGHT SHIFT   T "<<tick<<"  HP "<<hp<<"  CLEAR "<<kills<<"/3  DIR "<<h*45<<"  X "<<x<<" Y "<<y<<endl;
        cout<<" +---------------------------------------+"<<endl;
        for(int r=0;r<15;++r){
            cout<<" |";
            for(int c=0;c<39;++c){
                int half=static_cast<int>(5.8/depth[c]);
                int dist=std::abs(r-7);
                int size=static_cast<int>(3.5/front[c])+1;
                if(r==7 && c==19)cout<<"+";
                else if(target[c]>=0 && dist<=size){
                    if(target[c]==hit)cout<<"*";
                    else if(dist==size)cout<<"-";
                    else if(r==6 && c%4==1)cout<<"O";
                    else cout<<"@";
                }else if(dist>half){
                    if(r>7 && (r+c)%4==0)cout<<".";
                    else cout<<" ";
                }else if(dist==half)cout<<"=";
                else if(depth[c]<1.2)cout<<"#";
                else if(depth[c]<2.4)cout<<"%";
                else if(depth[c]<4.0)cout<<":";
                else cout<<".";
            }
            cout<<"|  ";
            if(r<5){
                for(int m=0;m<11;++m){
                    bool hasBot=false;
                    for(int j=0;j<3;++j){if(bots[j].x==m && bots[j].y==r && bots[j].hp>0)hasBot=true;}
                    if(m==x && r==y)cout<<"P";
                    else if(hasBot)cout<<"D";
                    else if(walls[r]&(1<<m))cout<<"#";
                    else cout<<" ";
                }
            }
            if(r==6)cout<<"W/S  MOVE     A/D  TURN";
            if(r==7)cout<<"SPACE  FIRE   X  EXIT";
            if(r==9)cout<<"DRONES  "<<bots[0].hp<<" / "<<bots[1].hp<<" / "<<bots[2].hp;
            if(r==10)cout<<"AIM "<<aim<<"  HIT "<<hit;
            if(r==12 && cmd==' ' && hit<0)cout<<"MISS";
            cout<<endl;
        }
        cout<<" +---------------------------------------+"<<endl;
        if(hp>0 && kills<3)Sleep(mode==1?350:12);
    }
    delete[] front;
    delete[] depth;
    if(hp<=0)cout<<"OVERRUN"<<endl;
    else if(kills==3)cout<<"SECTOR CLEAR"<<endl;
    else cout<<"ABORTED"<<endl;
    return 0;
}
