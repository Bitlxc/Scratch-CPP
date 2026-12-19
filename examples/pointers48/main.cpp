#include <iostream>
using namespace std;
int readAt(int* p,int n){return *(p+n);}
int change(int& r){r+=7;return r;}
int relay(int& r){return change(r);}
int redirect(int** target,int* src){*target=src+1;return **target;}
int main(){
    int data[5]={11,22,33,44,55};
    int* p=data;
    cout<<*p<<endl;
    cout<<readAt(data,3)<<endl;
    int* q=&data[3];
    cout<<q-p<<endl;
    cout<<p-q<<endl;
    cout<<q[-2]<<endl;
    cout<<*(2+p)<<endl;
    *(q-1)=80;cout<<data[2]<<endl;
    p+=3;cout<<*p<<endl;
    --p;cout<<*p<<endl;
    p++;cout<<*p<<endl;
    p-=2;cout<<*p<<endl;
    int& alias=data[1];relay(alias);cout<<data[1]<<endl;
    int& second=alias;second+=1;cout<<*p<<endl;
    change(q[-1]);cout<<data[2]<<endl;
    int** pp=&p;cout<<**pp<<endl;
    redirect(pp,data+2);cout<<*p<<endl;
    **pp=41;cout<<data[3]<<endl;
    int* heap=new int[3];heap[2]=91;p=heap+2;cout<<*p<<endl;
    p[-1]=73;cout<<heap[1]<<endl;
    cout<<readAt(p,-1)<<endl;
    delete[] heap;
    return 0;
}
