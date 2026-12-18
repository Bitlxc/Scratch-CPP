#include <iostream>

template<class T>
class Vector {
    T* data;
    int count;
    int limit;
public:
    Vector() {
        count = 0;
        limit = 1;
        data = new T[limit];
    }
    ~Vector() { delete[] data; }
    int size() const { return count; }
    int capacity() const { return limit; }
    T get(int i) const { return data[i]; }
    void push_back(T value) {
        if (count == limit) {
            int next = limit * 2;
            T* fresh = new T[next];
            for (int i = 0; i < count; ++i) fresh[i] = data[i];
            delete[] data;
            data = fresh;
            limit = next;
        }
        data[count] = value;
        count += 1;
    }
};

int main() {
    Vector<int> numbers;
    Vector<double> fractions;
    for (int i = 0; i < 513; ++i) {
        numbers.push_back(i * 3 - 7);
        fractions.push_back(i * 0.25 - 0.125);
    }
    if (numbers.size() != 513 || fractions.size() != 513) return 1;
    if (numbers.capacity() != 1024 || fractions.capacity() != 1024) return 2;
    for (int i = 0; i < 513; ++i) {
        if (numbers.get(i) != i * 3 - 7) return 3;
        if (fractions.get(i) != i * 0.25 - 0.125) return 4;
    }
    std::cout << numbers.size() << " " << numbers.capacity() << std::endl;
    std::cout << numbers.get(0) << " " << numbers.get(512) << std::endl;
    std::cout << fractions.get(0) << " " << fractions.get(512) << std::endl;
    return 0;
}
