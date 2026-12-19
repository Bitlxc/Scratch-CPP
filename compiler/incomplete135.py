"""Incomplete class names in COFF template method declarations.

Only pointers/references can be declared without a layout. At lazy codegen
we use the ordinary complete class table for object member access.
"""

from compiler.sb3 import *
from compiler.core.dsl import C, adv, exact, fail, index, isT, letter, one, t, take
from compiler.core.scope import nextT, at

forward = "前置类135"


def incomplete(x):
    return And(
        eq(index("类名", x), 0),
        Or(
            gt(index(forward, x), 0),
            And(eq(V("预登模板124"), 1), gt(index("后续类名131", x), 0)),
        ),
    )


def ref_formal(x):
    return And(eq(nextT, "&"), Or(gt(index("类名", x), 0), incomplete(x)))


proc(
    "前置声明135",
    [
        take("class"),
        If(Not(one(char(t), letter)), [fail("E1351 前置声明需要类名")]),
        If(
            Or(gt(index("类型别名表", t), 0), gt(index("类别名130", t), 0)),
            [fail("E1352 前置声明与类型别名冲突")],
        ),
        If(eq(index(forward, t), 0), [add(forward, t)]),
        adv,
        take(";"),
    ],
)
