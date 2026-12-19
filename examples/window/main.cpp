#include <windows.h>
#include <iostream>

LRESULT CALLBACK WndProc(HWND hwnd, UINT event, WPARAM key, LPARAM data){
    if(event==WM_LBUTTONDOWN){
        SetWindowTextA(hwnd,"Signal received - press Esc to close");
        std::cout<<"CLICK"<<std::endl;
        return 0;
    }
    if(event==WM_CLOSE || (event==WM_KEYDOWN && key==VK_ESCAPE)){
        int answer=MessageBoxA(NULL,"Close this window?","Confirm exit",MB_YESNO | MB_ICONQUESTION);
        if(answer==IDYES)DestroyWindow(hwnd);
        else std::cout<<"KEEP"<<std::endl;
        return 0;
    }
    if(event==WM_DESTROY){
        std::cout<<"DESTROY"<<std::endl;
        PostQuitMessage(23);
        return 0;
    }
    return DefWindowProcA(hwnd,event,key,data);
}

int main(){
    HINSTANCE app=GetModuleHandleA(NULL);
    WNDCLASSA wc={};
    wc.lpfnWndProc=WndProc;
    wc.hInstance=app;
    wc.lpszClassName="ScratchSignal21";
    if(!RegisterClassA(&wc))return 10;
    HWND win=CreateWindowExA(0,"ScratchSignal21","Signal - click inside the window",WS_OVERLAPPEDWINDOW,120,120,760,380,NULL,NULL,app,NULL);
    if(!win)return 11;
    ShowWindow(win,SW_SHOW);
    UpdateWindow(win);
    MSG msg={};
    while(GetMessageA(&msg,NULL,0,0)>0){
        TranslateMessage(&msg);
        DispatchMessageA(&msg);
    }
    return msg.wParam;
}
