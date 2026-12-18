int readOnly(const int& value){return value;}
int main(){
    int n=3;
    int* const writer=&n;
    const int* reader=&n;
    const int& alias=n;
    const int& snapshot=n+2;
    *writer=7;
    return readOnly(*reader)+alias+snapshot;
}
