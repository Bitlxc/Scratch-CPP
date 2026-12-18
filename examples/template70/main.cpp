#include <iostream>

template<typename T, typename U>
T convertAndAdd(const T& a, const U& b) {
    return a + static_cast<T>(b);
}

int main() {
    int x = 7;
    double y = 2.75;
    std::cout << convertAndAdd(x, y) << std::endl;
    std::cout << convertAndAdd(y, x) << std::endl;
    std::cout << convertAndAdd<int, double>(x, y) << std::endl;
    std::cout << convertAndAdd<double>(1.25, 3) << std::endl;
    return 0;
}
