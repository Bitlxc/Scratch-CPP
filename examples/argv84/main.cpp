#include <iostream>
#include <cstring>
using namespace std;

int show(int count, char** words) {
    for (int i = 1; i < count; i++) {
        cout << i << ":" << strlen(words[i]) << ":" << words[i] << endl;
    }
    return count - 1;
}

int main(int argc, char *argv[]) {
    if (!argv[0] || !argv[0][0] || argv[argc] != nullptr) return 90;
    if (argc > 1 && strcmp(argv[1], "--help") == 0) {
        cout << "usage: Argv [words...]" << endl;
        return 0;
    }
    char** args = argv;
    return show(argc, args);
}
