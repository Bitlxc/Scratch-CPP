// Scratch C++ bootstrap kernel, stage 0. Build with the host compiler:
//   g++ -std=c++11 -O2 bootstrap.cpp -o bootstrap.exe
// Transport: stdin = one translation unit, stdout = plain PE hex for VM.load.
// On error stdout contains a diagnostic instead of hex; check the exit status.
// For a binary writer, use build(m, length) and copy the low byte of each
// m[Image+i] for 0 <= i < the returned size. No external assembler or linker.
//
// Deliberately use only the language implemented below: int functions, named
// prototypes, decimal const int globals, int / int* / const char* locals and
// arguments, indexing, new int[n], delete[], assignment statements, if/else,
// while, return, ASCII literals, getchar/putchar/exit. No STL or mutable globals.
// Includes are declarations for the host; the seed recognizes the two headers.
#include <cstdio>
#include <cstdlib>
using namespace std;

// One arena fits inside the VM's 3 MiB heap. Indices are in int cells, even
// for bytes. Source spans stay valid across both parsing and code emission.
const int Pos = 0;
const int Start = 1;
const int Depth = 2;
const int Top = 3;
const int Scope = 4;
const int Slots = 5;
const int Peak = 6;
const int Pc = 7;
const int Entry = 8;
const int Source = 32;
const int MaxSource = 131072;
const int Symbols = 131104;
const int Image = 150000;
const int MaxFile = 524288;
const int Arena = 674288;
const int Text = 3584;
const int Iat = 4144;

int say(const char* s) {
    int i = 0;
    while (s[i]) {
        putchar(s[i]);
        i = i + 1;
    }
    return 0;
}

int decimal(int x) {
    if (x >= 10) decimal(x / 10);
    return putchar(48 + x % 10);
}

int fail(int* m, const char* message) {
    int line = 1;
    int col = 1;
    int i = Source;
    while (i < m[Start]) {
        if (m[i] == 10) {
            line = line + 1;
            col = 1;
        } else col = col + 1;
        i = i + 1;
    }
    decimal(line);
    putchar(58);
    decimal(col);
    say(": ");
    say(message);
    putchar(10);
    delete[] m;
    exit(1);
    return 0;
}

int digit(int c) { return c >= 48 && c <= 57; }
int letter(int c) {
    return c == 95 || (c >= 65 && c <= 90) || (c >= 97 && c <= 122);
}

// Current token is [Start, Pos); the terminating zero is never consumed.
int nextToken(int* m) {
    int p = m[Pos];
    int skip = 1;
    while (skip) {
        while (m[p] == 32 || (m[p] >= 9 && m[p] <= 13)) p = p + 1;
        m[Start] = p;
        if (m[p] == 47 && m[p+1] == 47) {
            while (m[p] && m[p] != 10) p = p + 1;
        } else if (m[p] == 47 && m[p+1] == 42) {
            p = p + 2;
            while (m[p] && !(m[p] == 42 && m[p+1] == 47)) p = p + 1;
            if (!m[p]) fail(m, "unterminated comment");
            p = p + 2;
        } else skip = 0;
    }
    int c = m[p];
    if (letter(c)) {
        while (letter(m[p]) || digit(m[p])) p = p + 1;
    } else if (digit(c)) {
        while (digit(m[p])) p = p + 1;
    } else if (c == 34 || c == 39) {
        p = p + 1;
        while (m[p] != c) {
            if (m[p] == 92) p = p + 1;
            if (!m[p] || m[p] == 10 || m[p] == 13) fail(m, "unterminated literal");
            p = p + 1;
        }
        p = p + 1;
    } else if (c) {
        p = p + 1;
        if ((m[p] == 61 && (c == 61 || c == 33 || c == 60 || c == 62)) ||
            (m[p] == c && (c == 38 || c == 124 || c == 43 || c == 45 || c == 60 || c == 62))) p = p + 1;
    }
    m[Pos] = p;
    return c;
}

int token(int* m, const char* s) {
    int i = 0;
    while (s[i]) {
        if (m[Start]+i >= m[Pos] || m[m[Start]+i] != s[i]) return 0;
        i = i + 1;
    }
    return m[Start]+i == m[Pos];
}

int eat(int* m, const char* s) {
    if (!token(m,s)) return 0;
    nextToken(m);
    return 1;
}

int need(int* m, const char* s) {
    if (!eat(m,s)) {
        say("expected '");
        say(s);
        say("' at ");
        fail(m,"unexpected token");
    }
    return 0;
}

int number(int* m) {
    int i = m[Start];
    if (!digit(m[i])) fail(m,"expected decimal integer");
    if (m[i] == 48 && i+1 < m[Pos]) fail(m,"only decimal literals are supported");
    int x = 0;
    while (i < m[Pos]) {
        int d = m[i] - 48;
        if (x > (2147483647-d)/10) fail(m,"integer out of range");
        x = x*10 + d;
        i = i + 1;
    }
    nextToken(m);
    return x;
}

// PE bytes. All writes are little endian; negative values occur in rel32.
int put32(int* m, int at, int x) {
    int i = 0;
    while (i < 4) {
        m[Image+at+i] = (x >> (i*8)) & 255;
        i = i + 1;
    }
    return 0;
}

int emit(int* m, int x) {
    if (m[Pc] >= MaxFile) fail(m,"PE exceeds VM size limit");
    m[Image+m[Pc]] = x & 255;
    m[Pc] = m[Pc] + 1;
    return 0;
}

int word32(int* m, int x) {
    int at = m[Pc];
    if (at > MaxFile-4) fail(m,"PE exceeds VM size limit");
    put32(m,at,x);
    m[Pc] = at+4;
    return at;
}

int patch(int* m, int at, int target) {
    return put32(m,at,target-at-4);
}

int nibble(int c) {
    if (c >= 97) return c-87;
    return c-48;
}

// Compact instruction templates, in the same byte order as native.py.
int code(int* m, const char* hex) {
    int i = 0;
    while (hex[i]) {
        emit(m,nibble(hex[i])*16+nibble(hex[i+1]));
        i = i+2;
    }
    return 0;
}

int jump(int* m, const char* hex) {
    code(m,hex);
    return word32(m,0);
}

int immediate(int* m, int value) {
    emit(m,184);
    word32(m,value);
    return 1;
}

// Private calls push arguments left to right. Imported calls need Win64
// shadow space and alignment even with a partial expression on the stack.
int runtime(int* m, int index) {
    code(m,"4989e34883e4f04883ec304c895c2420ff15");
    word32(m,Iat+index*8-(8192+m[Pc]-Text+4));
    code(m,"488b642420");
    return 1;
}

int textAt(int* m, int at, const char* s) {
    int i = 0;
    while (s[i]) {
        m[Image+at+i] = s[i];
        i = i+1;
    }
    return at+i+1;
}

int importName(int* m, int index, int at, const char* name) {
    put32(m,512+48+index*8,4096+at-512);
    int end = textAt(m,at+2,name);
    return end+end%2;
}

// Match the project's two sections, entry RVA and raw offsets. Only one
// import descriptor is needed. OriginalFirstThunk=0: the loader uses the IAT.
int finishPE(int* m) {
    int n = m[Pc]-Text;
    int raw = (n+511)/512*512;
    int i = 0;
    while (i < Text) {
        m[Image+i] = 0;
        i = i+1;
    }
    while (m[Pc] < Text+raw) emit(m,0);
    textAt(m,0,"MZ");
    put32(m,60,64);
    textAt(m,64,"PE");
    put32(m,68,165476);  // AMD64, two sections
    put32(m,84,2294000); // 240-byte optional header, flags 0x23
    put32(m,88,523);
    put32(m,92,raw);
    put32(m,96,3072);
    put32(m,104,8192);
    put32(m,108,8192);
    put32(m,112,1073741824);
    put32(m,116,1);
    put32(m,120,4096);
    put32(m,124,512);
    put32(m,128,6);
    put32(m,136,6);
    put32(m,144,8192+(n+4095)/4096*4096);
    put32(m,148,512);
    put32(m,156,3);
    m[Image+159] = 129;
    put32(m,160,1048576);
    put32(m,168,4096);
    put32(m,176,1048576);
    put32(m,184,4096);
    put32(m,196,16);
    put32(m,208,6144);
    put32(m,212,40);
    put32(m,296,Iat);
    put32(m,300,48);
    textAt(m,328,".idata");
    put32(m,336,4096);
    put32(m,340,4096);
    put32(m,344,3072);
    put32(m,348,512);
    put32(m,364,64);
    m[Image+367] = 192;
    textAt(m,368,".text");
    put32(m,376,n);
    put32(m,380,8192);
    put32(m,384,raw);
    put32(m,388,Text);
    put32(m,404,1610612768);
    put32(m,2560+12,5504);
    put32(m,2560+16,Iat);
    textAt(m,1920,"msvcrt.dll");
    int p = importName(m,0,1952,"exit");
    p = importName(m,1,p,"getchar");
    p = importName(m,2,p,"putchar");
    p = importName(m,3,p,"malloc");
    importName(m,4,p,"free");
    return Text+raw;
}

// Symbol record: source start, length, kind, value/offset, signature, defined.
// Kinds 1..3 are frame cells; 4 is a constant and 5 a function. Popping a
// block restores Top and Slots, so sibling blocks reuse the same frame space.
const int Record = 6;
const int Integer = 1;
const int ArrayPtr = 2;
const int StringPtr = 3;
const int Constant = 4;
const int Function = 5;
const int Address = 8;

int lookup(int* m) {
    int s = m[Top];
    int len = m[Pos]-m[Start];
    while (s > Symbols) {
        s = s-Record;
        if (m[s+1] == len) {
            int i = 0;
            while (i < len && m[m[s]+i] == m[m[Start]+i]) i = i+1;
            if (i == len) return s;
        }
    }
    return 0;
}

int bindName(int* m, int kind, int value) {
    if (!letter(m[m[Start]]) || token(m,"int") || token(m,"char") ||
        token(m,"if") || token(m,"else") || token(m,"while") || token(m,"return") ||
        token(m,"const") || token(m,"new") || token(m,"delete") || token(m,"exit") ||
        token(m,"getchar") || token(m,"putchar")) fail(m,"invalid name");
    if (lookup(m) >= m[Scope]) fail(m,"duplicate name");
    int s = m[Top];
    if (s+Record > Image) fail(m,"symbol table full");
    m[s] = m[Start];
    m[s+1] = m[Pos]-m[Start];
    m[s+2] = kind;
    m[s+3] = value;
    m[s+4] = 0;
    m[s+5] = 0;
    m[Top] = s+Record;
    nextToken(m);
    return s;
}

int readType(int* m) {
    if (eat(m,"const")) {
        need(m,"char");
        need(m,"*");
        return StringPtr;
    }
    need(m,"int");
    if (eat(m,"*")) return ArrayPtr;
    return Integer;
}

int checkType(int* m, int got, int expected) {
    if (got != expected) fail(m,"type mismatch");
    return got;
}

// RAX holds either a value or an address awaiting a load. An assignment can
// keep the latter without rewinding the lexer or evaluating the index twice.
int loadValue(int* m, int type) {
    if (type < Address) return type;
    if (type == Address+Integer) code(m,"8b00");
    else code(m,"488b00");
    return type-Address;
}

int frameAddress(int* m, int s) {
    code(m,"488d85");
    word32(m,m[s+3]);
    return Address+m[s+2];
}

int expression(int* m, int level);

int valueOf(int* m) {
    return loadValue(m,expression(m,1));
}

int intExpr(int* m) {
    return checkType(m,valueOf(m),Integer);
}

int invoke(int* m, int s) {
    need(m,"(");
    int count = 0;
    int sig = 0;
    if (!token(m,")")) {
        int more = 1;
        while (more) {
            if (count == 12) fail(m,"too many arguments");
            sig = sig*4+valueOf(m);
            emit(m,80);
            count = count+1;
            more = eat(m,",");
        }
    }
    need(m,")");
    if (sig != m[s+4]) fail(m,"argument list mismatch");
    int at = jump(m,"e8");
    patch(m,at,m[s+3]);
    if (count) {
        code(m,"4883c4");
        emit(m,count*8);
    }
    return Integer;
}

int escaped(int* m, int c) {
    if (c == 110) return 10;
    if (c == 114) return 13;
    if (c == 116) return 9;
    if (c == 48) return 0;
    if (c == 92 || c == 34 || c == 39) return c;
    return fail(m,"unsupported escape");
}

int literal(int* m) {
    int i = m[Start]+1;
    int stringMode = m[m[Start]] == 34;
    int skip = 0;
    int c = 0;
    int count = 0;
    if (stringMode) skip = jump(m,"e9");
    while (i < m[Pos]-1) {
        c = m[i];
        if (c == 92) {
            i = i+1;
            c = escaped(m,m[i]);
        }
        if (stringMode) emit(m,c);
        i = i+1;
        count = count+1;
    }
    if (!stringMode && count != 1) fail(m,"expected one character");
    nextToken(m);
    if (!stringMode) return immediate(m,c);
    emit(m,0);
    patch(m,skip,m[Pc]);
    int at = jump(m,"488d05"); // lea rax,[rip+literal]
    patch(m,at,skip+4);
    return StringPtr;
}

int primary(int* m) {
    int c = m[m[Start]];
    if (digit(c)) return immediate(m,number(m));
    if (c == 34 || c == 39) return literal(m);
    if (eat(m,"(")) {
        int t = expression(m,1);
        need(m,")");
        return t;
    }
    if (eat(m,"-")) {
        checkType(m,loadValue(m,expression(m,12)),Integer);
        code(m,"f7d8");
        return Integer;
    }
    if (eat(m,"!")) {
        checkType(m,loadValue(m,expression(m,12)),Integer);
        code(m,"85c00f94c00fb6c0");
        return Integer;
    }
    if (eat(m,"new")) {
        need(m,"int");
        need(m,"[");
        intExpr(m);
        need(m,"]");
        // Reject negative/overflowing counts before converting elements to bytes.
        code(m,"3dffffff1f");
        int valid = jump(m,"0f86");
        code(m,"b901000000");
        runtime(m,0);
        patch(m,valid,m[Pc]);
        code(m,"89c1b8040000000fafc189c1"); // ecx = count * 4
        runtime(m,3);
        int allocated = jump(m,"4885c00f85");
        code(m,"b901000000");
        runtime(m,0);
        patch(m,allocated,m[Pc]);
        return ArrayPtr;
    }
    if (eat(m,"getchar")) {
        need(m,"(");
        need(m,")");
        return runtime(m,1);
    }
    if (eat(m,"putchar")) {
        need(m,"(");
        intExpr(m);
        need(m,")");
        code(m,"89c1");
        return runtime(m,2);
    }
    int s = lookup(m);
    if (!s) fail(m,"unknown name or expected expression");
    nextToken(m);
    if (m[s+2] == Constant) return immediate(m,m[s+3]);
    if (m[s+2] == Function) return invoke(m,s);
    int type = frameAddress(m,s);
    if (!eat(m,"[")) return type;
    type = loadValue(m,type);
    if (type == Integer) fail(m,"indexing a scalar");
    emit(m,80);
    intExpr(m);
    need(m,"]");
    code(m,"4863c059"); // sign extend index, restore base to rcx
    if (type == StringPtr) {
        code(m,"0fb60401");
        return Integer;
    }
    code(m,"488d0481");
    return Address+Integer;
}

int priority(int* m) {
    if (token(m,"||")) return 1;
    if (token(m,"&&")) return 2;
    if (token(m,"|")) return 3;
    if (token(m,"^")) return 4;
    if (token(m,"&")) return 5;
    if (token(m,"==") || token(m,"!=")) return 6;
    if (token(m,"<") || token(m,"<=") || token(m,">") || token(m,">=")) return 7;
    if (token(m,"<<") || token(m,">>")) return 8;
    if (token(m,"+") || token(m,"-")) return 9;
    if (token(m,"*") || token(m,"/") || token(m,"%")) return 10;
    return 0;
}

// The left operand is saved on the stack. Right operand is in EAX.
int binaryOp(int* m, int op, int rank, int pair) {
    code(m,"89c158");
    if (rank == 6 || rank == 7) {
        int cc = 148;
        if (op == 33) cc = 149;
        if (op == 60) cc = 156+pair*2;
        if (op == 62) cc = 159-pair*2;
        code(m,"39c80f");
        emit(m,cc);
        code(m,"c00fb6c0");
    } else if (op == 43) code(m,"01c8");
    else if (op == 45) code(m,"29c8");
    else if (op == 42) code(m,"0fafc1");
    else if (op == 38) code(m,"21c8");
    else if (op == 124) code(m,"09c8");
    else if (op == 94) code(m,"31c8");
    else if (op == 60) code(m,"d3e0");
    else if (op == 62) code(m,"d3f8");
    else {
        code(m,"99f7f9");
        if (op == 37) code(m,"89d0");
    }
    return Integer;
}

int enterParse(int* m) {
    m[Depth] = m[Depth]+1;
    if (m[Depth] > 192) fail(m,"nesting limit");
    return 0;
}

int expression(int* m, int level) {
    enterParse(m);
    int type = primary(m);
    int rank = priority(m);
    while (rank >= level) {
        checkType(m,loadValue(m,type),Integer);
        int op = m[m[Start]];
        int pair = m[Pos]-m[Start] == 2;
        nextToken(m);
        if (rank <= 2) {
            // test leaves EAX unmodified, so both paths share normalization.
            code(m,"85c0");
            int skip = 0;
            if (rank == 1) skip = jump(m,"0f85");
            else skip = jump(m,"0f84");
            checkType(m,loadValue(m,expression(m,rank+1)),Integer);
            patch(m,skip,m[Pc]);
            code(m,"85c00f95c00fb6c0");
        } else {
            emit(m,80);
            checkType(m,loadValue(m,expression(m,rank+1)),Integer);
            binaryOp(m,op,rank,pair);
        }
        type = Integer;
        rank = priority(m);
    }
    m[Depth] = m[Depth]-1;
    return type;
}

int assignTo(int* m, int lhs) {
    if (lhs < Address) fail(m,"assignment needs a writable target");
    emit(m,80);
    checkType(m,valueOf(m),lhs-Address);
    emit(m,89);
    if (lhs == Address+Integer) code(m,"8901");
    else code(m,"488901");
    return 0;
}

int statement(int* m);

int scopedBody(int* m) {
    int oldScope = m[Scope];
    int oldTop = m[Top];
    int oldSlots = m[Slots];
    m[Scope] = oldTop;
    statement(m);
    m[Scope] = oldScope;
    m[Top] = oldTop;
    m[Slots] = oldSlots;
    return 0;
}

int block(int* m) {
    need(m,"{");
    while (!eat(m,"}")) {
        if (!m[m[Start]]) fail(m,"missing closing brace");
        statement(m);
    }
    return 0;
}

int condition(int* m) {
    need(m,"(");
    intExpr(m);
    need(m,")");
    return jump(m,"85c00f84");
}

int statement(int* m) {
    enterParse(m);
    if (token(m,"{")) {
        int scope = m[Scope];
        int slots = m[Slots];
        m[Scope] = m[Top];
        block(m);
        m[Top] = m[Scope];
        m[Scope] = scope;
        m[Slots] = slots;
    } else if (eat(m,"if")) {
        int no = condition(m);
        scopedBody(m);
        if (eat(m,"else")) {
            int done = jump(m,"e9");
            patch(m,no,m[Pc]);
            scopedBody(m);
            patch(m,done,m[Pc]);
        } else patch(m,no,m[Pc]);
    } else if (eat(m,"while")) {
        int head = m[Pc];
        int done = condition(m);
        scopedBody(m);
        int back = jump(m,"e9");
        patch(m,back,head);
        patch(m,done,m[Pc]);
    } else if (eat(m,"return")) {
        intExpr(m);
        need(m,";");
        code(m,"c9c3");
    } else if (eat(m,"exit")) {
        need(m,"(");
        intExpr(m);
        need(m,")");
        need(m,";");
        code(m,"89c1");
        runtime(m,0);
    } else if (eat(m,"delete")) {
        need(m,"[");
        need(m,"]");
        checkType(m,valueOf(m),ArrayPtr);
        need(m,";");
        code(m,"4889c1");
        runtime(m,4);
    } else if (token(m,"int") || token(m,"const")) {
        int type = readType(m);
        m[Slots] = m[Slots]+1;
        if (m[Slots] > 256) fail(m,"frame exceeds 2048 bytes");
        if (m[Peak] < m[Slots]) m[Peak] = m[Slots];
        int s = bindName(m,type,-8*m[Slots]);
        if (eat(m,"=")) assignTo(m,frameAddress(m,s));
        need(m,";");
    } else if (!eat(m,";")) {
        int lhs = expression(m,1);
        if (eat(m,"=")) assignTo(m,lhs);
        need(m,";");
    }
    m[Depth] = m[Depth]-1;
    return 0;
}

// A prototype reserves a five-byte jump. Calls made before the definition
// land there; the body itself and all later calls use the final address.
int functionDef(int* m) {
    need(m,"int");
    int mainName = token(m,"main");
    int f = lookup(m);
    int fresh = !f;
    if (fresh) f = bindName(m,Function,m[Pc]);
    else {
        if (m[f+2] != Function || m[f+5]) fail(m,"duplicate definition");
        nextToken(m);
    }
    need(m,"(");
    m[Scope] = m[Top];
    int count = 0;
    int sig = 0;
    if (!token(m,")")) {
        int more = 1;
        while (more) {
            if (count == 12) fail(m,"too many parameters");
            int type = readType(m);
            bindName(m,type,0);
            sig = sig*4+type;
            count = count+1;
            more = eat(m,",");
        }
    }
    need(m,")");
    if (mainName && count) fail(m,"expected main() without parameters");
    if (!fresh && sig != m[f+4]) fail(m,"conflicting declaration");
    m[f+4] = sig;
    if (eat(m,";")) {
        if (fresh) jump(m,"e9");
    } else {
        if (!fresh) patch(m,m[f+3]+1,m[Pc]);
        m[f+3] = m[Pc];
        m[f+5] = 1;
        if (mainName) m[Entry] = m[Pc];
        int i = 0;
        while (i < count) {
            m[m[Scope]+i*Record+3] = 16+8*(count-i-1);
            i = i+1;
        }
        m[Slots] = 0;
        m[Peak] = 0;
        int frame = jump(m,"554889e54881ec");
        block(m);
        put32(m,frame,m[Peak]*8);
        code(m,"31c0c9c3");
    }
    m[Top] = m[Scope];
    m[Scope] = Symbols;
    return 0;
}

// m must be a new int[Arena] allocation; input starts at m[Source].
// Diagnostics terminate the process. Only main owns the arena on success.
int build(int* m, int length) {
    m[Start] = Source;
    if (length < 0 || length >= MaxSource) fail(m,"input too large");
    m[Source+length] = 0;
    m[Pos] = Source;
    if (length >= 3 && m[Source] == 239 && m[Source+1] == 187 && m[Source+2] == 191)
        m[Pos] = Source+3;
    m[Depth] = 0;
    m[Entry] = 0;
    m[Top] = Symbols;
    m[Scope] = Symbols;
    m[Pc] = Text;
    int entryCall = jump(m,"e8");
    code(m,"89c1");
    runtime(m,0);
    nextToken(m);
    while (m[m[Start]]) {
        if (eat(m,"#")) {
            need(m,"include");
            need(m,"<");
            if (!eat(m,"cstdio")) need(m,"cstdlib");
            need(m,">");
        } else if (eat(m,"using")) {
            need(m,"namespace");
            need(m,"std");
            need(m,";");
        } else if (eat(m,"const")) {
            need(m,"int");
            int s = bindName(m,Constant,0);
            need(m,"=");
            m[s+3] = number(m);
            need(m,";");
        } else functionDef(m);
    }
    if (!m[Entry]) fail(m,"missing int main()");
    int i = Symbols;
    while (i < m[Top]) {
        if (m[i+2] == Function && !m[i+5]) {
            m[Start] = m[i];
            fail(m,"missing function definition");
        }
        i = i+Record;
    }
    patch(m,entryCall,m[Entry]);
    return finishPE(m);
}

int hexDigit(int x) {
    if (x < 10) return 48+x;
    return 87+x;
}

int main() {
    int* m = new int[Arena];
    int n = 0;
    int c = getchar();
    while (c >= 0) {
        if (n >= MaxSource-1 || c == 0) {
            m[Start] = Source+n;
            fail(m,"source too long or contains NUL");
        }
        m[Source+n] = c;
        n = n+1;
        c = getchar();
    }
    int size = build(m,n);
    int i = 0;
    while (i < size) {
        int b = m[Image+i];
        if (putchar(hexDigit(b/16)) < 0 || putchar(hexDigit(b%16)) < 0) {
            delete[] m;
            return 2;
        }
        i = i+1;
    }
    delete[] m;
    return 0;
}
