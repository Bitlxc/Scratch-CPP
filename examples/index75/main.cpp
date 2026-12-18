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
    T& operator[](int i) { return data[i]; }
    const T& operator[](int i) const { return data[i]; }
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
    Vector<double> v;
    v.push_back(3.14);
    v[0] += 2.0;
    double& ref = v[0];
    ref *= 2.0;
    const Vector<double>& view = v;
    const double& watch = view[0];
    std::cout << view[0] << std::endl;
    v[0] = 1.25;
    std::cout << watch << std::endl;
    Vector<double> moved = std::move(v);
    ref += 0.5;
    std::cout << moved[0] << std::endl;
    Vector<int> counts;
    counts.push_back(5);
    counts[0] += 2;
    std::cout << counts[0] << std::endl;
    return 0;
}
