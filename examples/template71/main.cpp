#include <iostream>

template<typename T, typename U>
class Pair {
public:
    T first;
    U second;
    Pair(T a, U b) {
        first = a;
        second = b;
    }
    T getFirst() const { return first; }
    U getSecond() const { return second; }
    void setFirst(T value) { first = value; }
};

int main() {
    Pair<int, double> a(7, 2.75);
    Pair<double, int> b(1.25, 4);
    Pair<int, double> c(8, 3.5);
    a.setFirst(9);
    std::cout << a.getFirst() << " " << a.getSecond() << std::endl;
    std::cout << b.getFirst() << " " << b.getSecond() << std::endl;
    std::cout << c.getFirst() << " " << c.getSecond() << std::endl;
    return 0;
}
