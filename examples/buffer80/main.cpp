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

int runLine(char* line) {
    if (strcmp(line, "quit") == 0) return 1;
    if (strcmp(line, "help") == 0) {
        char help[64];
        std::strcpy(help, "ops: + - * :");
        std::strcat(help, " | quit");
        std::cout << help << std::endl;
        return 0;
    }
    char* p = line;
    while (p[0] == 32) p++;
    if (p[0] != 0) {
        int rc = execute(p, "quiet");
        if (rc != 0) std::cout << "error " << rc << std::endl;
    }
    return 0;
}

int main() {
    char line[256];
    int n = 0;
    int full = 0;
    int ch = getchar();
    while (ch >= 0) {
        if (ch == 10) {
            line[n] = 0;
            if (full) std::cout << "line too long" << std::endl;
            else if (runLine(line)) return 0;
            n = 0;
            full = 0;
        } else if (ch != 13) {
            if (n < 255) { line[n] = ch; n += 1; }
            else full = 1;
        }
        ch = getchar();
    }
    if (full) std::cout << "line too long" << std::endl;
    else if (n > 0) { line[n] = 0; runLine(line); }
    return 0;
}
