#include <iostream>
int add(int a,int b){return a+b;}
double add(double a,double b){return a+b;}
void print(const int& value){std::cout<<value<<std::endl;}
int main(){
    print(add(2,3));
    std::cout<<add(1.5,2.5)<<std::endl;
    return 0;
}
