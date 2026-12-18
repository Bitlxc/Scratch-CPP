#include <iostream>
template<typename T>
T maximum(T a, T b) {
    if (a > b) return a;
    return b;
}
int main() {
    std::cout << maximum(3,7) << std::endl;
    std::cout << maximum(3.14,2.71) << std::endl;
    std::cout << maximum(maximum(-2,5),4) << std::endl;
    return 0;
}
