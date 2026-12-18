#include <iostream>
class IntVector {
    int count;
    int* data = nullptr;
    int room;
public:
    IntVector() { count=0; room=0; }
    ~IntVector() { delete[] data; }
    int size() const { return count; }
    int capacity() const { return room; }
    int& operator[](int i) { return data[i]; }
    const int& operator[](int i) const { return data[i]; }
    void reserve(int requested) {
        if (requested <= room) return;
        int* fresh = new int[requested];
        for (int i=0; i<count; ++i) fresh[i]=data[i];
        delete[] data;
        data=fresh;
        room=requested;
    }
    void push_back(int value) {
        if (count == room) {
            if (room == 0) reserve(1);
            else reserve(room*2);
        }
        data[count]=value;
        ++count;
    }
    void resize(int requested) {
        if (requested < 0) return;
        reserve(requested);
        for (int i=count; i<requested; ++i) data[i]=0;
        count=requested;
    }
};
int main() {
    IntVector v;
    v.push_back(10);
    v.push_back(20);
    v.push_back(30);
    v[1]+=5;
    v.resize(100);
    const IntVector& view=v;
    std::cout << view.size() << std::endl;
    std::cout << view[1] << std::endl;
    std::cout << view[99] << std::endl;
    v[99]=77;
    v.resize(2);
    v.resize(100);
    std::cout << view[99] << std::endl;
    return 0;
}
