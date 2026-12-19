#include <iostream>
#include <utility>
struct Parcel {
    int id;
    int coins;
    Parcel():id(1),coins(0){}
    Parcel(int id):id(id),coins(2){}
    Parcel(int id,int n):id(id),coins(n){}
    Parcel(const Parcel& src):id(src.id+10),coins(src.coins){}
    Parcel(Parcel&& src):id(src.id+20),coins(src.coins){src.coins=0;}
    int code() const {return id*100+coins;}
};
int main(){
    Parcel empty;Parcel one(3);Parcel original{5,7};
    Parcel copied(original);Parcel again=original;
    Parcel moved(std::move(original));
    std::cout<<empty.code()<<" "<<one.code()<<" "<<original.code()<<std::endl;
    std::cout<<copied.code()<<" "<<again.code()<<" "<<moved.code()<<std::endl;
    Parcel* group=new Parcel[2];
    Parcel taken=std::move(copied);
    std::cout<<group[1].code()<<" "<<taken.code()<<" "<<copied.code()<<std::endl;
    delete[] group;return 0;
}
