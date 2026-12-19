#include <windows.h>
#include <iostream>
int main(){
    int choice=MessageBoxA(NULL,"Start the next sector?\nYour current checkpoint will be kept.","Night Shift",MB_YESNOCANCEL | MB_ICONQUESTION);
    if(choice==IDYES){
        MessageBoxA(NULL,"Sector 02 is ready.","Launch",MB_OK | MB_ICONINFORMATION);
        std::cout<<"LAUNCH";
    }else if(choice==IDNO)std::cout<<"STAY";
    else std::cout<<"CANCEL";
    return choice;
}
