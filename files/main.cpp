#include <iostream>
#define COUNT 5

template<class T>
T square(T x) { return x * x; }

int main() {
    std::cout << "Hello from Scratch C++!" << std::endl;
    for (int i = 1; i <= COUNT; ++i) {
        std::cout << i << " squared = " << square(i) << std::endl;
    }
    std::cout << "Ready." << std::endl;
    return 0;
}
