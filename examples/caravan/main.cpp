// ASH ROAD: rescue a caravan in three encounters. All item state lives in vectors.
#include <iostream>
#include <vector>
#include <string>
#include <utility>
using namespace std;
#include "route.hpp"
int main(){
    vector<Item> bag;
    bag.push_back({"Copper pike",4,3});
    bag.push_back({"Moon axe",8,1});
    vector<Item> checkpoint;
    int hp=18,gold=4,stage=1,enemy=10,slot=0,rewinds=1;
    int oldHP=hp,oldGold=gold,oldSlot=slot;
    checkpoint=bag;
    int event=0;
    while(true){
        system("cls");
        cout<<" ASH ROAD   /   CARAVAN "<<stage<<" OF 3"<<endl;
        cout<<" HP "<<hp<<"    Gold "<<gold<<"    Rewind "<<rewinds<<endl;
        cout<<" -------------------------------------"<<endl;
        cout<<" Foe: ";foe(stage);cout<<"   HP "<<enemy<<"   ATK "<<power(stage)<<endl;
        cout<<" Inventory ("<<bag.size()<<")"<<endl;
        for(int i=0;i<bag.size();i++){
            if(i==slot)cout<<" > ";else cout<<"   ";
            cout<<i+1<<" "<<bag[i].name<<"  ATK "<<bag[i].attack<<"  Uses "<<bag[i].uses<<endl;
        }
        cout<<" A attack   N switch   R repair (2g)"<<endl;
        cout<<" H heal (3g)   B buy spear (4g)   Q quit"<<endl;
        if(event==1)cout<<"Weapon broken. Switch or repair.";
        if(event==2)cout<<"Not enough gold.";
        if(event==3)cout<<"Loot transferred. Checkpoint updated.";
        if(event==4)cout<<"Checkpoint restored.";
        if(event==5)cout<<"Already at full health.";
        if(event==6)cout<<"New spear equipped.";
        cout<<endl<<"Action: ";char key;cin>>key;key=tolower(key);event=0;
        if(key=='q'){cout<<"Camp closed."<<endl;return 0;}
        if(key=='n'){slot=(slot+1)%bag.size();continue;}
        if(key=='b'){
            if(gold<4){event=2;continue;}
            gold-=4;bag.push_back({"Ice spear",7,3});slot=bag.size()-1;event=6;continue;
        }
        if(key=='r'){
            if(gold<2){event=2;continue;}
            gold-=2;bag[slot].uses+=2;continue;
        }
        if(key=='h'){
            if(hp==18){event=5;continue;}
            if(gold<3){event=2;continue;}
            gold-=3;hp+=10;if(hp>18)hp=18;continue;
        }
        if(key!='a')continue;
        if(!bag[slot].uses){event=1;continue;}
        enemy-=bag[slot].attack;bag[slot].uses--;
        if(enemy<=0){
            gold+=4;
            if(stage==3){cout<<"CARAVAN SAFE  HP "<<hp<<"  Gold "<<gold<<endl;return 0;}
            vector<Item> loot;
            if(stage==1)loot.push_back({"Ember bow",8,2});
            else loot.push_back({"Star lance",12,2});
            vector<Item> chest=std::move(loot);
            bag.push_back(chest.front());slot=bag.size()-1;
            stage++;enemy=health(stage);checkpoint=bag;
            oldHP=hp;oldGold=gold;oldSlot=slot;event=3;continue;
        }
        hp-=power(stage);
        if(hp<=0){
            if(!rewinds){cout<<"CARAVAN LOST"<<endl;return 0;}
            cout<<"Rewind? y/n: ";char answer;cin>>answer;
            if(answer!='y'){cout<<"CARAVAN LOST"<<endl;return 0;}
            rewinds--;bag=checkpoint;hp=oldHP;gold=oldGold;slot=oldSlot;enemy=health(stage);event=4;
        }
    }
}
