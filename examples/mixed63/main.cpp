#include <iostream>
class Vector2 {
public:
    int x, y;
    Vector2(int a, int b) { x=a; y=b; }
    Vector2 operator*(int factor) const {
        Vector2 result(x*factor,y*factor);
        return result;
    }
    Vector2& operator+=(const Vector2& rhs) {
        x+=rhs.x; y+=rhs.y; return *this;
    }
    Vector2& operator-=(const Vector2& rhs) {
        x-=rhs.x; y-=rhs.y; return *this;
    }
    Vector2& operator*=(int factor) {
        x*=factor; y*=factor; return *this;
    }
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
    Vector2 c = a * 2 + b;
    c += a;
    c -= b;
    c *= 3;
    std::cout << c.x << std::endl;
    std::cout << c.y << std::endl;
    return 0;
}
