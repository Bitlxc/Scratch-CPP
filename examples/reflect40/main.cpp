#include <iostream>
#include <cmath>
struct Vec {
    double x; double y;
    Vec(double a=0,double b=0):x(a),y(b){}
    Vec operator+(const Vec& v) const {Vec r(x+v.x,y+v.y);return r;}
    Vec operator-(const Vec& v) const {Vec r(x-v.x,y-v.y);return r;}
    Vec operator*(double scale) const {Vec r(x*scale,y*scale);return r;}
    Vec operator/(double scale) const {Vec r(x/scale,y/scale);return r;}
    bool operator==(const Vec& v) const {return x==v.x && y==v.y;}
    double dot(const Vec& v) const {return x*v.x+y*v.y;}
    double length() const {return std::sqrt(x*x+y*y);}
    Vec normalized() const {
        double size=length();Vec unit;
        if(size>0.0){unit.x=x/size;unit.y=y/size;}
        return unit;
    }
};
// Reflect only when travelling into the surface. A zero normal is harmless.
Vec reflect(Vec velocity,Vec normal){
    Vec axis=normal.normalized();
    double approach=velocity.dot(axis);
    if(approach>=0.0)return velocity;
    return velocity-axis*(2.0*approach);
}
// Point to the ball centre from the nearest point of an axis-aligned brick.
Vec contact(Vec centre,int left,int top,int right,int bottom){
    Vec nearest=centre;
    if(centre.x<left)nearest.x=left;
    if(centre.x>right)nearest.x=right;
    if(centre.y<top)nearest.y=top;
    if(centre.y>bottom)nearest.y=bottom;
    return centre-nearest;
}
int main(){
    Vec incoming(3,4);Vec up(0,0-7);Vec zero;Vec side(0-2,0);
    Vec vertical=reflect(incoming,up);Vec horizontal=reflect(incoming,side);
    Vec point(7,16);Vec corner=contact(point,10,20,60,40);
    Vec back=reflect(incoming,corner);Vec away=reflect(back,corner);
    Vec untouched=reflect(incoming,zero);
    int same=away==back;int safe=untouched==incoming;
    std::cout<<vertical.x<<" "<<vertical.y<<" "<<horizontal.x<<" "<<horizontal.y<<std::endl;
    std::cout<<back.x<<" "<<back.y<<" "<<back.length()<<" "<<same<<" "<<safe<<std::endl;
    Vec tilt(1,0-1);Vec drop(0,8);Vec turned=reflect(drop,tilt);
    int ok=turned.x>7.999 && turned.x<8.001 && turned.y<0.001 && turned.y>0.0-0.001;
    std::cout<<ok<<std::endl;return 0;
}
