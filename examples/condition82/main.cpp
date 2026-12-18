#include <iostream>
#define VERSION 3
#define ENABLE_FEATURE 1
#define AT_LEAST(n) (VERSION >= (n))
#if defined(ENABLE_FEATURE) && ENABLE_FEATURE && AT_LEAST(3)
#define MODE 30
#elif VERSION >= 2
#define MODE 20
#else
#define MODE 10
#endif
int main() {
    std::cout << MODE << std::endl;
#if !defined(LEGACY) && (MODE / 10 == VERSION)
    std::cout << MODE + 1 << std::endl;
#endif
    return 0;
}
