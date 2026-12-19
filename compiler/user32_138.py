"""Win64 pointer-sized casts and USER32 character conversion in Scratch."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, adv, anyof, eat, fail, ins, isT, t, take
from compiler.core.scope import at, nextT

kind = V("结果类型")
wide = ["wrw108", "wro108"]
ints = ["int", "u32", "u8", "char", "bool", "wchar_t", "u64", "i64"]
proc(
    "指针整数138",
    [
        If(
            anyof(kind, ints),
            [C("转换尺寸类型")],
            [
                If(
                    Not(
                        anyof(
                            kind,
                            wide
                            + [
                                "ptr",
                                "pptr",
                                "vptr",
                                "cp80",
                                "cstr",
                                "pbyte109",
                                "dptr",
                            ],
                        )
                    ),
                    [fail("E1381 UINT_PTR 需要指针或整数")],
                )
            ],
        ),
        setv("结果类型", "u64"),
    ],
)
proc(
    "宽地址138",
    [
        If(
            anyof(kind, ints),
            [C("转换尺寸类型")],
            [
                If(
                    Not(anyof(kind, ["wrw108", "vptr"])),
                    [fail("E1382 LPWSTR 需要可写地址或整数")],
                )
            ],
        ),
        setv("结果类型", "wrw108"),
    ],
)
proc(
    "转大写138",
    [
        *eat("CharUpperW", "("),
        C("表达式"),
        take(")"),
        If(Not(eq(kind, "wrw108")), [fail("E1383 CharUpperW 需要 LPWSTR")]),
        *E(
            "pop rcx",
            "save and align stack",
            "call CharUpperW",
            "restore stack",
            "push rax",
        ),
        setv("结果类型", "wrw108"),
    ],
)


def cast(name):
    return And(isT("("), And(eq(nextT, name), eq(at(2), ")")))


cases = [
    cast("UINT_PTR"),
    [inc("游标", 3), C("原子"), C("指针整数138")],
    cast("LPWSTR"),
    [inc("游标", 3), C("原子"), C("宽地址138")],
    isT("CharUpperW"),
    [C("转大写138")],
]
