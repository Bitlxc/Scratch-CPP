#include <cstdio>
#include <iostream>
#include <cstring>

// Postfix integer interpreter: one digit per literal, + - * and duplicate (:).
// A failed program reports a status without touching a missing stack element.
int execute(const char* program, const char* mode) {
    int stack[32];
    int depth = 0;
    int length = std::strlen(program);
    int trace = std::strcmp(mode, "trace") == 0;
    for (int i = 0; i < length; ++i) {
        int op = program[i];
        if (op == 32) { }
        else
        if (op >= 48 && op <= 57) {
            if (depth >= 32) return 2;
            stack[depth] = op - 48;
            depth += 1;
        } else if (op == 58) {
            if (depth == 0) return 1;
            if (depth >= 32) return 2;
            stack[depth] = stack[depth - 1];
            depth += 1;
        } else {
            if (op != 43 && op != 45 && op != 42) return 3;
            if (depth < 2) return 1;
            depth -= 1;
            int rhs = stack[depth];
            if (op == 43) stack[depth - 1] += rhs;
            else if (op == 45) stack[depth - 1] -= rhs;
            else stack[depth - 1] *= rhs;
        }
        if (trace) putchar(op);
    }
    if (depth != 1) return 4;
    if (trace) putchar(61);
    std::cout << stack[0] << std::endl;
    return 0;
}

int main() {
    const char* mode = "trace";
    if (execute("2 3 + 4 *", mode)) return 1;
    if (execute("7 : *", mode)) return 2;
    return execute("3 8 -", mode);
}
