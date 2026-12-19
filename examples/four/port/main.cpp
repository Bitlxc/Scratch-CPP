#include <iostream>
#include <algorithm>
using namespace std;
#include "ai.cpp"
int main() {
    int board[N][N]={}, heights[N]={};
    int p=1, moves=0, mode=0;
    cout<<"FOUR  /  8 x 8"<<endl;
    cout<<"1: vs CPU   2: two players   3: watch CPU   0: exit"<<endl;
    cin>>mode;
    if(mode<1 || mode>3) return 0;
    draw(board);
    while(moves<N*N) {
        int c=0;
        if(mode==3 || (mode==1 && p==-1)) {
            c=search(board,heights,p,3,-WIN-1,WIN+1,0,moves);
            cout<<"CPU "<<c+1<<endl;
        } else {
            if(p==1) cout<<"X"; else cout<<"O";
            cout<<" column [1-8], 0 to quit:"<<endl;
            cin>>c;
            if(c==0) return 0;
            c--;
        }
        if(c<0 || c>=N || heights[c]>=N) {cout<<"Invalid column"<<endl; continue;}
        int row=place(board,heights,c,p);
        moves++; draw(board);
        if(won(board,row,c)) {
            if(p==1) cout<<"X wins"<<endl; else cout<<"O wins"<<endl;
            return 0;
        }
        p=-p;
    }
    cout<<"Draw"<<endl;
    return 0;
}
