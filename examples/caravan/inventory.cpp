#include <iostream>
#include <vector>
#include <string>
#include <utility>
using namespace std;
struct Item {string name;int durability;int price;};
int main(){
 vector<Item> bag;
 for(int i=0;i<128;i++)bag.push_back({"Bronze",i,3*i});
 bag.push_back(bag[3]);bag.back().name[0]='X';bag[3].durability+=10;
 vector<Item> copy=bag;copy[0].name="Ash";copy[0].price=7;copy.pop_back();copy.reserve(500);
 vector<Item> moved=std::move(copy);copy.push_back({"Reused",7,9});
 cout<<bag.size()<<":"<<bag[3].durability<<":"<<bag.back().name<<":"<<bag.front().name<<endl;
 cout<<moved.size()<<":"<<moved.front().name<<":"<<moved[0].price<<":"<<moved.back().price<<":"<<copy[0].name<<endl;
 moved=moved;bag=std::move(moved);copy.clear();
 cout<<bag.front().name<<":"<<bag.size()<<":"<<copy.empty()<<endl;
 for(int i=0;i<25;i++){
  vector<Item> temp=bag;
  temp[0].name[0]='Z';
  if(i==24)break;
  if(i%2==0)continue;
  temp.clear();
 }
 if(bag.front().name!="Ash")return 7;
 return 0;
}
