#include <iostream>
class Matrix2 {
public:
    double m00, m01, m10, m11;
    Matrix2(double a, double b, double c, double d) {
        m00=a; m01=b; m10=c; m11=d;
    }
    double determinant() const { return m00*m11-m01*m10; }
    Matrix2 inverse() const {
        double det=determinant();
        Matrix2 result(m11/det, -m01/det, -m10/det, m00/det);
        return result;
    }
    Matrix2 operator*(const Matrix2& b) const {
        Matrix2 result(m00*b.m00+m01*b.m10, m00*b.m01+m01*b.m11,
                       m10*b.m00+m11*b.m10, m10*b.m01+m11*b.m11);
        return result;
    }
    Matrix2 operator*(double k) const {
        Matrix2 result(m00*k,m01*k,m10*k,m11*k);
        return result;
    }
    Matrix2& operator*=(double k) {
        m00*=k; m01*=k; m10*=k; m11*=k;
        return *this;
    }
};
bool near(double a,double b) {
    double diff=a-b;
    return diff > -0.000000001 && diff < 0.000000001;
}
int main() {
    Matrix2 a(4.0,7.0,2.0,6.0);
    if (a.determinant()==0.0) return 1;
    Matrix2 inv=a.inverse();
    Matrix2 identity=a*inv;
    std::cout<<identity.m00<<std::endl;
    std::cout<<identity.m01<<std::endl;
    std::cout<<identity.m10<<std::endl;
    std::cout<<identity.m11<<std::endl;
    if (!near(inv.m00,0.6) || !near(inv.m01,-0.7)) return 2;
    if (!near(inv.m10,-0.2) || !near(inv.m11,0.4)) return 3;
    if (!near(identity.m00,1.0) || !near(identity.m01,0.0)) return 4;
    if (!near(identity.m10,0.0) || !near(identity.m11,1.0)) return 5;
    return 0;
}
