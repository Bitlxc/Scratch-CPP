#include <iostream>
#include "types97.h"
int main(){
 std::cout<<mapLevel(Left::Level::HIGH)<<std::endl;
 std::cout<<mapLevel(Right::Level::Type::HIGH)<<std::endl;
 std::cout<<forward(Left::Level::LAST)<<std::endl;
 std::cout<<paint(Color::Palette::Code::GREEN)<<std::endl;
 return 0;
}
