from compiler.core.dsl import exact

from compiler.ostream98 import std as std_stream_type


"""Scratch block definitions: translation unit."""


from compiler.sb3 import *
from compiler import class_alias130 as aliases130

from compiler.core.dsl import (
    C,
    E,
    a,
    access,
    adv,
    anyof,
    b,
    digit,
    eat,
    fail,
    idx,
    index,
    ins,
    isT,
    loop,
    ok,
    one,
    t,
    take,
)

from compiler.core.scope import at, constid

from compiler.core.locals import disp

from compiler.core.assignment import nextT


proc(
    "启动代码",
    [
        C("分支", "call ", "e8", "fn:main/0"),
        *E("mov ecx, eax", "call exit"),
        C("定位", "containerFault"),
        ins("invalid operation exit code", "b903000000"),
        C("分支", "jmp ", "e9", "exitAligned"),
        C("定位", "inputEnd"),
        *E("xor ecx, ecx"),
        C("定位", "exitAligned"),
        ins("align nonreturning CRT call and reserve shadow space", "4883e4f04883ec20"),
        *E("call exit"),
    ],
)

proc(
    "编译单元",
    [
        # Lazy instances and overload candidates belong to this translation unit.
        # Reset every column together: token offsets belong to this unit only.
        # Each OBJ must instantiate its own classes, even with a shared header.
        clear("类模板名表"),
        clear("类模板次参表"),
        clear("类实例名"),
        clear("类实例首类型"),
        clear("类实例次类型"),
        clear("类原词"),
        clear("类原位"),
        clear("特化类124"),
        clear("特化起124"),
        clear("特化长124"),
        clear("特化词位124"),
        clear("特化词124"),
        clear("候选方法124"),
        clear("候选类124"),
        clear("候选位置124"),
        clear("候选返回124"),
        clear("候选静态124"),
        clear("待编方法124"),
        clear("下标类126"),
        C("清理返回127"),
        C("清理类名130"),
        C("清理对象131"),
        C("清理友元140"),
        clear("只读字符形参141"),
        clear("字符接口142"),
        C("清理类指针136"),
        clear("前置类135"),
        C("清理引用133"),
        clear("含对象132"),
        clear("路径索引132"),
        clear("引用键129"),
        clear("引用模式129"),
        clear("槽参数键134"),
        clear("槽参数限定134"),
        clear("只读指针参数"),
        clear("指针形参位置"),
        clear("回调名121"),
        clear("回调型121"),
        clear("回调符121"),
        setv("C链接深度", 0),
        loop(
            isT("<EOF>"),
            *choose(
                And(
                    eq(nextT, "::"),
                    Or(
                        gt(index("嵌套作用域", cat(t, "::", at(2))), 0),
                        gt(index("内枚举名", cat(t, "::", at(2))), 0),
                    ),
                ),
                [C("静态枚举定义")],
                And(eq(V("COFF开关"),1),And(isT("class"),eq(at(2),";"))),
                [C("前置声明135")],
                And(isT("extern"), exact(nextT, '"C"')),
                [*eat("extern", '"C"', "{"), inc("C链接深度")],
                And(isT("}"), gt(V("C链接深度"), 0)),
                [adv, inc("C链接深度", -1)],
                And(isT("struct"), eq(at(2), ";")),
                [C("前置结构声明")],
                And(isT("typedef"), And(eq(nextT, "struct"), Not(eq(at(3), "{")))),
                [C("C结构别名")],
                And(isT("typedef"), And(eq(nextT, "enum"), eq(at(2), "{"))),
                [C("C枚举别名")],
                And(
                    isT("struct"),
                    And(eq(at(2), "{"), Or(gt(V("C链接深度"), 0), And(eq(at(4), "("), eq(at(5), "*")))),
                ),
                [adv, C("C结构布局", t, 0)],
                And(
                    gt(V("C链接深度"), 0),
                    Or(
                        gt(index("类型别名表", t), 0),
                        And(anyof(t, ["void", "bool", "int", "unsigned", "size_t"]), eq(at(2), "(")),
                    ),
                ),
                [C("C函数原型")],
                And(gt(V("C链接深度"), 0), Not(anyof(t, ["typedef", "extern", "#", "struct"]))),
                [fail("E1036 该声明需要 C 链接支持")],
                And(
                    isT("#"),
                    And(
                        eq(nextT, "include"),
                        And(
                            eq(at(2), "<"),
                            And(anyof(at(3), ["string", "limits", "stdint", "stddef"]), eq(at(4), ".")),
                        ),
                    ),
                ),
                [inc("游标", 4), *eat(".", "h", ">")],
                Or(isT('wchar_t'),And(isT('const'),eq(nextT,'wchar_t'))),[C('宽字符函数')],
                And(isT("long"), eq(nextT, "long")),
                [adv, C("函数", nextT, "i64")],
                isT("unsigned"),
                [C("无符号类型")],
                Or(
                    And(isT("char"), And(eq(nextT, "*"), eq(at(3), "("))),
                    And(isT("const"), And(eq(nextT, "char"), And(eq(at(2), "*"), eq(at(4), "(")))),
                ),
                [C("字符返回函数")],
                And(isT('u8'),eq(nextT,'*')),[adv,C('函数',nextT,'pbyte109')],
                And(eq(V("COFF开关"),1), Or(anyof(t,["alignas","__declspec","__attribute__"]),
                    Or(And(isT("const"),Or(eq(at(3),"["),eq(at(4),"["))),
                       And(anyof(t,["extern","static"]),And(eq(nextT,"const"),Or(eq(at(4),"["),eq(at(5),"["))))))),
                [C("只读表声明")],
                And(anyof(t,["const","constexpr"]),Or(And(eq(nextT,"unsigned"),Or(eq(at(3),"="),eq(at(4),"="))),And(eq(at(3),"="),eq(item("类型别名签名",index("类型别名表",nextT)),"unsigned int")))),
                [C("常式整数声明")],
                And(isT("static"),And(anyof(nextT,["const","constexpr"]),Or(And(eq(at(2),"unsigned"),Or(eq(at(4),"="),eq(at(5),"="))),And(eq(at(4),"="),eq(item("类型别名签名",index("类型别名表",at(2))),"unsigned int"))))),
                [C("常式整数声明")],
                And(isT('static'),eq(nextT,'const')),[C('文件整常量')],
                isT("UINT_PTR"),[C("函数",nextT,"u64")],
                isT("LPWSTR"),[C("函数",nextT,"wrw108")],
                std_stream_type("ostream"),
                [C("输出流函数")],
                isT("inline"),
                [adv],
                And(eq(V("COFF开关"), 1), gt(index("文本向量别名", t), 0)),
                [C("函数", nextT, "sret89")],
                And(
                    eq(V("COFF开关"), 1),
                    And(isT("std"), And(anyof(at(2), ["fstream", "string"]), eq(at(4), "("))),
                ),
                [inc("游标", 2), C("函数", nextT, t)],
                *aliases130.top_cases,
                And(isT("using"), eq(at(2), "=")),
                [adv, C("定义向量别名", t)],
                And(isT("typedef"), Not(eq(nextT, "struct"))),
                [C("登记类型别名")],
                gt(index("类型别名表", t), 0),
                [C("标量别名使用")],
                And(isT("typedef"), eq(nextT, "struct")),
                [inc("游标", 2), setv("记录别名结束", t), C("字段定义", t), setv("记录别名结束", "")],
                And(
                    And(
                        anyof(t, ["void", "int", "bool", "char", "double"]), gt(index("记录名", nextT), 0)
                    ),
                    And(eq(at(2), "::"), eq(at(4), "(")),
                ),
                [C("记录外置方法", nextT, cat(nextT, "::", at(3)), t)],
                And(
                    eq(V("COFF开关"), 1),
                    And(
                        isT("int"),
                        And(eq(at(2), "::"), gt(index("静态成员名", cat(nextT, "::", at(3))), 0)),
                    ),
                ),
                [C("静态成员定义", cat(nextT, "::", at(3)))],
                isT("template"),
                [C("登记函数模板")],
                And(gt(index("类名", t), 0), And(eq(nextT, "&"), And(eq(at(2), t), eq(at(3), "::")))),
                [inc("游标", 2), setv("类外返回", "self_ref"), C("定义分派", t, at(2))],
                And(isT("int"), And(eq(nextT, "&"), eq(at(3), "::"))),
                [inc("游标", 2), setv("类外返回", "iref_rw"), C("定义分派", t, at(2))],
                And(isT("const"), And(eq(nextT, "int"), And(eq(at(2), "&"), eq(at(4), "::")))),
                [inc("游标", 3), setv("类外返回", "iref_ro"), C("定义分派", t, at(2))],
                isT("LRESULT"),
                [adv, C("函数", nextT, "LRESULT")],
                And(
                    eq(V("COFF开关"), 1),
                    Or(
                        isT("extern"),
                        And(anyof(t, ["int", "double", "char", "bool"]), anyof(at(2), [";", "="])),
                    ),
                ),
                [C("导出数据")],
                And(isT("#"), anyof(nextT, ["ifndef", "define", "endif"])),
                [C("保护宏")],
                And(isT("constexpr"), eq(at(3), "::")),
                [inc("游标", 5), take(";")],
                And(isT("std"), anyof(at(2), ["string", "vector"])),
                [C("标准返回类型"), C("定义分派", t, at(2))],
                And(isT("std"), eq(item("Token", plus(idx, 2)), "array")),
                [C("定长类型"), C("定长函数", t)],
                And(isT("const"), eq(nextT, "std")),
                [C("定长全局")],
                Or(
                    And(isT("std"), eq(item("Token", plus(idx, 2)), "optional")),
                    Or(
                        And(gt(index("类名", t), 0), eq(nextT, "::")),
                        And(gt(index("类名", nextT), 0), eq(item("Token", plus(idx, 2)), "::")),
                    ),
                ),
                [C("类外定义")],
                isT("namespace"),
                [adv, If(Not(isT("{")), [adv]), take("{"), inc("命名深度")],
                And(isT("}"), gt(V("命名深度"), 0)),
                [adv, inc("命名深度", -1)],
                isT("enum"),
                [C("枚举声明")],
                isT("class"),
                [adv, C("声明类", t)],
                And(isT("constexpr"), gt(index("枚举名", nextT), 0)),
                [adv, C("函数", nextT, t)],
                gt(index("枚举名", t), 0),
                [C("函数", nextT, t)],
                isT("#"),
                [
                    *eat("#", "include", "<"),
                    If(
                        anyof(
                            t,
                            [
                                "stddef",
                                "new",
                                "iostream",
                                "stdlib",
                                "cstdio",
                                "cstring",
                                "cmath",
                                "cstdlib",
                                "ctime",
                                "algorithm",
                                "vector",
                                "stdexcept",
                                "iomanip",
                                "limits",
                                "list",
                                "numeric",
                                "set",
                                "cstddef", "string",
                                "cctype",
                                "array",
                                "optional",
                                "fstream",
                                "sstream",
                                "utility",
                                "time",
                                "conio",
                                "windows",
                            ],
                        ),
                        [
                            If(isT("windows"), [C("窗口常量")]),
                            If(
                                anyof(t, ["conio", "windows", "time", "stdlib", "stddef"]),
                                [adv, *eat(".", "h")],
                                [adv],
                            ),
                        ],
                        [fail("不支持此头文件")],
                    ),
                    take(">"),
                ],
                isT("using"),
                [
                    adv,
                    If(
                        isT("namespace"),
                        [adv, adv],
                        [
                            *eat("std", "::"),
                            If(
                                Not(
                                    anyof(
                                        t,
                                        [
                                            "cout",
                                            "cin",
                                            "endl",
                                            "string",
                                            "vector",
                                            "cerr",
                                            "ifstream",
                                            "ofstream",
                                            "getline",
                                        ],
                                    )
                                ),
                                [fail("E881 不支持该 using 声明")],
                            ),
                            adv,
                        ],
                    ),
                    take(";"),
                ],
                isT("struct"),
                [C("记录定义")],
                And(isT("const"), eq(nextT, "string")),
                [
                    adv,
                    add("静态声明", idx),
                    loop(isT(";"), If(isT("<EOF>"), [fail("缺少分号")]), adv),
                    adv,
                ],
                anyof(t, ["constexpr", "const"]),
                [C("全局整常量")],
                Or(
                    gt(index("类名", t), 0),
                    Or(
                        gt(index("记录名", t), 0),
                        anyof(t, ["int", "char", "void", "bool", "string", "short", "double", "u32", "u64", "i64", "u8"]),
                    ),
                ),
                [C("函数", nextT, t)],
                [fail("需要函数或头文件")],
            ),
        ),
        If(gt(V("C链接深度"), 0), [fail("E1037 未闭合的 extern C")]),
        If(ok, [C("生成模板队列", idx)]),
        If(ok, [C("生成成员实例队列", idx)]),
        If(And(ok, gt(size("候选方法124"),0)), [C("生成方法队列124", idx)]),
        take("<EOF>"),
    ],
)


status = lambda s: setv("状态", s)

proc(
    "编译",
    [
        status("分词中"),
        C("分词"),
        If(
            ok,
            [
                status("生成 x64"),
                setv("RVA", 8192),
                If(Not(eq(V("模式"), "object")), [*E("sub rsp, 40"), C("启动代码")]),
                C("编译单元"),
            ],
        ),
    ],
)

proc(
    "全局整常量",
    [
        adv,
        take("int"),
        If(gt(constid(t), 0), [fail("常量重复")]),
        add("常量名", t),
        adv,
        take("="),
        If(Not(one(char(t), digit)), [fail("仅支持十进制整常量")]),
        add("常量值", t),
        adv,
        take(";"),
    ],
)

proc(
    "内建函数",
    [
        adv,
        take("("),
        C("表达式"),
        *choose(
            eq(a, "abs"),
            [*E("pop rax"), ins("abs eax", "9931d029d0")],
            anyof(a, ["max", "min"]),
            [
                take(","),
                C("表达式"),
                *E("pop rcx", "pop rax", "cmp eax, ecx"),
                If(eq(a, "max"), [ins("cmovl eax,ecx", "0f4cc1")], [ins("cmovg eax,ecx", "0f4fc1")]),
            ],
            [fail("不支持的 std 函数")],
        ),
        take(")"),
        *E("push rax"),
        setv("结果类型", "int"),
    ],
    "值",
)

proc(
    "数组初值",
    [
        take("{"),
        access("address", a),
        ins("mov rdx,rax", "4889c2"),
        C("立即数", arg("容量")),
        ins("zero elements", "4889c131c089448afce2fa"),
        setv("初值索引", 0),
        loop(
            isT("}"),
            If(isT("{"), [adv]),
            If(Not(lt(V("初值索引"), arg("容量"))), [fail("数组初值过多")]),
            C("表达式"),
            access("address", a),
            C("小端32", mul(V("初值索引"), 4)),
            ins("pop rcx; store array initializer", disp("598988")),
            inc("初值索引"),
            If(And(eq(item("维数", a), 2), isT("}")), [adv]),
            If(Not(isT("}")), [take(",")]),
        ),
        take("}"),
    ],
    "值",
    "容量",
)

proc(
    "写元素",
    [
        If(
            anyof(b, ["++", "--"]),
            [*E("pop rax"), If(eq(b, "++"), [ins("inc [rax]", "ff00")], [ins("dec [rax]", "ff08")]), adv],
            [
                If(
                    Not(anyof(b, ["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^="])),
                    [fail("需要数组赋值")],
                ),
                If(Not(eq(b, "=")), [ins("load saved element", "488b04248b0050")]),
                adv,
                C("表达式"),
                C("整型写入运算", "int", b),
                *E("pop rax", "pop rcx"),
                ins("store element", "8901"),
            ],
        )
    ],
    "操作",
)
