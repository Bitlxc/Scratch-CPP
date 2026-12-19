#include <iostream>
#include <fstream>
#include <cstring>
using namespace std;

int main(int argc, char** argv) {
    if (argc != 4) {
        cout << "File85 copy|upper|lower input output" << endl;
        return 1;
    }
    int mode = 0;
    if (strcmp(argv[1], "upper") == 0) mode = 1;
    else if (strcmp(argv[1], "lower") == 0) mode = 2;
    else if (strcmp(argv[1], "copy") != 0) return 2;
    if (strcmp(argv[2], argv[3]) == 0) return 3;
    ifstream src(argv[2], ios::binary);
    if (!src.is_open()) return 4;
    ofstream dst(argv[3], ios::binary);
    if (!dst) {
        src.close();
        return 5;
    }
    char c = 0;
    int bytes = 0;
    while (src.get(c)) {
        if (mode == 1 && c >= 'a' && c <= 'z') c = c - 32;
        if (mode == 2 && c >= 'A' && c <= 'Z') c = c + 32;
        dst.put(c);
        if (dst.fail()) break;
        bytes++;
    }
    src.close();
    dst.close();
    if (!dst.good()) return 6;
    cout << bytes << endl;
    return 0;
}
