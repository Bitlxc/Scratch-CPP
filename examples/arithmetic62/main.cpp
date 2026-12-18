#include <iostream>
class Vector2 {
public:
    int x, y;
    Vector2(int a, int b) { x=a; y=b; }
    Vector2 operator+(const Vector2& rhs) const {
        Vector2 result(x+rhs.x, y+rhs.y);
        return result;
    }
    Vector2 operator-(const Vector2& rhs) const {
        Vector2 result(x-rhs.x, y-rhs.y);
        return result;
    }
};
int main() {
    Vector2 a(3,4);
    Vector2 b(5,6);
    Vector2 c(1,2);
    Vector2 result = a+b-c;
    std::cout << result.x << std::endl;
    std::cout << result.y << std::endl;
    std::cout << (a+b).x << std::endl;
    return 0;
}
