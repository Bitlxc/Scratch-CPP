"""Small borrowed output stream ABI. Values are offsets into the CRT stream table.

The selected stream stays below the operand stack during insertion. Width applies
only to the following field; generated printf formats never contain user text.
"""

from compiler.sb3 import *
from compiler.core.dsl import *
from compiler.core.scope import at, nextT

kind = V("结果类型")
width = V("流宽度")
side = V("流方向")
ref = "outref98"
ptr = "outptr98"


def std(name):
    return Or(isT(name), And(isT("std"), And(eq(nextT, "::"), eq(at(2), name))))


def local(token, ty):
    return And(gt(index(sym, token), 0), eq(item("类型", index(sym, token)), ty))


def check(ty):
    return If(Not(eq(kind, ty)), [fail("E981 输出流类型不匹配")])


def skip_std():
    return If(isT("std"), eat("std", "::"))


proc(
    "标准流值",
    [
        skip_std(),
        If(isT("cerr"), [C("立即数", 96)], [C("立即数", 48)]),
        adv,
        *E("push rax"),
        setv("结果类型", ref),
    ],
)
proc(
    "输出流声明",
    [
        skip_std(),
        take("ostream"),
        If(Not(anyof(t, ["&", "*"])), [fail("E980 输出流必须为引用或指针")]),
        If(isT("*"), [adv, C("绑定", ptr, 0)], [adv, C("绑定", ref, 0)]),
        take("="),
        C("表达式"),
        check(item("类型", size(sym))),
        *E("pop rax"),
        access("wide", size(sym)),
        take(";"),
    ],
)
proc("输出流解引用", [adv, C("原子"), check(ptr), setv("结果类型", ref)])
proc("输出流取址", [adv, C("原子"), check(ref), setv("结果类型", ptr)])
proc(
    "输出流形参",
    [
        adv,
        If(
            isT("&"),
            [adv, append("签名", "_" + ref), C("绑定", ref, 1)],
            [take("*"), append("签名", "_" + ptr), C("绑定", ptr, 1)],
        ),
    ],
)
# Keep the stream offset for the next insertion. Windows x64: rcx=FILE*, rdx=format, r8=value.
proc(
    "流写出值",
    [
        C("字面量编码", cat('"%', side, width, a, '"')),
        C("小端32", math("divide")(length(V("串编码")), 2)),
        ins("skip stream format", cat("e9", V("小端"))),
        setv("流格式地址", V("RVA")),
        C("追加机器码", V("串编码")),
        C("相对寻址", "stream format", "488d15", V("流格式地址")),
        ins("preserve format", "52"),
        *E("save and align stack", "call __iob_func", "restore stack"),
        ins("stream arguments", "5a415859514801c1"),
        *E("save and align stack", "call fprintf", "restore stack"),
        setv("流宽度", ""),
    ],
    "值",
)
proc(
    "流宽度设置",
    [
        adv,
        take("("),
        If(
            Or(Not(one(char(t), digit)), Or(has(t, "."), gt(t, 4096))),
            [fail("E982 setw 需要 0 到 4096 的整数字面量")],
        ),
        If(eq(t, 0), [setv("流宽度", "")], [setv("流宽度", t)]),
        adv,
        take(")"),
    ],
)
proc(
    "流插入一项",
    [
        take("<<"),
        If(And(isT("std"), anyof(at(2), ["left", "right", "setw", "endl"])), eat("std", "::")),
        *choose(
            isT("left"),
            [adv, setv("流方向", "-")],
            isT("right"),
            [adv, setv("流方向", "")],
            isT("setw"),
            [C("流宽度设置")],
            isT("endl"),
            [adv, C("立即数", 10), *E("push rax"), C("流写出值", "c")],
            [
                C("加减"),
                *choose(
                    anyof(kind, ["string", "cstr", "cp80"]),
                    [C("流写出值", "s")],
                    eq(kind, "char"),
                    [C("流写出值", "c")],
                    Or(anyof(kind, ["int", "bool"]), gt(index("内枚举名", kind), 0)),
                    [C("流写出值", "d")],
                    [fail("E983 不支持该输出流操作数")],
                ),
            ],
        ),
    ],
)
proc(
    "流插入链",
    [
        check(ref),
        setv("流方向", ""),
        setv("流宽度", ""),
        loop(Not(isT("<<")), C("流插入一项")),
        *E("pop rax"),
    ],
)
proc("流语句", [C("原子"), C("流插入链"), take(";")])
proc(
    "输出流函数",
    [
        skip_std(),
        take("ostream"),
        If(Not(isT("&")), [fail("E980 返回输出流需要引用")]),
        C("函数", nextT, ref),
    ],
)
stream = Or(std("cout"), std("cerr"))
atom_cases = [
    stream,
    [C("标准流值")],
    And(isT("*"), local(nextT, ptr)),
    [C("输出流解引用")],
    And(
        isT("&"),
        Or(
            anyof(nextT, ["cout", "cerr"]),
            Or(local(nextT, ref), And(eq(nextT, "std"), anyof(at(3), ["cout", "cerr"]))),
        ),
    ),
    [C("输出流取址")],
]
statement_cases = [
    std("ostream"),
    [C("输出流声明")],
    And(isT("*"), local(nextT, ptr)),
    [C("流语句")],
    And(local(t, ref), eq(nextT, "<<")),
    [C("流语句")],
    And(eq(nextT, "::"), And(eq(at(3), "("), gt(index("静态方法键", cat(t, "::", at(2))), 0))),
    [C("原子"), If(isT(";"), E("pop rax"), [C("流插入链")]), take(";")],
    And(
        stream,
        Or(
            anyof(at(2), ["left", "right", "setw"]),
            Or(anyof(at(4), ["left", "right", "setw"]), anyof(at(6), ["left", "right", "setw"])),
        ),
    ),
    [C("流语句")],
]
