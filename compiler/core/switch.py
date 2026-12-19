"""Scratch block definitions: switch."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    adv,
    anyof,
    digit,
    eat,
    fail,
    index,
    ins,
    isT,
    label,
    loop,
    one,
    q,
    sym,
    t,
    take,
)
from compiler.core.scope import at, constid
from compiler.core.control import body, fresh, jump, lab, mark
from compiler.core.locals import disp
from compiler.core.atoms import nested97
from compiler.core.assignment import nextT

# A case mismatch branches to the next comparison. A fallthrough skips that comparison.
proc(
    "分支项",
    [
        take("case"),
        *choose(
            nested97,
            [C("嵌套枚举标签")],
            eq(nextT, "::"),
            [
                setv("枚举索引", index("枚举项", cat(t, "::", at(2)))),
                If(eq(V("枚举索引"), 0), [fail("未知枚举标签")]),
                C("小端32", item("枚举数", V("枚举索引"))),
                inc("游标", 2),
            ],
            eq(char(t), "'"),
            [C("普通字符码"), C("小端32", V("字符码"))],
            gt(constid(t), 0),
            [C("小端32", item("常量值", constid(t)))],
            one(char(t), digit),
            [C("小端32", t)],
            [fail("需要常量 case")],
        ),
        ins("cmp eax, case", disp("3d")),
        adv,
        take(":"),
        jump("N", "jnz "),
        C("分支主体"),
        jump("P"),
        mark("N"),
        If(
            isT("case"),
            [fresh, C("后继项", label)],
            [If(isT("default"), [adv, take(":"), C("分支主体")])],
        ),
        mark("P"),
    ],
    "编号",
)
proc("分支主体", [loop(anyof(t, ["case", "default", "}"]), body)])
proc("后继项", [C("分支项", q)], "编号")
proc(
    "选择",
    [
        adv,
        take("("),
        C("表达式"),
        C("收齐表达式"),
        *eat(")", "{"),
        *E("pop rax"),
        add("跳出边界", size(sym)),
        add("循环出口", lab("E")),
        C("进作用域"),
        fresh,
        C("分支项", label),
        take("}"),
        C("出作用域"),
        pop("循环出口"),
        pop("跳出边界"),
        mark("E"),
    ],
    "编号",
)
