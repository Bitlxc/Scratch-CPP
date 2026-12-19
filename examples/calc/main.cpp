#include <windows.h>

LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    if(event==WM_COMMAND){
        int op=key&65535;
        if(op==14){
            SetDlgItemTextA(hwnd,1,"");
            SetDlgItemTextA(hwnd,2,"");
            SetDlgItemTextA(hwnd,20,"Choose an operation");
            return 0;
        }
        if(op>=10 && op<=13){
            int okA=0,okB=0;
            int a=GetDlgItemInt(hwnd,1,&okA,TRUE);
            int b=GetDlgItemInt(hwnd,2,&okB,TRUE);
            if(!okA || !okB || a< -9999 || a>9999 || b< -9999 || b>9999){
                SetDlgItemTextA(hwnd,20,"Enter -9999 to 9999");return 0;
            }
            if(op==13 && b==0){SetDlgItemTextA(hwnd,20,"Cannot divide by zero");return 0;}
            int value=0;
            if(op==10)value=a+b;
            if(op==11)value=a-b;
            if(op==12)value=a*b;
            if(op==13)value=a/b;
            SetDlgItemInt(hwnd,20,value,TRUE);
        }
        return 0;
    }
    if(event==WM_DESTROY){PostQuitMessage(0);return 0;}
    return DefWindowProcA(hwnd,event,key,data);
}

int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchCalc22";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchCalc22","Integer calculator",WS_OVERLAPPEDWINDOW,120,120,720,422,NULL,NULL,app,NULL);
    if(!win)return 11;
    CreateWindowExA(0,"STATIC","First number",WS_CHILD | WS_VISIBLE,30,18,300,38,win,(HMENU)31,app,NULL);
    CreateWindowExA(0,"STATIC","Second number",WS_CHILD | WS_VISIBLE,370,18,300,38,win,(HMENU)32,app,NULL);
    CreateWindowExA(0,"EDIT","24",WS_CHILD | WS_VISIBLE | WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL,30,62,300,62,win,(HMENU)1,app,NULL);
    CreateWindowExA(0,"EDIT","6",WS_CHILD | WS_VISIBLE | WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL,370,62,300,62,win,(HMENU)2,app,NULL);
    CreateWindowExA(0,"BUTTON","+",WS_CHILD | WS_VISIBLE,30,156,120,64,win,(HMENU)10,app,NULL);
    CreateWindowExA(0,"BUTTON","-",WS_CHILD | WS_VISIBLE,160,156,120,64,win,(HMENU)11,app,NULL);
    CreateWindowExA(0,"BUTTON","*",WS_CHILD | WS_VISIBLE,290,156,120,64,win,(HMENU)12,app,NULL);
    CreateWindowExA(0,"BUTTON","/",WS_CHILD | WS_VISIBLE,420,156,120,64,win,(HMENU)13,app,NULL);
    CreateWindowExA(0,"BUTTON","Clear",WS_CHILD | WS_VISIBLE,550,156,120,64,win,(HMENU)14,app,NULL);
    CreateWindowExA(0,"STATIC","Result",WS_CHILD | WS_VISIBLE,30,254,150,48,win,(HMENU)33,app,NULL);
    CreateWindowExA(0,"STATIC","Choose an operation",WS_CHILD | WS_VISIBLE,190,254,480,48,win,(HMENU)20,app,NULL);
    ShowWindow(win,SW_SHOW);
    UpdateWindow(win);
    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
