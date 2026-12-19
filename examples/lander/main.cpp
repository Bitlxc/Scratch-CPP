// Drift Dock: guide the capsule onto the seven-cell landing strip.
#include <iostream>
#include <cstdlib>
#include <cmath>
#include <windows.h>
#include <conio.h>
using namespace std;

int replay(int mode, int tick){
    if(mode==2 || mode==3){
        if(tick==2 || tick==4)return 'a';
        if(mode==2 && (tick==20 || tick==28 || tick==33 || tick==35))return ' ';
        if(mode==3 && (tick==20 || tick==23 || tick==26 || tick==29))return ' ';
    }
    return 0;
}

void sky(int col, int row, int tilt, bool burn){
    cout<<" +-----------------------------------------+"<<endl;
    for(int r=12;r>=0;--r){
        cout<<" |";
        for(int c=0;c<=40;++c){
            if(r==row && c==col){
                if(tilt<0)cout<<"<";
                else if(tilt>0)cout<<">";
                else cout<<"^";
            }else if(r==row && c==col-1)cout<<"[";
            else if(r==row && c==col+1)cout<<"]";
            else if(burn && r==row-1 && c==col)cout<<"*";
            else if(r==0 && (c==18 || c==26))cout<<"|";
            else if((c*19+r*37)%107==3)cout<<".";
            else cout<<" ";
        }
        cout<<"|"<<endl;
    }
    cout<<" +-------------------=======---------------+"<<endl;
}

int main(){
    cout<<" DRIFT DOCK  /  Lunar freight"<<endl;
    cout<<" Touch down on ======= at speed 0.34 or less."<<endl;
    cout<<" A/D tilt 15 degrees   SPACE thrust   X quit"<<endl;
    cout<<" 1 Fly   2 Direct   3 Bounce   4 Crash: ";
    int mode;cin>>mode;
    if(mode<1 || mode>4)return 0;
    double x=8.0;
    double y=10.4;
    double vx=0.42;
    double vy=0.0;
    int angle=0, fuel=8, hits=0, tick=0, result=0;
    while(result==0 && tick<180){
        ++tick;
        int key=0;
        if(mode==1){if(_kbhit())key=_getch();}
        else key=replay(mode,tick);
        if(key=='x'){cout<<"ABORTED"<<endl;return 0;}
        if(key=='a' && angle>-60)angle-=15;
        if(key=='d' && angle<60)angle+=15;
        bool burn=key==' ' && fuel>0;
        if(burn){
            double rad=static_cast<double>(angle)*3.141592653589793/180;
            vx+=0.19*std::sin(rad);
            vy+=0.19*std::cos(rad);
            --fuel;
        }
        vy-=0.024;
        x+=vx;
        y+=vy;
        if(x<1.0){x=2.0-x;vx*=-0.8;}
        if(x>39.0){x=78.0-x;vx*=-0.8;}
        if(y>12.0){y=24.0-y;vy*=-0.62;}
        double speed=std::sqrt(vx*vx+vy*vy);
        if(y<=0.0){
            if(speed>0.76)result=2;
            else if(x>=19.0 && x<=25.0 && speed<=0.34)result=1;
            else if(hits>=2)result=3;
            else{++hits;y=-y;vy*=-0.62;vx*=0.88;}
            if(result!=0)y=0.0;
        }
        system("cls");
        cout<<" DRIFT DOCK   T "<<tick<<"   FUEL "<<fuel<<"   TILT "<<angle<<endl;
        cout<<" X "<<x<<"  Y "<<y<<"  V "<<speed<<"  HITS "<<hits<<endl;
        // Round half-cell ties upward despite binary64 accumulation error.
        sky(static_cast<int>(x+0.5000000001),static_cast<int>(y+0.5000000001),angle,burn);
        cout<<" A/D tilt   SPACE burn   X quit   V <= 0.34"<<endl;
        if(result==0)Sleep(mode==1?240:12);
    }
    if(result==1)cout<<"DOCKED"<<endl;
    else if(result==2)cout<<"CRASH"<<endl;
    else cout<<"LOST"<<endl;
    return 0;
}
