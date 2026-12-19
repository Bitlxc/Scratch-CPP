from compiler.core.dsl import sym

"""Scratch block definitions: atoms."""

from compiler.sb3 import *
from compiler import char_store137 as stores137
from compiler import class_alias130 as aliases130

from compiler.core.dsl import (
    C,
    E,
    access,
    adv,
    anyof,
    digit,
    eat,
    exact,
    fail,
    idx,
    index,
    ins,
    isT,
    label,
    letter,
    one,
    quote,
    slot,
    t,
    take,
)

from compiler.core.windows import apis

from compiler.core.scope import at, constid, nextT


# Only fold decimal int literals; floats, names, calls and overloaded expressions use the usual path.

proc(
    "一元负号",
    [
        If(
            And(
                eq(V("模式"), "single"),
                And(
                    Not(eq(V("关闭优化"), 1)),
                    And(
                        one(char(t), digit),
                        And(
                            Not(has(t, ".")),
                            And(one(char(t, length(t)), digit), Not(anyof(char(t, 2), ["x", "b"]))),
                        ),
                    ),
                ),
            ),
            [
                If(has(t, "ll"), [C("宽字面量", t), *E("pop rax"), ins("neg rax", "48f7d8"), *E("push rax"), setv("结果类型", "i64"), adv], [
                    If(
                        Or(gt(t, 2147483647), And(gt(length(t), 1), eq(char(t), "0"))),
                        [fail("仅支持 int 范围的十进制常数")],
                    ),
                    C("立即数", minus(0, t)),
                    *E("push rax"),
                    setv("结果类型", "int"),
                    inc("负常量折叠"),
                    adv,
                ]),
            ],
            [
                C("原子"),
                If(
                    eq(V("结果类型"), "double"),
                    [ins("toggle double sign", "8174240400000080")],
                    If(anyof(V("结果类型"), ["u64", "i64"]), [*E("pop rax"), ins("neg rax", "48f7d8"), *E("push rax")], E("pop rax", "neg eax", "push rax")),
                ),
            ],
        )
    ],
)


from compiler.ostream98 import atom_cases

from compiler.static96 import install_static96

from compiler.nested97 import install_nested97

from compiler.core.scope import at, nextT

from compiler.core.dsl import *


from compiler.callback121 import install_callbacks
callback_cases = install_callbacks(globals())
from compiler.user32_138 import cases as win_casts138
from compiler.size123 import install_size_casts
size_cast_cases = install_size_casts(globals())
static_cases = install_static96(globals())

nested97 = install_nested97(globals())

proc(
    "原子节点",
    choose(
        stores137.post,[C("查变量",t),C("字符旧地址137",slot)],
        And(eq(nextT, "("), gt(index("字符接口142", cat(V("当前类"), "::", t)), 0)),
        [C("隐式调用")],
        *win_casts138,
        *size_cast_cases,
        And(isT("sizeof"), eq(nextT, "(")),
        [C("C类型大小")],
        And(isT("("), And(eq(nextT, "unsigned"), Or(eq(at(2), ")"), eq(at(2), "int")))),
        [inc("游标", 2), If(isT("int"), [adv]), take(")"), C("原子"), If(anyof(V("结果类型"),["i64","u64"]),[ins("truncate unsigned", "5889c050")]),setv("结果类型", "u32")],
        And(isT("&"), And(eq(item("类型", index(sym, nextT)), "cstr"), Not(eq(at(2), "[")))),
        [C("只读指针取址")],
        And(exact(t, "L"), Or(exact(char(nextT), quote), exact(char(nextT), "'"))),
        [C("UTF16常量108")],
        And(isT("&"), eq(item("类型", index(sym, nextT)), "wro108")),
        [C("宽指针取址")],
        And(isT("("), And(eq(nextT, "unsigned"), eq(at(2), "char"))),
        [*eat("(", "unsigned", "char", ")"), C("原子"), C("字节截断")],
        And(
            isT("("),
            And(eq(at(2), ")"), eq(item("类型别名签名", index("类型别名表", nextT)), "unsigned char")),
        ),
        [inc("游标", 3), C("原子"), C("字节截断")],
        And(eq(nextT, "("), eq(item("类型别名签名", index("类型别名表", t)), "unsigned char")),
        [C("字节转换")],
        And(isT("("), And(eq(nextT, "wchar_t"), eq(at(2), ")"))),
        [inc("游标", 3), C("原子"), C("宽字符转换111")],
        And(isT("wchar_t"), eq(nextT, "(")),
        [adv, take("("), C("表达式"), take(")"), C("宽字符转换111")],
        And(isT("static_cast"), eq(at(2), "wchar_t")),
        [*eat("static_cast", "<", "wchar_t", ">", "("), C("表达式"), take(")"), C("宽字符转换111")],
        And(
            isT("("),
            And(
                eq(at(2), ")"),
                anyof(
                    item("类型别名签名", index("类型别名表", nextT)),
                    ["int", "unsigned int", "unsigned long long", "long long"],
                ),
            ),
        ),
        [C("别名转换111", item("类型别名签名", index("类型别名表", nextT)))],
        And(anyof(t,["++","--"]),anyof(item("类型",index(sym,nextT)),["int","u32","u64","i64"])),
        [C("前置整数更新113",t)],
        And(anyof(t,["++","--"]),anyof(item("类型",index(sym,nextT)),["cp80","cstr","pbyte109","robyte113","wrw108","wro108"])),
        [C("前移指针113",t)],
        And(anyof(nextT, ["++", "--"]), anyof(item("类型", index(sym, t)), ["cp80", "cstr", "pbyte109", "robyte113", "wrw108", "wro108"])),
        [C("指针后移111")],
        *callback_cases,
        *atom_cases,
        *static_cases,
        nested97,
        [C("嵌套枚举值")],
        And(isT("stoi"), eq(nextT, "(")),
        [inc("标签号"), C("十进制取整", label)],
        And(isT("std"), eq(at(2), "find")),
        [inc("标签号"), C("查找向量元素", label)],
        And(isT("std"), anyof(at(2), ["isalpha", "isdigit"])),
        [inc("游标", 2), C("区域字符分类", t)],
        And(eq(V("COFF开关"), 1), gt(index("静态成员名", cat(V("当前类"), "::", t)), 0)),
        [C("静态成员取值", cat(V("当前类"), "::", t))],
        And(eq(nextT, "::"), gt(index("静态成员名", cat(t, "::", at(2))), 0)),
        [inc("游标", 2), C("静态成员取值", cat(item("Token", minus(idx, 2)), "::", t))],
        anyof(t, ["EXIT_FAILURE", "EXIT_SUCCESS"]),
        [C("立即数", eq(t, "EXIT_FAILURE")), *E("push rax"), adv],
        Or(
            And(isT("string"), eq(nextT, "::")),
            And(isT("std"), And(eq(at(2), "string"), eq(at(4), "npos"))),
        ),
        [If(isT("std"), eat("std", "::")), *eat("string", "::", "npos"), ins("npos", "b8ffffffff50")],
        Or(isT("atoi"), And(isT("std"), eq(at(2), "atoi"))),
        [inc("标签号"), C("十进制文本", label)],
        isT("getline"),
        [inc("标签号"), C("读整行", label)],
        And(isT("("), And(eq(nextT, "char"), eq(at(2), ")"))),
        [
            inc("游标", 3),
            C("原子"),
            *E("pop rax", "movzx eax, al", "push rax"),
            setv("结果类型", "char"),
        ],
        exact(t, "EOF"),
        [adv, *E("xor eax, eax"), ins("EOF", "83e801"), *E("push rax")],
        And(isT("std"), And(eq(nextT, "::"), anyof(at(2), ["strlen", "strcmp", "strcpy", "strcat"]))),
        [inc("游标", 2), C("字串库调用", t)],
        And(anyof(t, ["int", "double", "char"]), eq(nextT, "(")),
        [C("数值构造", t)],
        Or(And(isT("cin"), eq(nextT, ".")), And(isT("std"), eq(at(2), "cin"))),
        [C("读取输入字节")],
        And(isT("("), eq(nextT, "BITMAPINFO")),
        [*eat("(", "BITMAPINFO", "*", ")"), C("原子")],
        And(anyof(t, list(apis)), eq(nextT, "(")),
        [C("窗口调用", t)],
        isT("MessageBoxA"),
        [C("消息框")],
        And(one(char(t), digit), has(t, ".")),
        [C("浮点常量", t), adv],
        And(gt(index("表名113",t),0),eq(index(sym,t),0)),
        [C("读取只读表",index("表名113",t))],
        And(eq(V("COFF开关"), 1), gt(index("外部变量", t), 0)),
        [C("全局取值", t), adv],
        # A cast changes the stream overload even when the bits are unchanged.
        And(isT("("), And(eq(nextT, "int"), eq(at(2), ")"))),
        [
            inc("游标", 3), C("原子"),
            If(anyof(V("结果类型"), ["i64", "u64"]), [ins("truncate to int", "5889c050")]),
            If(eq(V("结果类型"), "double"), [C("标量转换", "int")]),
            setv("结果类型", "int"),
        ],
        And(
            isT("("),
            And(
                eq(at(2), ")"),
                Or(gt(index("枚举名", nextT), 0), eq(nextT, "HMENU")),
            ),
        ),
        [inc("游标", 3), C("原子")],
        isT("~"),
        [
            adv,
            C("原子"),
            *E("pop rax", "not eax", "push rax"),
            If(Not(eq(V("结果类型"), "u32")), [setv("结果类型", "int")]),
        ],
        anyof(t, ["_kbhit", "_getch"]),
        [C("按键函数", t)],
        isT("nullptr"),
        [adv, *E("xor eax, eax", "push rax"), setv("目标限定",0), setv("结果类型", "ptr")],
        isT("NULL"),
        [adv, *E("xor eax, eax", "push rax")],
        isT("static_cast"),
        [adv, take("<"), C("简单转换", t)],
        gt(index("全局数组", t), 0),
        [C("全局读取", index("全局数组", t))],
        And(eq(nextT, "::"), aliases130.known(t)),
        [C("类名展开130", V("游标")), C("原子")],
        eq(nextT, "::"),
        [C("限定值")],
        And(eq(nextT, "("), gt(index("成员名", cat(V("当前类"), "::", t)), 0)),
        [C("隐式调用")],
        isT("this"),
        [C("显式自身")],
        eq(char(t), quote),
        [C("字符串常量", t), ins("push string", "52"), setv("结果类型", "string"), adv],
        And(isT("&"), And(gt(index("类名",item("类型",index(sym,nextT))),0),anyof(at(2),[";",",",")"]))),
        [adv,C("对象取址133")],
        isT("&"),
        [
            adv,
            C("查变量", t),
            If(
                has(item("类型", slot), "rptr:"),
                [C("取记录地址", slot)],
                [
                    If(
                        anyof(item("类型", slot), ["WNDCLASSA", "MSG", "PAINTSTRUCT"]),
                        [access("reference", slot), *E("push rax"), adv, setv("结果类型", "ptr")],
                        [adv, C("整数左值地址", slot)],
                    )
                ],
            ),
        ],
        And(
            And(isT("*"), eq(nextT, "this")),
            Or(has(V("函数标记"), "::operator#"), eq(V("本函数返回"), "self_ref")),
        ),
        [*eat("*", "this"), ins("return this reference", "ff75f8"), setv("结果类型", V("当前类"))],
        isT("*"),
        [adv, C("原子"), If(eq(V("结果类型"), "vptr"), [fail("E1174 void* 不可直接解引用")]), *E("pop rax"), C("解引用指针"), *E("push rax")],
        isT("new"),
        [If(eq(nextT, "double"), [C("新浮点数组")], [C("新整数")])],
        anyof(t, ["isalpha", "tolower", "toupper"]),
        [C("字符函数", t)],
        isT("std"),
        [*eat("std", "::"), C("内建函数", t)],
        And(gt(index("文件常量表", t), 0), eq(index(sym, t), 0)),
        [C("读取文件常量")],
        gt(constid(t), 0),
        [C("立即数", item("常量值", constid(t))), *E("push rax"), adv],
        isT("true"),
        [C("立即数", 1), *E("push rax"), setv("结果类型", "bool"), adv],
        isT("false"),
        [C("立即数", 0), *E("push rax"), setv("结果类型", "bool"), adv],
        eq(char(t), "'"),
        [C("字符常量")],
        anyof(t, ["sin", "cos", "sqrt", "tan"]),
        [C("数学函数", t)],
        isT("rand"),
        [
            *eat("rand", "(", ")"),
            *E("save and align stack", "call rand", "restore stack", "push rax"),
        ],
        isT("time"),
        [
            *eat("time", "("),
            If(isT("NULL"), [adv], [take("0")]),
            take(")"),
            *E("save and align stack", "xor ecx, ecx", "call _time64", "restore stack", "push rax"),
        ],
        isT("("),
        [adv, C("表达式"), take(")"), C("括号类后缀")],
        isT("-"),
        [adv, C("一元负号")],
        isT("+"),
        [adv, C("原子")],
        isT("!"),
        [
            adv,
            C("原子"),
            C("条件标志"),
            *E("sete al", "movzx eax, al", "push rax"),
            setv("结果类型", "bool"),
        ],
        And(
            one(char(t), digit),
            Or(one(char(t, length(t)), "uUlL"), And(exact(char(t), "0"), gt(length(t), 1))),
        ),
        [
            If(
                has(t, "ll"),
                [C("宽字面量", t)],
                [
                    If(
                        And(exact(char(t), "0"), And(gt(length(t), 1), Not(has(t, "u")))),
                        [C("无后缀非十进制", t)],
                        [C("整数常量105", t)],
                    )
                ],
            )
        ],
        one(char(t), digit),
        [
            If(
                Or(gt(t, 2147483647), And(gt(length(t), 1), eq(char(t), "0"))),
                [fail("仅支持 int 范围的十进制常数")],
            ),
            *E(C("立即数", t), "push rax"),
            adv,
        ],
        And(one(char(t), letter), Or(eq(nextT, "("), And(eq(nextT, "<"), gt(index("模板名", t), 0)))),
        [C("调用", t)],
        [C("查变量", t), adv, C("取变量", slot)],
    ),
)
