// EMBER VAULT -- three linked floors. The map is stored, not regenerated on load.
#include <iostream>
#include <fstream>
using namespace std;
constexpr int SIZE=100;
// 0 seed, 1 floor, 2 position, 3 HP, 4 potions, 5 blade in bag,
// 6 blade equipped, 7 rune, 8 kills, 9 actions; tiles follow at 10.
void floorMap(int a[]){
    int seed=a[0]+a[1]*7;
    for(int i=0;i<90;i++)a[10+i]=0;
    for(int y=0;y<7;y++)for(int x=0;x<12;x++){
        int t=0;
        if(x==0 || x==11 || y==0 || y==6)t=1;
        if(y!=3 && x>1 && x<10 && (seed+x*5+y*7)%6==0)t=1;
        a[10+y*12+x]=t;
    }
    int side=seed%2==0?12:-12;
    a[2]=37;a[7]=0;
    if(!a[5])a[10+37+side]=2;
    a[10+37-side]=3;
    a[10+40]=4;a[10+43]=5;a[10+45]=6;a[10+46]=7;
    a[10+14+seed%7]=8;
}
int checksum(int a[]){
    int h=79;for(int i=0;i<SIZE;i++)h=(h*31+a[i])%1000003;return h;
}
bool save(int a[]){
    ofstream file("ember.sav");if(!file)return false;
    file<<7101;
    for(int i=0;i<SIZE;i++)file<<a[i];
    file<<checksum(a);file.close();return file.good();
}
bool load(int a[]){
    ifstream in("ember.sav");if(!in)return false;
    int temp[SIZE]={};int version=0,check=0;
    in>>version;
    for(int i=0;i<SIZE;i++)in>>temp[i];
    in>>check;in.close();
    if(!in.good() || version!=7101)return false;
    for(int i=0;i<SIZE;i++)if(temp[i]<0 || temp[i]>99999)return false;
    if(temp[1]<1 || temp[1]>3 || temp[2]>=84 || temp[3]<1 || temp[3]>20)return false;
    if(temp[5]>1 || temp[6]>temp[5] || temp[7]>1 || checksum(temp)!=check)return false;
    for(int i=0;i<84;i++){
        if(temp[i+10]>8)return false;
        if(i<12 || i>=72 || i%12==0 || i%12==11)if(temp[i+10]!=1)return false;
    }
    if(temp[temp[2]+10]!=0)return false;
    for(int i=0;i<SIZE;i++)a[i]=temp[i];return true;
}
void render(int a[]){
    system("cls");
    cout<<" EMBER VAULT  /  F"<<a[1]<<"   HP "<<a[3]<<"/20   T "<<a[9]<<endl;
    cout<<" Potions "<<a[4]<<"   Rune "<<a[7]<<"   Kills "<<a[8]<<endl;
    if(a[6])cout<<" Blade: equipped";else if(a[5])cout<<" Blade: packed";else cout<<" Blade: missing";
    cout<<endl;
    for(int y=0;y<7;y++){
        cout<<"   ";for(int x=0;x<12;x++){
            int i=y*12+x,t=a[10+i];char c='.';
            if(t==1)c='#';if(t==2)c='/';if(t==3)c='+';
            if(t==4)c='g';if(t==5)c='*';if(t==6)c='G';if(t==7)c='>';if(t==8)c='!';
            if(i==a[2])c='@';cout<<c<<" ";
        }cout<<endl;
    }
    cout<<" / blade  + potion  ! trap  g/G foes  * rune  > exit"<<endl;
    cout<<" WASD walk   E equip   H heal   K save   Q quit"<<endl;
}
int main(){
    int a[SIZE]={};cout<<"EMBER VAULT | 1 New  2 Continue  0 Exit: ";int mode;cin>>mode;
    if(mode==0)return 0;
    if(mode==2){if(!load(a)){cout<<"SAVE INVALID OR MISSING"<<endl;return 2;}}
    else{cout<<"Map seed (1-999): ";int seed;cin>>seed;if(seed<1 || seed>999)return 1;
         a[0]=seed;a[1]=1;a[3]=20;floorMap(a);}
    int msg=0;
    while(true){
        render(a);
        if(msg==1)cout<<"SAVED";if(msg==2)cout<<"SAVE FAILED";if(msg==3)cout<<"Locked: find the rune";
        if(msg==4)cout<<"Blocked";if(msg==5)cout<<"Victory in combat";if(msg==6)cout<<"Trap: -3 HP";
        if(msg==7)cout<<"No blade";if(msg==8)cout<<"Cannot heal";
        cout<<endl<<"Command: ";char k;cin>>k;k=tolower(k);msg=0;
        if(k=='q')return 0;
        if(k=='k'){if(save(a))msg=1;else msg=2;continue;}
        if(k=='e'){if(a[5])a[6]=!a[6];else msg=7;continue;}
        if(k=='h'){if(a[4]>0 && a[3]<20){a[4]--;a[3]+=12;if(a[3]>20)a[3]=20;}else msg=8;continue;}
        int pos=a[2];if(k=='w')pos-=12;else if(k=='s')pos+=12;else if(k=='a')pos--;else if(k=='d')pos++;else continue;
        int tile=a[pos+10];if(tile==1){msg=4;continue;}
        if(tile==7 && !a[7]){msg=3;continue;}
        a[9]++;
        if(tile==2)a[5]=1;if(tile==3)a[4]++;if(tile==5)a[7]=1;
        if(tile==8){a[3]-=3;msg=6;}
        if(tile==4 || tile==6){
            int enemy=tile==4?5:10;
            int damage=tile==4?3:5;
            while(enemy>0 && a[3]>0){enemy-=a[6]?6:2;if(enemy>0)a[3]-=damage;}
            if(a[3]>0){a[8]++;msg=5;}
        }
        if(a[3]<=0){cout<<"FALLEN  floor "<<a[1]<<endl;return 0;}
        if(tile==7){if(a[1]==3){cout<<"VAULT CLEARED  HP "<<a[3]<<"  KILLS "<<a[8]<<endl;return 0;}
            a[1]++;floorMap(a);continue;}
        a[pos+10]=0;a[2]=pos;
    }
}
