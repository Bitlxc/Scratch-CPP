#include <iostream>
struct Vec {
    int x; int y;
    Vec(int a=0,int b=0):x(a),y(b){}
    Vec operator+(const Vec& v) const {Vec r(x+v.x,y+v.y);return r;}
    Vec operator-(const Vec& v) const {Vec r(x-v.x,y-v.y);return r;}
    bool operator==(const Vec& v) const {return x==v.x && y==v.y;}
};
Vec shift(Vec v,int n){v.x+=n;v.y-=n;return v;}
Vec combine(Vec a,Vec b){return a+b;}
int main(){
    Vec a(11,5);Vec b(3,2);Vec c(4,9);Vec d(1,6);
    Vec first=(a+b)-(c+d);
    Vec other=combine(shift(a,2),shift(b,3));
    Vec goal(9,0-8);Vec initial(11,5);
    int equal=first==goal;int same=a==initial;int diff=a==b;
    std::cout<<first.x<<" "<<first.y<<" "<<other.x<<" "<<other.y<<std::endl;
    std::cout<<equal<<" "<<same<<" "<<diff<<std::endl;
    return 0;
}
