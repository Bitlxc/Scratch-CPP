#include <iostream>
using namespace std;
double widen(double v){return v*4.0;}
int narrow(int v){return v;}
int flag(bool v){if(v)return 1;return 0;}
int truncRet(double v){return v;}
double widenRet(int v){return v;}
int mixed(double a,int b,bool c){int q=a*8.0;return q+b*3+c;}
int main(){
    cout<<widen(3)<<endl;
    cout<<widen(0-2)<<endl;
    cout<<narrow(7.75)<<endl;
    cout<<narrow(0.0-4.75)<<endl;
    cout<<flag(0.5)<<endl;
    cout<<flag(0.0)<<endl;
    cout<<truncRet(8.875)<<endl;
    cout<<truncRet(0.0-3.75)<<endl;
    cout<<widenRet(9)<<endl;
    cout<<mixed(2,3.75,0.5)<<endl;
    cout<<mixed(widen(2),truncRet(4.875),flag(0.5))<<endl;
    int i=3;i+=0.75;cout<<i<<endl;
    int j=5;j-=1.75;cout<<j<<endl;
    int k=7;k*=0.5;cout<<k<<endl;
    int p=1;double a=p?3:2.5;cout<<a<<endl;
    double b=p?1.5:2;cout<<b<<endl;
    double d=0?7:1.25;cout<<d<<endl;
    int side=0;double r=p?side++:4.0;cout<<side<<endl;
    return 0;
}
