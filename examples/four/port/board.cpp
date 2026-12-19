// 8x8 Four, adapted from flew96/4-in-row. See ../upstream/LICENSE.
constexpr int N = 8;
constexpr int WIN = 1000000;
int place(int b[N][N], int h[N], int c, int p) {
    int r=h[c]; b[r][c]=p; h[c]++; return r;
}
void undo(int b[N][N], int h[N], int c) {
    h[c]--; b[h[c]][c]=0;
}
bool won(int b[N][N], int row, int col) {
    int dy[4]={0,1,1,1}, dx[4]={1,0,1,-1};
    for(int d=0;d<4;d++) {
        int total=1;
        for(int sign=-1;sign<=1;sign+=2) {
            int y=row+dy[d]*sign, x=col+dx[d]*sign;
            while(y>=0 && y<N && x>=0 && x<N && b[y][x]==b[row][col]) {
                ++total; y+=dy[d]*sign; x+=dx[d]*sign;
            }
        }
        if(total>=4) return true;
    }
    return false;
}
void draw(int b[N][N]) {
    cout << "  1 2 3 4 5 6 7 8" << endl;
    for(int r=N-1;r>=0;r--) {
        cout<<"| ";
        for(int c=0;c<N;c++) {
            if(b[r][c]==0) cout<<". ";
            else if(b[r][c]==1) cout<<"X ";
            else cout<<"O ";
        }
        cout<<"|"<<endl;
    }
}
