// JsonPress: validate a UTF-8 document, then compact it without rewriting tokens.
#include <iostream>
#include <vector>
using namespace std;

bool space(int c){return c==32 || c==9 || c==10 || c==13;}
bool digit(int c){return c>=48 && c<=57;}
int skip(int a[],int i){while(space(a[i]))++i;return i;}
int hex4(int a[],int i){
    int value=0;
    for(int k=0;k<4;++k){
        int c=a[i+k];int v=0;
        if(digit(c))v=c-48;
        else if(c>=65 && c<=70)v=c-55;
        else if(c>=97 && c<=102)v=c-87;
        else return -1;
        value=value*16+v;
    }
    return value;
}
// Success returns the first unconsumed offset; failure is -(offset+1).
int quoted(int a[],int i){
    ++i;
    while(a[i]!=34){
        int c=a[i];if(c<32)return -i-1;
        if(c==92){
            ++i;c=a[i];
            if(c==117){
                int v=hex4(a,i+1);if(v<0 || (v>=56320 && v<=57343))return -i-1;
                i+=4;
                if(v>=55296 && v<56320){
                    if(a[i+1]!=92 || a[i+2]!=117)return -i-2;
                    int low=hex4(a,i+3);if(low<56320 || low>57343)return -i-2;
                    i+=6;
                }
            }else if(c!=34 && c!=92 && c!=47 && c!=98 && c!=102 && c!=110 && c!=114 && c!=116)return -i-1;
        }else if(c>=128){
            if(c<194 || c>244)return -i-1;
            int n=1;if(c>=224)n=2;if(c>=240)n=3;
            int b=a[i+1];
            if((c==224 && b<160) || (c==237 && b>159) || (c==240 && b<144) || (c==244 && b>143))return -i-1;
            for(int j=0;j<n;++j){++i;if(a[i]<128 || a[i]>191)return -i-1;}
        }
        ++i;
    }
    return i+1;
}
int number(int a[],int i){
    if(a[i]==45)++i;
    if(!digit(a[i]))return -i-1;
    if(a[i]==48)++i;else while(digit(a[i]))++i;
    if(a[i]==46){++i;if(!digit(a[i]))return -i-1;while(digit(a[i]))++i;}
    if(a[i]==69 || a[i]==101){
        ++i;if(a[i]==43 || a[i]==45)++i;
        if(!digit(a[i]))return -i-1;while(digit(a[i]))++i;
    }
    return i;
}
int parse(int a[],int i,int depth){
    i=skip(a,i);int c=a[i];
    if(c==34)return quoted(a,i);
    if(c==45 || digit(c))return number(a,i);
    if(c==116 && a[i+1]==114 && a[i+2]==117 && a[i+3]==101)return i+4;
    if(c==110 && a[i+1]==117 && a[i+2]==108 && a[i+3]==108)return i+4;
    if(c==102 && a[i+1]==97 && a[i+2]==108 && a[i+3]==115 && a[i+4]==101)return i+5;
    if(c!=91 && c!=123)return -i-1;
    if(depth>=128)return -i-1;
    int close=c+2;i=skip(a,i+1);if(a[i]==close)return i+1;
    while(true){
        if(c==123){
            if(a[i]!=34)return -i-1;i=quoted(a,i);if(i<0)return i;
            i=skip(a,i);if(a[i]!=58)return -i-1;++i;
        }
        i=parse(a,i,depth+1);if(i<0)return i;
        i=skip(a,i);if(a[i]==close)return i+1;
        if(a[i]!=44)return -i-1;i=skip(a,i+1);
    }
}
int main(){
    vector<int> input;char ch;
    // Avoid doubling the final buffer beyond the guest's single allocation limit.
    while(cin.get(ch)){
        if(input.size()>=255000){cout<<"LIMIT 255000"<<endl;return 3;}
        if(input.size()==120000)input.reserve(255008);
        input.push_back(int(ch)&255);
    }
    int size=input.size();for(int k=0;k<8;++k)input.push_back(-1);
    int end=parse(input.data(),0,0);
    if(end>=0)end=skip(input.data(),end);
    if(end!=size){
        int pos=end;if(end<0)pos=-end-1;
        int line=1,col=1;
        for(int i=0;i<pos;++i){if(input[i]==10){++line;col=1;}else ++col;}
        cout<<"INVALID "<<line<<":"<<col<<endl;return 2;
    }
    int inside=0,escape=0;
    for(int i=0;i<size;++i){
        int c=input[i];if(!inside && space(c))continue;
        cout.put(char(c));
        if(escape)escape=0;else if(c==92)escape=1;else if(c==34)inside=1-inside;
    }
    cout<<endl;return 0;
}
