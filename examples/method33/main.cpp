#include <iostream>
struct Beacon {
    int id=0;
    double x=1.5;
    Beacon(){ id=7; std::cout<<"C"<<id<<std::endl; }
    void set(int value){this->id=value;x+=0.5;}
    int read() const {int px=x*10.0;return id+px;}
    ~Beacon(){std::cout<<"D"<<id<<std::endl;}
};
int main(){
    Beacon local;local.set(4);
    Beacon* b=new Beacon[3];
    b->set(1); b[1].set(2); b[2].set(3);
    std::cout<<b->read()<<" "<<b[2].read()<<std::endl;
    delete[] b;
    std::cout<<local.read()<<std::endl;
    return 0;
}
