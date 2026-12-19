// Cloud Tiles: a 14 x 7 level editor and platform playground.
#include <windows.h>
#include <iostream>
#include <string>
#include <cstdio>

int checksum(int a[][14]){
    int sum=29;
    for(int i=0;i<98;++i)sum=(sum*131+a[i/14][i%14]*(i+1))%1000003;
    return sum;
}
int saveGrid(int cells[][14],int slot){
    int header[4]={290714,1,98,checksum(cells)};
    int ok=0;
    if(slot==0){
        FILE* f=fopen("cloudA.sav","wb");if(!f)return 0;
        ok=fwrite(header,4,4,f)==4 && fwrite(cells,4,98,f)==98;
        if(fclose(f)!=0)return 0;
    }else{
        FILE* f=fopen("cloudB.sav","wb");if(!f)return 0;
        ok=fwrite(header,4,4,f)==4 && fwrite(cells,4,98,f)==98;
        if(fclose(f)!=0)return 0;
    }
    return ok;
}
int loadGrid(int cells[][14],int slot){
    int buf[103]={};int count=0;
    if(slot==0){
        FILE* f=fopen("cloudA.sav","rb");if(!f)return 0;
        count=fread(buf,1,412,f);fclose(f);
    }else{
        FILE* f=fopen("cloudB.sav","rb");if(!f)return 0;
        count=fread(buf,1,412,f);fclose(f);
    }
    if(count!=408 || buf[0]!=290714 || buf[1]!=1 || buf[2]!=98)return -1;
    int copy[7][14];int spawns=0,goals=0;
    for(int i=0;i<98;++i){
        int t=buf[i+4];if(t<0 || t>4)return -1;
        if(t==3)++spawns;if(t==4)++goals;copy[i/14][i%14]=t;
    }
    if(spawns>1 || goals>1 || checksum(copy)!=buf[3])return -1;
    for(int i=0;i<98;++i)cells[i/14][i%14]=copy[i/14][i%14];
    return 1;
}
LRESULT CALLBACK WndProc(HWND hwnd,UINT event,WPARAM key,LPARAM data){
    static int grid[7][14];
    static int history[32][4];
    // tool, cursor, history size, slot, state, notice, x, feet, vy, grounded, left, right, jump
    static int s[14];
    if(event==WM_CREATE){
        s[0]=1;
        for(int i=0;i<14;++i)grid[6][i]=1;
        grid[5][1]=3;grid[5][12]=4;grid[5][8]=2;
        grid[4][4]=1;grid[4][5]=1;grid[3][10]=1;grid[3][11]=1;
        return 0;
    }
    if(event==WM_KILLFOCUS){s[10]=0;s[11]=0;s[12]=0;return 0;}
    int cmd=-1;
    if(event==WM_KEYDOWN || event==WM_KEYUP){
        int down=event==WM_KEYDOWN;
        if(key==65 || key==VK_LEFT)s[10]=down;
        if(key==68 || key==VK_RIGHT)s[11]=down;
        if(down && key==VK_SPACE)s[12]=1;
        if(down && key==69){KillTimer(hwnd,1);s[4]=0;s[5]=0;SetWindowTextA(hwnd,"Cloud Tiles");InvalidateRect(hwnd,NULL,FALSE);}
        if(down && key==VK_ESCAPE){DestroyWindow(hwnd);return 0;}
        if(down && key==82)cmd=5;
    }
    if(event==WM_LBUTTONDOWN){
        int x=data&65535,y=(data>>16)&65535;
        if(s[4]!=0){KillTimer(hwnd,1);s[4]=0;s[5]=0;SetWindowTextA(hwnd,"Cloud Tiles");}
        else if(x>=20 && x<720 && y>=58 && y<408){
            int c=(x-20)/50,r=(y-58)/50;
            int before=grid[r][c],after=s[0],other=-1;
            if(before!=after){
                if(after>=3){
                    for(int i=0;i<98;++i){if(grid[i/14][i%14]==after){other=i;grid[i/14][i%14]=0;}}
                }
                if(s[1]==32){
                    for(int k=1;k<32;++k){for(int j=0;j<4;++j)history[k-1][j]=history[k][j];}
                    s[1]=31;
                }
                int h=s[1];history[h][0]=r*14+c;history[h][1]=before;history[h][2]=after;history[h][3]=other;
                s[1]+=1;s[2]=s[1];grid[r][c]=after;s[5]=1;
            }
        }else if(x>=744 && x<940 && y>=58 && y<358)s[0]=1+((y-58)/60);
        else if(y>=420 && y<468 && x>=20 && x<944)cmd=(x-20)/154;
        if(s[0]==5)s[0]=0;
        InvalidateRect(hwnd,NULL,FALSE);
    }
    if(cmd>=0){
        if((cmd==0 && s[1]>0) || (cmd==1 && s[1]<s[2])){
            if(cmd==0)s[1]-=1;
            int h=s[1],pos=history[h][0],other=history[h][3];
            grid[pos/14][pos%14]=history[h][1+cmd];
            if(other>=0)grid[other/14][other%14]=cmd==0?history[h][2]:0;
            if(cmd==1)s[1]+=1;
            s[5]=1;
        }
        if(cmd==2){s[3]=1-s[3];s[5]=0;}
        if(cmd==3)s[5]=saveGrid(grid,s[3])?2:3;
        if(cmd==4){int ok=loadGrid(grid,s[3]);if(ok==1){s[1]=0;s[2]=0;s[5]=4;}else s[5]=ok==0?5:6;}
        if(cmd==5){
            int start=-1,goal=-1;
            for(int i=0;i<98;++i){if(grid[i/14][i%14]==3)start=i;if(grid[i/14][i%14]==4)goal=i;}
            if(start<0 || goal<0)s[5]=7;
            else{
                s[6]=start%14*50+25;s[7]=start/14*50+50;
                s[8]=0;s[9]=0;s[10]=0;s[11]=0;s[12]=0;s[4]=1;s[5]=0;
                SetWindowTextA(hwnd,"Cloud Tiles - Play");SetTimer(hwnd,1,48,NULL);
            }
        }
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_TIMER && key==1 && s[4]==1){
        int old=s[7];int nx=s[6]+(s[11]-s[10])*8;
        if(nx>=14 && nx<686)s[6]=nx;
        if(s[12] && s[9])s[8]=-23;
        s[12]=0;s[8]+=3;s[7]+=s[8];s[9]=0;
        int col=s[6]/50;
        for(int r=0;r<7;++r){
            int top=r*50;
            if(grid[r][col]==1 && old<=top && s[7]>=top && s[8]>=0){s[7]=top;s[8]=0;s[9]=1;}
        }
        if(s[7]>374)s[4]=3;
        int row=(s[7]-16)/50;
        if(row>=0 && row<7){if(grid[row][col]==2)s[4]=3;if(grid[row][col]==4)s[4]=2;}
        if(s[4]!=1){
            KillTimer(hwnd,1);
            if(s[4]==2)SetWindowTextA(hwnd,"Cloud Tiles - Clear");else SetWindowTextA(hwnd,"Cloud Tiles - Retry");
            std::cout<<"END "<<s[4]<<" "<<col<<" "<<row<<std::endl;
        }
        InvalidateRect(hwnd,NULL,FALSE);return 0;
    }
    if(event==WM_PAINT){
        PAINTSTRUCT ps={};HDC screen=BeginPaint(hwnd,&ps);HDC dc=CreateCompatibleDC(screen);
        HBITMAP frame=CreateCompatibleBitmap(screen,960,480);HGDIOBJ prev=SelectObject(dc,frame);
        HPEN line=CreatePen(PS_SOLID,1,14864066);HGDIOBJ oldPen=SelectObject(dc,line);
        HBRUSH blue=CreateSolidBrush(14182948);HBRUSH red=CreateSolidBrush(6970606);
        HBRUSH gold=CreateSolidBrush(4966143);HBRUSH mint=CreateSolidBrush(12046960);
        HBRUSH sky=CreateSolidBrush(16774119);HGDIOBJ paper=SelectObject(dc,sky);
        Rectangle(dc,5,5,955,475);
        TextOutA(dc,24,16,"CLOUD TILES / 14 x 7",20);
        if(s[4]==0){
            if(s[5]==0)TextOutA(dc,410,16,"Click to build",14);
            if(s[5]==1)TextOutA(dc,410,16,"Edited",6);
            if(s[5]==2)TextOutA(dc,410,16,"Saved",5);
            if(s[5]==3)TextOutA(dc,410,16,"Write failed",12);
            if(s[5]==4)TextOutA(dc,410,16,"Loaded",6);
            if(s[5]==5)TextOutA(dc,410,16,"Empty slot",10);
            if(s[5]==6)TextOutA(dc,410,16,"Invalid map",11);
            if(s[5]==7)TextOutA(dc,410,16,"Need start + goal",17);
        }else{TextOutA(dc,410,16,"A/D Move   Space Jump   E Edit",30);}
        for(int r=0;r<7;++r){
            for(int c=0;c<14;++c){
                int x=20+c*50,y=58+r*50,t=grid[r][c];
                if(s[4]==0){SelectObject(dc,paper);Rectangle(dc,x,y,x+50,y+50);}
                if(t==1){SelectObject(dc,blue);Rectangle(dc,x+1,y+1,x+49,y+49);SelectObject(dc,mint);Rectangle(dc,x+1,y+1,x+49,y+12);}
                if(t==2){SelectObject(dc,red);Ellipse(dc,x+5,y+10,x+45,y+48);SelectObject(dc,paper);Ellipse(dc,x+12,y+22,x+19,y+31);Ellipse(dc,x+30,y+22,x+37,y+31);}
                if(t==3 && s[4]==0){SelectObject(dc,mint);Ellipse(dc,x+6,y+6,x+44,y+44);SelectObject(dc,blue);Rectangle(dc,x+18,y+16,x+32,y+34);}
                if(t==4){SelectObject(dc,blue);Rectangle(dc,x+9,y+5,x+14,y+48);SelectObject(dc,gold);Rectangle(dc,x+14,y+6,x+44,y+29);}
            }
        }
        if(s[4]==0){
            for(int i=0;i<5;++i){
                int y=58+i*60;
                if(s[0]==(i+1)%5)SelectObject(dc,mint);else SelectObject(dc,paper);
                Rectangle(dc,744,y,940,y+54);
                if(i==0)TextOutA(dc,799,y+12,"Tile",4);
                if(i==1)TextOutA(dc,799,y+12,"Enemy",5);
                if(i==2)TextOutA(dc,799,y+12,"Start",5);
                if(i==3)TextOutA(dc,799,y+12,"Goal",4);
                if(i==4)TextOutA(dc,799,y+12,"Erase",5);
            }
            TextOutA(dc,750,365,"Steps",5);
            TextOutA(dc,854,365,std::to_string(s[1]).c_str(),s[1]<10?1:2);
            for(int i=0;i<6;++i){
                int x=20+i*154;
                if(i==5)SelectObject(dc,mint);else SelectObject(dc,paper);
                Rectangle(dc,x,420,x+146,468);
                if(i==0)TextOutA(dc,x+38,429,"Undo",4);
                if(i==1)TextOutA(dc,x+38,429,"Redo",4);
                if(i==2){if(s[3])TextOutA(dc,x+24,429,"Slot B",6);else TextOutA(dc,x+24,429,"Slot A",6);}
                if(i==3)TextOutA(dc,x+38,429,"Save",4);
                if(i==4)TextOutA(dc,x+38,429,"Load",4);
                if(i==5)TextOutA(dc,x+38,429,"Play",4);
            }
        }else{
            int x=s[6]+20,y=s[7]+58;
            if(y>=40 && y<=430){SelectObject(dc,blue);Rectangle(dc,x-14,y-32,x+14,y);SelectObject(dc,mint);Rectangle(dc,x-11,y-26,x+11,y-16);}
            if(s[4]==2)TextOutA(dc,260,428,"CLEAR  /  E to edit",19);
            else if(s[4]==3)TextOutA(dc,260,428,"RETRY  /  R to play",19);
            else TextOutA(dc,230,428,"Reach the yellow flag",21);
        }
        BitBlt(screen,0,0,960,480,dc,0,0,SRCCOPY);
        SelectObject(dc,paper);SelectObject(dc,oldPen);SelectObject(dc,prev);
        DeleteObject(frame);DeleteObject(line);DeleteObject(sky);DeleteObject(mint);DeleteObject(blue);DeleteObject(red);DeleteObject(gold);DeleteDC(dc);EndPaint(hwnd,&ps);return 0;
    }
    if(event==WM_DESTROY){KillTimer(hwnd,1);PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}
int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchTiles29";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchTiles29","Cloud Tiles",WS_OVERLAPPEDWINDOW,120,120,1000,560,NULL,NULL,app,NULL);
    if(!win)return 11;
    ShowWindow(win,SW_SHOW);
    InvalidateRect(win,NULL,FALSE);UpdateWindow(win);

    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
