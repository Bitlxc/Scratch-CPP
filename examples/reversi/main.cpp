#include "Corrected.cpp"
using namespace std;
int bestMove(const Board& b, Color p) {
    int best=-99999, answer=-1;
    for(int i=0;i<64;i++) {
        int r=i/8,c=i%8;
        if(!b.isValidMove(r,c,p)) continue;
        Board probe;
        probe.deserialize(b.serialize());
        probe.makeMove(r,c,p);
        probe.switchPlayer();
        int mobility=0;
        for(int j=0;j<64;j++) if(probe.isValidMove(j/8,j%8,probe.getCurrentPlayer())) mobility++;
        int score=probe.getBlackCount()-probe.getWhiteCount();
        if(p==Color::WHITE) score=-score;
        score-=mobility*4;
        if((r==0 || r==7) && (c==0 || c==7)) score+=200;
        if((r==1 || r==6) && (c==1 || c==6)) score-=60;
        if(score>best){best=score;answer=i;}
    }
    return answer;
}
int main(){
    Board b;
    cout<<"REVERSI   1: vs CPU   2: two players   3: watch CPU   0: exit"<<endl;
    int mode;cin>>mode;
    if(mode<1 || mode>3)return 0;
    cout<<"Black starts. Enter a column and row (e.g. e3). u = undo, q = quit."<<endl;
    Board saved;
    bool undo=false;
    while(!b.isGameOver()){
        b.display();
        Color p=b.getCurrentPlayer();
        if(!b.hasValidMoves(p)){cout<<"PASS"<<endl;b.switchPlayer();continue;}
        int r,c;
        if(mode==3 || (mode==1 && p==Color::WHITE)){
            int move=bestMove(b,p);r=move/8;c=move%8;
            cout<<"CPU "<<static_cast<char>('a'+c)<<r+1<<endl;
        }else{
            cout<<"Move: ";char x;cin>>x;
            if(x=='q')return 0;
            if(x=='u'){
                if(undo){b.deserialize(saved.serialize());undo=false;cout<<"RESTORED"<<endl;}
                else cout<<"No undo"<<endl;
                continue;
            }
            char y;cin>>y;r=y-'1';c=tolower(x)-'a';
            if(!b.isValidMove(r,c,p)){cout<<"Illegal move"<<endl;continue;}
            saved.deserialize(b.serialize());undo=true;
        }
        b.makeMove(r,c,p);b.switchPlayer();
    }
    b.display();cout<<"RESULT "<<static_cast<char>(b.getWinner())<<endl;return 0;
}
