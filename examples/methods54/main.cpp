#include <iostream>
class Vector2 {
public:
    int x, y;
    Vector2() { x=0; y=0; }
    Vector2(int v) { x=v; y=v; }
    Vector2(int a, int b) { x=a; y=b; }
    void add(int value) { x+=value; y+=value; }
    void add(const Vector2& other) { x+=other.x; y+=other.y; }
    int sum() const { return x+y; }
};
int main() {
    Vector2 origin;
    Vector2 offset(3);
    Vector2 point(4,7);
    std::cout<<origin.sum()<<std::endl;
    std::cout<<point.sum()<<std::endl;
    point.add(2);
    std::cout<<point.sum()<<std::endl;
    point.add(offset);
    std::cout<<point.x<<std::endl;
    std::cout<<point.y<<std::endl;
    std::cout<<offset.sum()<<std::endl;
    return 0;
}
