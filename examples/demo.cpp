#include <iostream>
using namespace std;
int main() {
    cout << "helloworld" << endl;
    int sum = 0;
    for (int i = 1; i <= 10; ++i) { sum += i; }
    cout << "sum=" << sum << endl;
    int n = 5;
    int fact = 1;
    while (n > 1) { fact *= n; n--; }
    cout << "factorial=" << fact << endl;
    int k = 3;
    do { cout << k << " "; --k; } while (k > 0);
    cout << endl << "math=" << (7 + 5) * 3 - 8 / 2 + 17 % 5 << endl;
    return 0;
}
