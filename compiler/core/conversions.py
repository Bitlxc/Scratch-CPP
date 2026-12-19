"""Scratch block definitions: conversions."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, a, access, adv, anyof, eat, fail, ins, isT, sym, take

# Expression forms shared by standalone command-line programs.
proc(
    "数值构造",
    [
        adv,
        take("("),
        C("表达式"),
        take(")"),
        If(Not(anyof(V("结果类型"), ["char", "bool", "int", "double", "u8"])), [fail("数值转换需要标量")]),
        If(
            eq(a, "char"),
            [C("标量转换", "int"), ins("narrow to byte", "580fb6c050"), setv("结果类型", "char")],
            [C("标量转换", a)],
        ),
    ],
    "值",
)
proc(
    "自动标量",
    [
        adv,
        C("绑定", "auto", 0),
        If(gt(V("数组维数"), 0), [fail("auto 仅支持单个标量")]),
        take("="),
        C("表达式"),
        If(
            Not(anyof(V("结果类型"), ["int", "char", "bool", "double"])),
            [fail("auto 初始化需要数值标量")],
        ),
        node("data_replaceitemoflist", dict(INDEX=size(sym), ITEM=V("结果类型")), L("类型")),
        *E("pop rax"),
        access("wide", size(sym)),
        take(";"),
    ],
)
proc(
    "写出字符",
    [
        If(isT("std"), eat("std", "::")),
        *eat("cout", ".", "put", "("),
        C("表达式"),
        *eat(")", ";"),
        *E("pop rcx", "call putchar"),
    ],
)
# Branches consume exactly one stack word. Shift the upper DWORD left once
# to discard only the binary64 sign, then OR the lower DWORD. Both zeros
# are false; subnormals, infinities and NaNs have non-zero magnitude bits.
proc(
    "条件标志",
    [
        # OR both DWORDs before testing a 64-bit scalar. A nonzero high half alone is true.
        If(anyof(V('结果类型'), ['u64','i64']),[
            ins('read both halves of uint64','8b4424048b0c244883c40809c8'),
            *E('test eax, eax')
        ],[
        If(
            eq(V("结果类型"), "double"),
            [
                ins("load high half, discard sign", "8b44240401c0"),
                ins("merge low half and pop double", "8b0c244883c40809c8"),
                *E("test eax, eax"),
            ],
            [
                *E("pop rax"),
                If(
                    Or(
                        anyof(
                            V("结果类型"),
                            ["wrw108","wro108","wslot108","cslot106", "vptr", "ptr", "pptr", "dptr", "string", "argv84", "roargv89", "cp80", "cstr"],
                        ),
                        has(V("结果类型"), "rptr:"),
                    ),
                    [ins("test full pointer", "4885c0")],
                    E("test eax, eax"),
                ),
            ],
        )]),
    ],
)
proc("布尔化", [C("条件标志"), *E("setne al", "movzx eax, al", "push rax"), setv("结果类型", "bool")])
