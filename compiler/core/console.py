"""Scratch block definitions: console."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, adv, anyof, eat, ins, isT, loop, quote, t, take

proc(
    "输出一项",
    [
        take("<<"),
        If(isT("std"), eat("std", "::")),
        *choose(
            isT("endl"),
            [adv, *E("mov ecx, 10", "call putchar")],
            eq(char(t), quote),
            [C("字符串常量", t), *E("lea rcx, [rip+fmtstr]", "call printf"), adv],
            [
                C("加减"),
                *choose(
                    eq(V("结果类型"), "slice89"),
                    [
                        ins("print slice and retain pointer", "488b1424"),
                        *E(
                            "save and align stack",
                            "lea rcx, [rip+fmtstr]",
                            "call printf",
                            "restore stack",
                        ),
                        C("释放切片"),
                    ],
                    eq(V("结果类型"), "u64"),[C("输出宽整数")],
                    eq(V("结果类型"), "i64"),[C("输出有符号宽整数")],
                    eq(V("结果类型"), "u32"),[C("输出无符号")],
                    eq(V("结果类型"), "double"),
                    [C("输出小数")],
                    anyof(V("结果类型"), ["char","u8"]),
                    E("pop rcx", "call putchar"),
                    [
                        If(
                            anyof(V("结果类型"), ["string", "cstr", "cp80"]),
                            E("pop rdx", "lea rcx, [rip+fmtstr]", "call printf"),
                            E("pop rdx", "lea rcx, [rip+fmtint]", "call printf"),
                        )
                    ],
                ),
            ],
        ),
    ],
)
proc(
    "输出",
    [
        If(isT("std"), eat("std", "::")),
        take("cout"),
        C("输出一项"),
        loop(Not(isT("<<")), C("输出一项")),
        take(";"),
    ],
)
