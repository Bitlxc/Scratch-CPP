#include "Board.cpp"
int main(){Board b;int n=0;for(int i=0;i<64;i++)if(b.isValidMove(i/8,i%8,Color::BLACK))n++;
std::cout<<n<<std::endl;b.makeMove(2,4,Color::BLACK);std::cout<<b.getBlackCount()<<":"<<b.getWhiteCount()<<" "<<static_cast<char>(b.getWinner())<<std::endl;
std::cout<<b.serialize()<<std::endl;return 0;}
