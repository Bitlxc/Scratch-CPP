"""Scratch block definitions: scope."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, a, adv, exact, fail, idx, slot, sym, t

proc(
    "查名字",
    [setv("槽", size(sym)), until(Or(eq(slot, 0), exact(item(sym, slot), a)), inc("槽", -1))],
    "值",
)
proc("查变量", [C("查名字", a), If(eq(slot, 0), [fail(cat("未声明的变量 ", a))])], "值")
proc("进作用域", [add("边界", size(sym)), inc("作用域")])
proc(
    "出作用域",
    [
        C("清除限定"),
        C("释放至", item("边界")),
        until(
            Not(gt(size(sym), item("边界"))),
            pop(sym),
            pop("类型"),
            pop("偏移"),
            pop("维数"),
            pop("列宽"),
            pop("引用"),
            pop("行数"),
        ),
        pop("边界"),
        inc("作用域", -1),
    ],
)
nextT = item("Token", plus(idx, 1))


def at(n):
    return item("Token", plus(idx, n))


def constid(x):
    return node("data_itemnumoflist", dict(ITEM=x), L("常量名"))


ascii_chars = "".join(chr(i) for i in range(32, 127))
proc(
    "字符常量",
    [
        If(
            eq(char(t, 2), "\\"),
            choose(
                *[
                    v
                    for esc, code in [
                        ("n", 10),
                        ("r", 13),
                        ("t", 9),
                        ("0", 0),
                        ("\\", 92),
                        ("'", 39),
                        ('"', 34),
                    ]
                    for v in (exact(char(t, 3), esc), [setv("字符码", code)])
                ],
                [fail("字符转义无效")],
            ),
            [C("普通字符码")],
        ),
        C("立即数", V("字符码")),
        *E("push rax"),
        adv,
    ],
)
proc(
    "普通字符码",
    [
        setv("字符码", 32),
        until(
            Or(gt(V("字符码"), 126), exact(char(t, 2), char(ascii_chars, minus(V("字符码"), 31)))),
            inc("字符码"),
        ),
        If(gt(V("字符码"), 126), [fail("字符超出 ASCII 范围")]),
    ],
)
