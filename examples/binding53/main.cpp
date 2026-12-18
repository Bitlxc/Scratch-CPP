#include <iostream>
int visit(int& n){n+=1;return n;}
int visit(const int& n){return n;}
int visit(int* p){*p+=10;return *p;}
int visit(const int* p){return *p;}
int main(){
    int n=4;
    const int fixed=8;
    std::cout<<visit(n)<<std::endl;
    std::cout<<visit(fixed)<<std::endl;
    std::cout<<visit(3+4)<<std::endl;
    std::cout<<visit(&n)<<std::endl;
    std::cout<<visit(&fixed)<<std::endl;
    std::cout<<n<<std::endl;
    return 0;
}
