// Window scoring and negamax adapted from the MIT upstream implementation.
#include "board.cpp"
int evaluate(int b[N][N], int p) {
    int value=0, dy[4]={0,1,1,1}, dx[4]={1,0,1,-1};
    int us[4]={0,1,10,50}, them[4]={0,1,10,60};
    for(int y=0;y<N;y++) {
        for(int x=0;x<N;x++) {
            value+=b[y][x]*p*(N/2-std::abs(2*x-(N-1))/2);
            for(int d=0;d<4;d++) {
                const int last=x+3*dx[d];
                if(last<0 || last>=N || y+3*dy[d]>=N) continue;
                int a=0, z=0;
                for(int i=0;i<4;i++) {
                    int stone=b[y+i*dy[d]][x+i*dx[d]];
                    if(stone==p) a++;
                    if(stone==-p) z++;
                }
                if(a==0) value-=them[z];
                else if(z==0) value+=us[a];
            }
        }
    }
    return value;
}
int search(int b[N][N], int h[N], int p, int remaining, int alpha, int beta, int ply, int filled) {
    if(filled==N*N) return 0;
    if(remaining==0) return evaluate(b,p);
    int order[N]={3,4,2,5,1,6,0,7};
    int best=-WIN-1, column=-1;
    for(int i=0;i<N;i++) {
        int c=order[i];
        if(h[c]==N) continue;
        int y=place(b,h,c,p);
        int score=won(b,y,c) ? WIN-ply : -search(b,h,-p,remaining-1,-beta,-alpha,ply+1,filled+1);
        undo(b,h,c);
        if(score>best) { best=score; column=c; }
        alpha=std::max(alpha,score);
        if(alpha>=beta) break;
    }
    if(ply==0) return column;
    return best;
}
