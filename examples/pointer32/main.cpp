#include <iostream>
struct Point { double x=1.25; double v=0.5; int id=7; };
int step(Point* p){p->x+=p->v;p->id+=1;return p->id;}
int tick(int n){
    static Point* p=new Point[2];
    if(n==1){
        step(&p[1]);Point* next=new Point[100];
        next[99]=p[1];delete[] p;p=next;
    }
    int id=step(&p[99]);int x=p[99].x*100.0;
    if(n==2)delete[] p;
    return id*1000+x;
}
int main(){std::cout<<tick(1)<<" "<<tick(2)<<std::endl;return 0;}
