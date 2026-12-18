#include <iostream>
#include <utility>

template<class T>
class Vector {
    T* data = nullptr;
    int count;
    int limit;
public:
    Vector() { count = 0; limit = 0; }
    Vector(const Vector& other) {
        count = other.count;
        limit = count;
        if (count > 0) data = new T[count];
        for (int i = 0; i < count; ++i) data[i] = other.data[i];
    }
    Vector& operator=(const Vector& other) {
        // Read the entire source before releasing storage, including for v = v.
        int n = other.count;
        T* fresh = nullptr;
        if (n > 0) fresh = new T[n];
        for (int i = 0; i < n; ++i) fresh[i] = other.data[i];
        delete[] data;
        data = fresh;
        count = n;
        limit = n;
        return *this;
    }
    Vector(Vector&& other) {
        data = other.data;
        count = other.count;
        limit = other.limit;
        other.data = nullptr;
        other.count = 0;
        other.limit = 0;
    }
    Vector& operator=(Vector&& other) {
        T* incoming = other.data;
        int n = other.count;
        int room = other.limit;
        // Detach first: on self-move, delete[] sees nullptr.
        other.data = nullptr;
        other.count = 0;
        other.limit = 0;
        delete[] data;
        data = incoming;
        count = n;
        limit = room;
        return *this;
    }
    ~Vector() { delete[] data; }
    int size() const { return count; }
    int capacity() const { return limit; }
    T get(int i) const { return data[i]; }
    void set(int i, T value) { data[i] = value; }
    void push_back(T value) {
        if (count == limit) {
            int next = limit * 2;
            if (next == 0) next = 1;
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
    Vector<int> a;
    a.push_back(10);
    a.push_back(20);
    Vector<int> b = a;
    Vector<int> c = std::move(a);
    b.set(0, 99);
    b.push_back(30);
    a.push_back(7);
    std::cout << a.get(0) << " " << b.get(0) << " " << c.get(0) << std::endl;
    Vector<double> x;
    x.push_back(1.25);
    Vector<double> y;
    y = x;
    y.set(0, 2.75);
    Vector<double> z;
    z.push_back(8.5);
    z = std::move(x);
    std::cout << x.size() << " " << y.get(0) << " " << z.get(0) << std::endl;
    return 0;
}
