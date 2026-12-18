#include <iostream>
class Buffer {
    int data[16];
public:
    int& at(int i) { return data[i]; }
    const int& at(int i) const { return data[i]; }
    int mode() { return 1; }
    int mode() const { return 2; }
};
int main() {
    Buffer b;
    const Buffer& view = b;
    b.at(3) = 7;
    int copy = b.at(3);
    int& alias = b.at(3);
    const int& observed = view.at(3);
    alias += 5;
    std::cout << copy << std::endl;
    std::cout << observed << std::endl;
    b.at(3) *= 2;
    std::cout << view.at(3) << std::endl;
    std::cout << b.mode() << std::endl;
    std::cout << view.mode() << std::endl;
    return 0;
}
