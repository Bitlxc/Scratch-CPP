#include <iostream>
#include <vector>
#include <string>
#include <cstring>
#include "stats.hpp"
using namespace std;
int main(int argc, char** argv) {
    if (argc < 2) return 2;
    vector<int> lengths;
    for (int i = 1; i < argc; i++) {
        lengths.push_back(strlen(argv[i]));
    }
    int sum = 0;
    for (int i = 0; i < lengths.size(); i++) sum += weight(lengths[i]);
    cout << argv[1] << ":" << sum << endl;
    return 0;
}
