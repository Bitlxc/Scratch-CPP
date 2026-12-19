#include <iostream>
#include <string>
using namespace std;
struct Item {string name; int wear, price;};
int repair(Item x){ x.name[0]='X'; x.wear+=5; return x.wear; }
int main(){
 Item bag[3]={{"Bronze",20,8},{"Silver",45,19},{"Jade",11,25}};
 int i=1;
 Item gear=bag[i];gear.name[0]='G';gear.wear-=10;
 bag[0]=gear;bag[0].name="Flint";bag[0].wear++;
 cout<<bag[i].name<<":"<<bag[i].wear<<","<<gear.name<<":"<<gear.wear<<","<<bag[0].name<<":"<<bag[0].wear<<endl;
 cout<<repair(gear)<<":"<<gear.name<<":"<<gear.wear<<endl;
 return 0;
}
