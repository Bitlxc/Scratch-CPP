#include <iostream>

template<class T>
class Stack {
    T values[4];
    int count;
public:
    Stack() { count = 0; }
    int size() const { return count; }
    bool empty() const { return count == 0; }
    bool push(T value) {
        if (count == 4) return false;
        values[count] = value;
        count += 1;
        return true;
    }
    T top() const { return values[count - 1]; }
    bool pop() {
        if (count == 0) return false;
        count -= 1;
        return true;
    }
};

int main() {
    Stack<int> numbers;
    Stack<double> fractions;
    for (int i = 1; i <= 4; i++) {
        numbers.push(i * 10);
        fractions.push(i * 0.25);
    }
    if (numbers.push(99)) return 1;
    if (fractions.push(9.5)) return 2;
    while (!numbers.empty()) {
        std::cout << numbers.top() << " " << fractions.top() << std::endl;
        numbers.pop();
        fractions.pop();
    }
    if (numbers.pop()) return 3;
    if (fractions.pop()) return 4;
    return fractions.size();
}
