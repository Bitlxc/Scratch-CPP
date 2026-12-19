"""Scratch block definitions: conditional."""

from compiler.sb3 import *
from compiler import char_store137 as stores137
from compiler.core.dsl import C, a, adv, index, fail, anyof, b, isT, label, letter, one, q, t, take
from compiler.core.control import fresh, jump, mark
from compiler.core.locals import kind
from compiler.core.assignment import nextT
from compiler.core.scope import at

proc(
    "原子",
    [
        setv("目标限定", 0),
        setv("结果类型", "int"),
        If(eq(char(t), "'"), [setv("结果类型", "char")]),
        C("原子节点"),
        C("引用取值"),
        If(isT("."), [C("检查标量成员124")]),
    ],
)
# Delay coercion of the true arm until both types are known. No arm is re-evaluated.
proc(
    "三元",
    [
        adv,
        C("条件标志"),
        jump("F", "jz "),
        C("表达式"),
        take(":"),
        jump("T"),
        mark("F"),
        C("三元后支", q, kind),
    ],
    "编号",
)
proc("三元后支", [C("表达式"), C("三元合流", q, a, kind)], "编号", "值")
proc(
    "三元合流",
    [
        If(
            And(anyof(a, ["int", "double", "bool", "char","u32"]), anyof(b, ["int", "double", "bool", "char","u32"])),
            [
                If(
                    Or(eq(a, "double"), eq(b, "double")),
                    [C("提升小数"), jump("E"), mark("T"), setv("结果类型", a), C("提升小数"), mark("E")],
                    [mark("T"), If(Or(eq(a,"u32"),eq(b,"u32")),[setv("结果类型","u32")],[If(Not(eq(a, b)), [setv("结果类型", "int")])])],
                )
            ],
            [mark("T")],
        )
    ],
    "编号",
    "值",
    "操作",
)
proc(
    "表达式",
    [
        If(And(stores137.store,anyof(item("类型",index("符号表",nextT)),stores137.charptr)),
           [adv,C("查变量",t),C("字符赋值137",V("槽"))],
           [C("常规表达式137")]),
    ],
)
proc(
    "常规表达式137",
    [
        If(
            And(one(char(t), letter), eq(nextT, "=")),
            [C("赋值表达式")],
            [If(And(anyof(nextT,["<<",">>"]),eq(at(2),"=")),[C("移位表达式113")],
                [C("逻辑或"), If(isT("?"), [fresh, C("三元", label)])])],
        )
    ],
)

proc("检查标量成员124", [If(anyof(kind,["int","u32","u8","i64","u64","bool","char","double"]),[adv,fail(cat("E1242 标量不支持成员访问: ",t))])])
