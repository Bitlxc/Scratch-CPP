#include <iostream>

template<class T>
void swapValues(T& a, T& b) {
    T temp = a;
    a = b;
    b = temp;
}

template<typename T>
T addTo(T& target, T amount) {
    target += amount;
    return target;
}

int main() {
    int x = 3, y = 7;
    swapValues(x, y);
    std::cout << x << " " << y << std::endl;
    swapValues<int>(x, y);
    std::cout << x << " " << y << std::endl;
    double a = 1.25, b = 2.5;
    swapValues<double>(a, b);
    std::cout << a << " " << b << std::endl;
    std::cout << addTo<double>(a, 1) << std::endl;
    return 0;
}
