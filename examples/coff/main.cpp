#include <iostream>
#include "score.hpp"
using namespace std;
int main(){
    cout<<"Initial: "<<score<<endl;
    cout<<"Round: "<<reward(4)<<endl;
    cout<<"Grade: "<<reward('A')<<endl;
    score++;
    cout<<"Final: "<<score<<endl;
    return 0;
}
