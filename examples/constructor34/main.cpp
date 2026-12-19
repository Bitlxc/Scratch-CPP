#include <iostream>
struct Marker {
    int id;
    double x;
    int score;
    Marker(int id=3,int bonus=2):score{this->id+bonus},x(this->id+0.5),id(id*2){}
    void shift(int n){x+=n;score+=n;}
    int code() const {int p=x*10.0;return id*10000+score*100+p;}
};
int main(){
    Marker first(4,3);
    Marker second(first);
    Marker third=second;
    second.shift(2);
    third.shift(1);
    std::cout<<first.code()<<" "<<second.code()<<" "<<third.code()<<std::endl;
    Marker* pool=new Marker[2];
    pool[1]=second;second.shift(5);
    std::cout<<pool[0].code()<<" "<<pool[1].code()<<" "<<second.code()<<std::endl;
    delete[] pool;return 0;
}
