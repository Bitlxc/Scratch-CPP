#pragma once
struct Item { string name; int attack; int uses; };
int health(int stage){if(stage==1)return 10;if(stage==2)return 16;return 24;}
int power(int stage){return stage*2+2;}
void foe(int stage){
    if(stage==1)cout<<"Dust wolf";
    else if(stage==2)cout<<"Ash rider";
    else cout<<"Iron giant";
}
