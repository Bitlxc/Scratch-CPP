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
// Closest point of the relative motion segment to the origin. Tangency counts.
bool swept(Vec start,Vec finish){
    Vec travel=finish-start;
    double span=travel.length();
    if(span==0.0)return start.dot(start)<=784.0;
    Vec axis=travel.normalized();
    double along=0.0-start.dot(axis);
    if(along<0.0)along=0.0;
    if(along>span)along=span;
    Vec nearest=start+axis*along;
    return nearest.dot(nearest)<=784.0;
}
int main(){
    Vec v(3,4);Vec zero;Vec n=v.normalized();Vec z=zero.normalized();
    double len=v.length();double projection=n.dot(v);
    int valid=z==zero;int unit=n.length()==1.0;
    std::cout<<len<<" "<<projection<<" "<<valid<<" "<<unit<<std::endl;
    Vec left(0-100,0);Vec right(100,0);Vec a(0-100,28);Vec b(100,28);
    Vec c(0-100,28.125);Vec d(100,28.125);Vec away(200,0);
    int pass=swept(left,right);int graze=swept(a,b);int miss=swept(c,d);
    int still=swept(zero,zero);int far=swept(right,right);int past=swept(right,away);
    std::cout<<pass<<" "<<graze<<" "<<miss<<" "<<still<<" "<<far<<" "<<past<<std::endl;
    return 0;
}
