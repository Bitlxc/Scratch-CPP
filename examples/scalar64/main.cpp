#include <iostream>
#include "math.hpp"
using namespace std;
int main(){
  cout<<"Initial: "<<balance<<" "<<grade<<" "<<active<<endl;
  double result=mix(2,1.5,4,2.5,0.5,6);
  cout<<"Mix: "<<result<<endl;
  double neg=-1.25;
  if(neg < -1.0 && balance >= 10.25)cout<<"compare ok"<<endl;
  cout<<"Balance: "<<balance<<endl;
  cout<<"Nested: "<<twice(twice(1.125))<<endl;
  return 0;
}
