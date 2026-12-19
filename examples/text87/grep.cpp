#include <iostream>
#include <fstream>
#include <string>
#include <cstring>
using namespace std;

int main(int argc, char** argv) {
    bool numbers = false;
    bool count = false;
    int i = 1;
    while (i < argc - 2) {
        if (strcmp(argv[i], "-n") == 0) numbers = true;
        else if (strcmp(argv[i], "-c") == 0) count = true;
        else return 2;
        i++;
    }
    if (argc - i != 2) return 2;
    ifstream input(argv[i+1]);
    if (!input) return 2;
    string line;
    int total = 0;
    int row = 0;
    while (getline(input, line)) {
        row++;
        if (line.find(argv[i]) != string::npos) {
            total++;
            if (!count) {
                if (numbers) cout << row << ":";
                cout << line << endl;
            }
        }
    }
    if (count) cout << total << endl;
    if (total == 0) return 1;
    return 0;
}
