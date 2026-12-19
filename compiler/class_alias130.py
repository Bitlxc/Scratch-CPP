"""Top-level class specialization aliases. Parse and resolve inside Scratch.

Keep the spelling in Token until the parser expects a type or a qualifier.
Use the canonical specialization key for storage, member lookup and codegen.
"""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    adv,
    anyof,
    exact,
    fail,
    idx,
    index,
    isT,
    letter,
    one,
    t,
    take,
)
from compiler.core.scope import at, nextT

names = "类别名130"
targets = "类目标130"
name = arg("别名130")
base = arg("原类130")
where = arg("词位130")


def known(token):
    return gt(index(names, token), 0)


def origin(token):
    return Or(gt(index("特化类124", token), 0), known(token))


proc(
    "登记类名130",
    [
        If(Not(one(char(name), letter)), [fail("E1301 需要类类型别名")]),
        If(
            Or(gt(index("类型别名表", name), 0), gt(index("类名", name), 0)),
            [fail("E1302 类型别名冲突")],
        ),
        If(
            known(name),
            [
                If(
                    Not(exact(item(targets, index(names, name)), base)),
                    [fail("E1302 类型别名冲突")],
                )
            ],
            [add(names, name), add(targets, base)],
        ),
    ],
    "别名130",
    "原类130",
)
proc(
    "类名绑定130",
    [
        If(
            known(base),
            [C("登记类名130", name, item(targets, index(names, base)))],
            [C("登记类名130", name, base)],
        )
    ],
    "别名130",
    "原类130",
)
proc(
    "类名展开130",
    [
        node(
            "data_replaceitemoflist",
            dict(INDEX=where, ITEM=item(targets, index(names, item("Token", where)))),
            L("Token"),
        )
    ],
    "词位130",
)
proc("清理类名130", [clear(names), clear(targets)])
# An alias in a declaration may itself refer to a prior alias. Do not
# substitute the name being introduced, including in a redeclaration.
top_cases = [
    And(isT("typedef"), origin(nextT)),
    [C("类名绑定130", at(2), nextT), inc("游标", 3), take(";")],
    And(isT("using"), And(eq(at(2), "="), origin(at(3)))),
    [C("类名绑定130", nextT, at(3)), inc("游标", 4), take(";")],
    known(t),
    [C("类名展开130", idx)],
]
local_cases = [
    And(known(t), Or(one(char(nextT), letter), anyof(nextT, ["&", "::"]))),
    [C("类名展开130", idx), C("语句主体")],
    And(isT("const"), known(nextT)),
    [C("类名展开130", plus(idx, 1)), C("语句主体")],
]
