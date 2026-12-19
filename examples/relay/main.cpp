// SIGNAL RUN -- original console escort game. Each bit represents one lane.
#include <iostream>
#include <windows.h>
#include <conio.h>
using namespace std;
constexpr int LANES=11;
constexpr int ROWS=10;
constexpr int MASK=2047;
int countBits(int x){
    int n=0;
    while(x){x &= x-1; ++n;}
    return n;
}
class Escort {
    int bots[ROWS], beams[ROWS], flash[ROWS];
    int lane, hull, score, frame, pulse, hits, lost, wave, charge;
    bool autoFire;
public:
    Escort(){
        for(int i=0;i<ROWS;i++){bots[i]=0;beams[i]=0;flash[i]=0;}
        lane=5;hull=6;score=0;frame=0;pulse=2;hits=0;lost=0;wave=1;charge=0;autoFire=true;
    }
    void collide(){
        for(int i=0;i<ROWS;i++){
            int impact=bots[i]&beams[i];
            flash[i] |= impact;
            int killed=countBits(impact);
            hits+=killed;score+=killed*100;charge+=killed;
            bots[i] &= ~impact; beams[i] &= ~impact;
        }
        if(charge>=6){++pulse;charge-=6;}
    }
    bool tick(int key){
        if(key=='a' && lane>0)--lane;
        if(key=='d' && lane<LANES-1)++lane;
        if(key=='f')autoFire=!autoFire;
        if(key=='x')return false;
        for(int r=0;r<ROWS;r++)flash[r]=0;
        if(key==' ' && pulse>0){beams[ROWS-1] |= MASK;--pulse;}
        if(autoFire && frame%2==0)beams[ROWS-1] |= 1<<lane;
        collide();
        if(frame%3==0){
            int missed=countBits(bots[ROWS-1]);
            hull-=missed;lost+=missed;
            for(int y=ROWS-1;y>0;--y)bots[y]=bots[y-1];
            bots[0]=0;
            if(frame<90 && frame%6==0){
                int group=frame/6;
                wave=1+group/5;
                int center=(5+group*3)%LANES;
                int row=1<<center;
                if(wave>=2)row |= 1<<((center+4)%LANES);
                if(wave==3)row |= 1<<((center+8)%LANES);
                bots[0]=row & MASK;
            }
        }
        collide();
        for(int j=0;j<ROWS-1;j++)beams[j]=beams[j+1];
        beams[ROWS-1]=0;
        collide();++frame;
        return hull>0 && frame<115;
    }
    void display(){
        system("cls");
        cout<<" SIGNAL RUN    /    RELAY 09"<<endl;
        cout<<" WAVE "<<wave<<"/3   HULL "<<hull<<"   EMP "<<pulse<<endl;
        cout<<" +---------------------------------+"<<endl;
        for(int r=0;r<ROWS;r++){
            cout<<" |";
            for(int c=0;c<LANES;c++){
                int bit=1<<c;
                if(flash[r]&bit)cout<<" * ";
                else if(bots[r]&bit)cout<<"<V>";
                else if(beams[r]&bit)cout<<" | ";
                else if(((frame+r+c*7)&15)==0)cout<<" . ";
                else cout<<"   ";
            }
            cout<<"|"<<endl;
        }
        cout<<" |";
        for(int i=0;i<LANES;i++){
            if(i==lane)cout<<"/^\\";
            else cout<<"   ";
        }
        cout<<"|"<<endl;
        cout<<" +---------------------------------+"<<endl;
        cout<<" SCORE "<<score<<"  HITS "<<hits<<"  LOST "<<lost<<endl;
        cout<<" A/D move   SPACE pulse   F fire   X exit"<<endl;
        cout<<" FRAME "<<frame<<"   AUTO "<<autoFire<<endl;
    }
    void finish(){
        if(hull<=0)cout<<"RELAY LOST"<<endl;
        else if(frame>=115)cout<<"CONVOY SAFE"<<endl;
        else cout<<"ABORTED"<<endl;
    }
};
int main(){
    cout<<"SIGNAL RUN  /  Protect the relay for three waves."<<endl;
    cout<<"1 Pilot   2 Flight demo   3 Defeat replay   0 Quit: ";
    int mode;cin>>mode;
    if(mode<1 || mode>3)return 0;
    Escort ship;
    int tick=0;
    bool active=true;
    while(active){
        int key=0;
        if(mode==1){if(_kbhit())key=_getch();}
        else if(mode==2){
            // Four pulses just before the lower formations breach the convoy.
            if(tick==23 || tick==47 || tick==71 || tick==95)key=' ';
        }else if(tick==0)key='f';
        active=ship.tick(key);ship.display();
        if(active)Sleep(mode==1?160:12);
        tick++;
    }
    ship.finish();return 0;
}
