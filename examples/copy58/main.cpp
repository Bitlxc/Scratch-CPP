#include <iostream>
class IntVector {
    int count;
    int* data = nullptr;
    int room;
public:
    IntVector() { count=0; room=0; }
    IntVector(const IntVector& other) {
        count=0;
        room=0;
        reserve(other.size());
        for (int i=0; i<other.size(); ++i) data[i]=other[i];
        count=other.size();
    }
    IntVector& operator=(const IntVector& other) {
        // Finish reading the source before releasing storage, even for v=v.
        int n=other.size();
        int* fresh=nullptr;
        if (n>0) fresh=new int[n];
        for (int i=0; i<n; ++i) fresh[i]=other[i];
        delete[] data;
        data=fresh;
        room=n;
        count=n;
        return *this;
    }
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
    IntVector a;
    a.push_back(10);
    IntVector b=a;
    b[0]=99;
    IntVector c;
    c.push_back(42);
    c=b;
    c[0]=88;
    c=c;
    std::cout<<a[0]<<std::endl;
    std::cout<<b[0]<<std::endl;
    std::cout<<c[0]<<std::endl;
    return 0;
}
