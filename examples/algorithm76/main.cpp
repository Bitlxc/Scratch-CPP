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

template<class T>
T sum(const Vector<T>& values) {
    T result = 0;
    for (int i = 0; i < values.size(); ++i)
        result += values[i];
    return result;
}

template<typename T>
void scale(Vector<T>& values, T factor) {
    for (int i = 0; i < values.size(); ++i)
        values[i] *= factor;
}

int main() {
    Vector<int> a;
    Vector<double> b;
    for (int i = 1; i <= 4; ++i) {
        a.push_back(i);
        b.push_back(i * 0.25);
    }
    std::cout << sum(a) << " " << sum(b) << std::endl;
    scale(a, 3);
    scale(b, 0.5);
    std::cout << sum<int>(a) << " " << sum<double>(b) << std::endl;
    return 0;
}
