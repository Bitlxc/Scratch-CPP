#include <iostream>
#include <vector>
#include <string>
using namespace std;
class Guard {
 int id;
public:
 Guard(int n){id=n;}
 ~Guard(){cout<<id;}
};
int nested(){Guard outer(1); string a="start"; { Guard inner(2);vector<int> xs;xs.push_back(73);return xs[0]; }}
int main(){
 string s(4096,'a');s+=s;s+="END";string copy=s;copy[0]='b';
 cout<<s.size()<<":"<<s[0]<<copy[0]<<s[8194]<<endl;
 vector<int> filled(1300,-9);if(filled[0]!=-9 || filled[1299]!=-9)return 9;
 vector<int> data;for(int i=0;i<2048;i++){data.push_back(i*3);}
 vector<int> other=data;other[2]=123;other.pop_back();other.reserve(5000);
 cout<<data.size()<<":"<<data[2]<<":"<<other.size()<<":"<<other[2]<<":"<<other[2046]<<endl;
 vector<char> chars;chars.push_back('X');chars.push_back('Y');chars.pop_back();cout<<chars[0]<<endl;
 for(int i=0;i<300;i++){
    string tmp(400,'x');vector<int> v;v.push_back(i);
    if(i==299)break;
    if(i%2==0)continue;
    tmp+='!';if(tmp.size()!=401)return 8;
 }
 cout<<nested()<<endl;
 return 0;
}
