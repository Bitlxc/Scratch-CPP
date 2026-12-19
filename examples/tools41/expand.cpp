// Replace tabs with spaces at eight-byte stops, preserving other input.
#include <iostream>
int main(){
    int column=0;
    auto ch=std::cin.get();
    while(ch!=-1){
        if(ch=='\t'){
            int pad=8-column%8;
            for(int i=0;i<pad;++i)std::cout.put(' ');
            column+=pad;
        }else{
            std::cout.put(char(ch));
            if(ch=='\n' || ch=='\r')column=0;else ++column;
        }
        ch=std::cin.get();
    }
    return 0;
}
