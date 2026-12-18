#include <iostream>
class Buffer {
    int data[8];
public:
    int& operator[](int i) { return data[i]; }
    const int& operator[](int i) const { return data[i]; }
};
int main() {
    Buffer b;
    const Buffer& view=b;
    b[0]=10;
    b[1]=20;
    b[0]+=b[1];
    int& ref=b[0];
    ref++;
    std::cout<<view[0]<<std::endl;
    int i=1;
    b[i++]+=view[0];
    std::cout<<view[1]<<std::endl;
    std::cout<<i<<std::endl;
    return 0;
}
