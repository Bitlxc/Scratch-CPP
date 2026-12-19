// Read UTF-8 CSV from stdin. Emit one JSON array per complete logical record.
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int hexDigit(int n){if(n<10)return 48+n;return 87+n;}
int emitByte(int value){
    int c=value&255;
    if(c==34 || c==92)cout.put(char(92));
    if(c<32){
        cout.put(char(92));cout<<"u00";
        cout.put(char(hexDigit(c/16)));cout.put(char(hexDigit(c%16)));
    }else cout.put(char(c));
    return 0;
}
int main(){
    string row;
    vector<int> ends;
    // 0: field start, 1: plain, 2: quoted, 3: closing or doubled quote.
    int state=0,pending=0,cr=0;
    char ch;
    while(true){
        int c=-1;
        if(std::cin.get(ch))c=int(ch)&255;
        if(cr){cr=0;if(c==10)continue;}
        if(c==13){cr=1;c=10;}
        if(c==-1 && !pending)break;
        pending=1;
        if(state==2){
            if(c==-1)return 2;
            if(c==34)state=3;else row.push_back(char(c));
        }else if(c==34){
            // A quote inside a plain field is literal (e.g. geographic coordinates).
            if(state==1)row.push_back(char(34));
            else{if(state==3)row.push_back(char(34));state=2;}
        }else if(c==44 || c==10 || c==-1){
            ends.push_back(row.size());state=0;
            if(c!=44){
                cout.put(char(91));int offset=0;
                for(int i=0;i<ends.size();++i){
                    if(i>0)cout.put(char(44));
                    cout.put(char(34));
                    while(offset<ends[i]){emitByte(row[offset]);++offset;}
                    cout.put(char(34));
                }
                cout.put(char(93));cout.put(char(10));
                row.clear();ends.clear();pending=0;
                if(c==-1)break;
            }
        }else{
            if(state==3)return 4;
            row.push_back(char(c));state=1;
        }
    }
    return 0;
}
