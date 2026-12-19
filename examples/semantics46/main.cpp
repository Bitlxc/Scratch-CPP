#include <iostream>
using namespace std;
bool fromDouble(double v){return v;}
int main(){
    double half=0.5;double one=1.0;double zero=0.0;double neg=0.0-2.0;
    int a=0;if(half)a=1;cout<<a<<endl;
    int b=0;if(neg)b=1;cout<<b<<endl;
    int n=0;while(one && n<3)++n;cout<<n<<endl;
    int f=0;for(int i=0;half && i<2;++i)++f;cout<<f<<endl;
    int d=0;do{++d;}while(neg && d<2);cout<<d<<endl;
    int chosen=half?17:29;cout<<chosen<<endl;
    int inverse=!one;cout<<inverse<<endl;
    int invzero=!zero;cout<<invzero<<endl;
    int hits=0;int r=half && hits++;cout<<hits<<endl;
    int h=0;int q=one || h++;cout<<h<<endl;
    int right=1 && half;cout<<right<<endl;
    int other=0 || neg;cout<<other<<endl;
    bool truth=half;cout<<truth<<endl;
    bool fromInt=17;cout<<fromInt<<endl;
    truth=neg;cout<<truth<<endl;
    cout<<fromDouble(one)<<endl;
    int z=0;int skip=zero && z++;cout<<z<<endl;
    int keep=0;int no=1 || keep++;cout<<keep<<endl;
    return 0;
}
