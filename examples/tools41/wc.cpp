// Count LF line endings, ASCII-whitespace-delimited words and input bytes.
#include <iostream>
int main(){
    int lines=0,words=0,bytes=0,inside=0;
    auto ch=std::cin.get();
    while(ch!=-1){
        ++bytes;
        if(ch=='\n')++lines;
        if(ch==' ' || (ch>=9 && ch<=13))inside=0;
        else if(!inside){++words;inside=1;}
        ch=std::cin.get();
    }
    std::cout<<lines<<' '<<words<<' '<<bytes<<'\n';
    return 0;
}
