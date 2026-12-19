#include <iostream>
#include <utility>
struct Parcel {
    int id;
    int coins;
    Parcel(int id=0,int coins=0):id(id),coins(coins){}
    Parcel(const Parcel& p):id(p.id+10),coins(p.coins){}
    Parcel(Parcel&& p):id(p.id+20),coins(p.coins){p.coins=0;}
    Parcel& operator=(const Parcel& p){
        id=p.id+30;coins=p.coins;return *this;
    }
    Parcel& operator=(Parcel&& p){
        id=p.id+40;coins=p.coins;p.coins=0;return *this;
    }
    Parcel& operator+=(const Parcel& p){coins+=p.coins;return *this;}
    Parcel& operator+=(int n){coins+=n;return *this;}
    int code() const {return id*100+coins;}
};
int main(){
    Parcel src(5,7);Parcel copied(src);Parcel assigned;
    assigned=src;
    std::cout<<copied.code()<<" "<<assigned.code()<<" "<<src.code()<<std::endl;
    Parcel moved(std::move(copied));
    Parcel* slots=new Parcel[2];
    slots[0]=std::move(src);slots[1]=assigned;
    std::cout<<moved.code()<<" "<<slots[0].code()<<" "<<src.code()<<" "<<slots[1].code()<<std::endl;
    slots[0]+=slots[1];slots[0]+=3;
    assigned=std::move(slots[0]);
    std::cout<<assigned.code()<<" "<<slots[0].code()<<" "<<slots[1].code()<<std::endl;
    delete[] slots;return 0;
}
