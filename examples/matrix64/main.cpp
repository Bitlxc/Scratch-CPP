#include <iostream>
class Matrix2 {
public:
    int m00, m01, m10, m11;
    Matrix2(int x00, int x01, int x10, int x11) {
        m00=x00; m01=x01; m10=x10; m11=x11;
    }
    int determinant() const { return m00*m11-m01*m10; }
    int trace() const { return m00+m11; }
    Matrix2 operator+(const Matrix2& b) const {
        Matrix2 out(m00+b.m00, m01+b.m01, m10+b.m10, m11+b.m11);
        return out;
    }
    Matrix2 operator-(const Matrix2& b) const {
        Matrix2 out(m00-b.m00, m01-b.m01, m10-b.m10, m11-b.m11);
        return out;
    }
    Matrix2 operator*(const Matrix2& b) const {
        Matrix2 out(m00*b.m00+m01*b.m10, m00*b.m01+m01*b.m11,
                    m10*b.m00+m11*b.m10, m10*b.m01+m11*b.m11);
        return out;
    }
    Matrix2 operator*(int k) const {
        Matrix2 out(m00*k, m01*k, m10*k, m11*k);
        return out;
    }
};
Matrix2 product(const Matrix2& left, const Matrix2& right) {
    return left*right;
}
Matrix2 combine(const Matrix2& left, const Matrix2& right, int k) {
    return left+right*k;
}
int main() {
    Matrix2 a(1,2,3,4);
    Matrix2 b(5,6,7,8);
    Matrix2 c=a*b;
    Matrix2 d=a+b*2;
    std::cout << c.determinant() << std::endl;
    std::cout << d.trace() << std::endl;
    Matrix2 p=product(a,b);
    Matrix2 q=combine(a,b,2);
    if(p.m00!=19 || p.m01!=22 || p.m10!=43 || p.m11!=50) return 1;
    if(q.m00!=11 || q.m01!=14 || q.m10!=17 || q.m11!=20) return 2;
    return 0;
}
