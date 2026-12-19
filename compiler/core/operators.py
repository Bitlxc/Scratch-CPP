"""Scratch block definitions: operators."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, adv, anyof, b, codes, end, fail, idx, index, isT, label, loop, q, t
from compiler.core.pointers import intpointer

calc = {
    "&": ["and eax, ecx"],
    "|": ["or eax, ecx"],
    "^": ["xor eax, ecx"],
    "<<": ["shl eax, cl"],
    ">>": ["sar eax, cl"],
    "+": ["add eax, ecx"],
    "-": ["sub eax, ecx"],
    "*": ["imul eax, ecx"],
    "/": ["cdq", "idiv ecx"],
    "%": ["cdq", "idiv ecx", "mov eax, edx"],
}
for k, cc in zip(["<", "<=", ">", ">=", "==", "!="], ["l", "le", "g", "ge", "e", "ne"]):
    name = "set" + cc + " al"
    ccnum = int(codes[name][2:4], 16) - 16
    calc[k] = ["cmp eax, ecx", C("比较结果", name, codes[name], f"0f{ccnum:02x}", f"0f{ccnum ^ 1:02x}")]
proc(
    "二元运算",
    [
        If(
            anyof(b, ["<", ">", "<=", ">=", "==", "!="]),
            [setv("结果类型", "bool")],
            [setv("结果类型", "int")],
        ),
        C("直接整数运算", b),
        If(
            eq(V("已运算"), 1),
            [
                *choose(
                    *[
                        v
                        for k, lines in calc.items()
                        if lines[0] == "cmp eax, ecx"
                        for v in (eq(b, k), E(*lines[1:]))
                    ],
                    [],
                )
            ],
            [
                *E("pop rcx", "pop rax"),
                *choose(
                    *[v for k, lines in calc.items() for v in (eq(b, k), E(*lines))],
                    [fail("不支持的运算符")],
                ),
            ],
        ),
        *E("push rax"),
    ],
    "操作",
)
prev = "原子"
for name, ops in [
    ("乘除", ["*", "/", "%"]),
    ("加减", ["+", "-"]),
    ("移位", ["<<", ">>"]),
    ("比较", ["<", ">", "<=", ">="]),
    ("相等", ["==", "!="]),
    ("按位与", ["&"]),
    ("按位异或", ["^"]),
    ("按位或", ["|"]),
]:
    proc(
        name,
        [
            C(prev),
            loop(
                Not(anyof(t, ops)),
                add("运算词栈", idx),
                add("算符", t),
                add("左值类型", V("结果类型")),
                add("左限定", V("目标限定")),
                adv,
                C(prev),
                If(Or(eq(item("左值类型"),"vptr"),eq(V("结果类型"),"vptr")),
                [C("比较无型指针",item("左值类型"),item("算符"))],
                [If(
                    Or(gt(index("类名", item("左值类型")), 0), gt(index("类名", V("结果类型")), 0)),
                    [C("类二元运算", item("左值类型"), item("算符"))],
                    [
                        If(
                            And(
                                anyof(item("算符"), ["+", "-"]),
                                Or(intpointer(item("左值类型")), intpointer(V("结果类型"))),
                            ),
                            [C("指针算术", item("左值类型"), item("算符"))],
                            [
                                If(
                                    gt(index("记录名", item("左值类型")), 0),
                                    [C("二元记录运算", item("左值类型"), item("算符"))],
                                    [
                                        If(
                                            eq(item("左值类型"), "string"),
                                            [
                                                If(
                                                    eq(item("算符"), "+"),
                                                    [C("拼接")],
                                                    [C("字符串比较", item("算符"))],
                                                )
                                            ],
                                            [
                                                If(
                                                    Or(
                                                        eq(item("左值类型"), "double"),
                                                        eq(V("结果类型"), "double"),
                                                    ),
                                                    [
                                                        C(
                                                            "浮点运算",
                                                            item("算符"),
                                                            item("左值类型"),
                                                            V("结果类型"),
                                                        )
                                                    ],
                                                    [
                                                        If(
                                                            Or(
                                                                anyof(
                                                                    item("左值类型"),
                                                                    ["argv84", "roargv89", "sit89"],
                                                                ),
                                                                anyof(
                                                                    V("结果类型"),
                                                                    ["argv84", "roargv89", "sit89"],
                                                                ),
                                                            ),
                                                            [
                                                                If(
                                                                    Or(
                                                                        eq(item("左值类型"), "sit89"),
                                                                        eq(V("结果类型"), "sit89"),
                                                                    ),
                                                                    [
                                                                        C(
                                                                            "文本位置运算",
                                                                            item("算符"),
                                                                            item("左值类型"),
                                                                        )
                                                                    ],
                                                                    [
                                                                        C(
                                                                            "参数表运算",
                                                                            item("算符"),
                                                                            item("左值类型"),
                                                                        )
                                                                    ],
                                                                )
                                                            ],
                                                            [
                                                                If(
                                                                    And(
                                                                        anyof(item("算符"), ["==", "!="]),
                                                                        Or(
                                                                            anyof(
                                                                                item("左值类型"),
                                                                                ["cp80", "cstr", "pbyte109", "robyte113"],
                                                                            ),
                                                                            anyof(
                                                                                V("结果类型"),
                                                                                ["cp80", "cstr", "pbyte109", "robyte113"],
                                                                            ),
                                                                        ),
                                                                    ),
                                                                    [C("比较地址", item("算符"))],
                                                                    [
                                                                        If(
                                                                            And(
                                                                                anyof(
                                                                                    item("左值类型"),
                                                                                    ["cp80", "cstr", "pbyte109", "robyte113"],
                                                                                ),
                                                                                anyof(
                                                                                    item("算符"),
                                                                                    ["+", "-"],
                                                                                ),
                                                                            ),
                                                                            [
                                                                                C(
                                                                                    "字符指针偏移",
                                                                                    item("左值类型"),
                                                                                    item("算符"),
                                                                                )
                                                                            ],
                                                                            [
                                                                                If(
                                                                                    anyof(
                                                                                        item("左值类型"),
                                                                                        [
                                                                                            "wro108",
                                                                                            "wrw108",
                                                                                        ],
                                                                                    ),
                                                                                    [
                                                                                        C(
                                                                                            "宽指针运算",
                                                                                            item(
                                                                                                "左值类型"
                                                                                            ),
                                                                                            item("算符"),
                                                                                        )
                                                                                    ],
                                                                                    [
                                                                                        C(
                                                                                            "按类型整数运算",
                                                                                            item(
                                                                                                "左值类型"
                                                                                            ),
                                                                                            item("算符"),
                                                                                        )
                                                                                    ],
                                                                                )
                                                                            ],
                                                                        )
                                                                    ],
                                                                )
                                                            ],
                                                        )
                                                    ],
                                                )
                                            ],
                                        )
                                    ],
                                )
                            ],
                        )
                    ],
                ),]),
            pop("运算词栈"),
                If(
                    And(intpointer(V("结果类型")), eq(item("左值类型"), V("结果类型"))),
                    [setv("目标限定", item("左限定"))],
                ),
                pop("左限定"),
                pop("左值类型"),
                pop("算符"),
            ),
        ],
    )
    prev = name
# An operator consumes the left operand before deciding whether to execute its RHS.
for name, lower, optext, cc, opcode, constant in [
    ("逻辑与", "按位或", "&&", "jz ", "0f84", 0),
    ("逻辑或", "逻辑与", "||", "jnz ", "0f85", 1),
]:
    end = cat("logic", q, "E")
    shortcut = cat("logic", q, "S")
    proc(
        name + "右侧",
        [
            adv,
            C("条件标志"),
            C("分支", cc, opcode, shortcut),
            add("短路起点", size("待析构类")),
            C(lower),
            C("条件标志"),
            *E("setne al", "movzx eax, al"),
            C("分支", "jmp ", "e9", end),
            C("定位", shortcut),
            C("标记未构造", item("短路起点")),
            pop("短路起点"),
            C("立即数", constant),
            C("定位", end),
            *E("push rax"),
            setv("结果类型", "bool"),
        ],
        "编号",
    )
    proc(name, [C(lower), loop(Not(isT(optext)), inc("标签号"), C(name + "右侧", label))])
