"""Scratch lowering for character-pointer poststeps and value-producing stores."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    a,
    access,
    adv,
    anyof,
    fail,
    index,
    ins,
    isT,
    letter,
    one,
    slot,
    sym,
    t,
    take,
)
from compiler.core.scope import nextT, at

kind = V("结果类型")
name_type = item("类型", index(sym, t))
charptr = ["cp80", "cstr", "wrw108", "wro108"]
step = ["++", "--"]
post = And(anyof(name_type, charptr), anyof(nextT, step))
store = And(
    isT("*"),
    And(
        one(char(nextT), letter),
        Or(eq(at(2), "="), And(anyof(at(2), step), eq(at(3), "="))),
    ),
)
wide = anyof(item("类型", a), ["wrw108", "wro108"])
proc(
    "字符旧地址137",
    [
        access("reference", a),
        *E("push rax"),
        adv,
        If(
            anyof(t, step),
            [
                C("检查写入", a),
                If(
                    wide,
                    [
                        If(
                            isT("++"),
                            [ins("advance word", "4883c002")],
                            [ins("retreat word", "4883e802")],
                        )
                    ],
                    [
                        If(
                            isT("++"),
                            [ins("advance byte", "4883c001")],
                            [ins("retreat byte", "4883e801")],
                        )
                    ],
                ),
                access("wide", a),
                adv,
            ],
        ),
        setv("结果类型", item("类型", a)),
    ],
    "值",
)
proc(
    "字符赋值137",
    [
        If(
            Not(anyof(item("类型", a), ["cp80", "wrw108"])),
            [fail("E1371 赋值表达式需要可写字符指针")],
        ),
        C("字符旧地址137", a),
        take("="),
        C("表达式"),
        If(
            Not(anyof(kind, ["char", "int", "bool", "u8", "u32", "wchar_t"])),
            [fail("E1372 字符赋值需要整数值")],
        ),
        # RHS in RAX, old destination in RCX. The result is the narrowed value.
        If(
            wide,
            [
                ins("store and reload word", "58596689010fb70150"),
                setv("结果类型", "wchar_t"),
            ],
            [
                ins("store and reload byte", "585988010fb60150"),
                setv("结果类型", "char"),
            ],
        ),
    ],
    "值",
)
