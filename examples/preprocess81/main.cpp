#include <iostream>
#include "math81.hpp"
#include "math81.hpp"
#define COUNT 4
#define DEBUG
int main() {
    int values[COUNT];
    int total = 0;
    for (int i = 0; i < COUNT; ++i) {
        values[i] = SQUARE(PLUS(i, 1));
        total += values[i];
    }
#ifdef DEBUG
    std::cout << total << std::endl;
#else
#include "disabled.h"
#endif
    std::cout << twice(total) << std::endl;
    return 0;
}
