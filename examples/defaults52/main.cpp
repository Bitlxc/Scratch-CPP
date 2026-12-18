#include <iostream>
int price(int count, int unit=5, int fee=2){return count*unit+fee;}
double price(double count, double unit=1.5){return count*unit;}
int main(){
    std::cout<<price(3)<<std::endl;
    std::cout<<price(3,7)<<std::endl;
    std::cout<<price(3,7,0)<<std::endl;
    std::cout<<price(3.0)<<std::endl;
    return 0;
}
