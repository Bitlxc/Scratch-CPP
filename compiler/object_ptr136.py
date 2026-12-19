"""COFF class pointer parameters. All type checks and lowering run as blocks."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    access,
    adv,
    anyof,
    exact,
    fail,
    index,
    isT,
    slot,
    sym,
    t,
    take,
)
from compiler.core.scope import nextT, at
from compiler.incomplete135 import incomplete

keys = "指针形参键136"
classes = "指针形参类136"
quals = "指针形参限定136"
key = cat(V("声明函数"), "/", plus(V("参数数"), 1))
lookup = index(keys, cat(item("调用名"), "/", plus(item("实参数量"), 1)))
base = arg("对象类136")
cv = arg("对象限定136")
n = arg("指针槽136")
result = V("结果类型")


def tag(x, q):
    return cat("op136:", q, ":", x)


def pointer(i):
    return has(item("类型", i), "op136:")


def formal():
    return And(eq(nextT, "*"), Or(gt(index("类名", t), 0), incomplete(t)))


proc("清理类指针136", [clear(keys), clear(classes), clear(quals)])
proc(
    "类指针形参136",
    [
        If(
            eq(index(keys, key), 0),
            [add(keys, key), add(classes, base), add(quals, cv)],
            [
                If(
                    Not(
                        And(
                            exact(item(classes, index(keys, key)), base),
                            eq(item(quals, index(keys, key)), cv),
                        )
                    ),
                    [fail("E1361 对象指针形参类型冲突")],
                )
            ],
        ),
        setv("签名", cat(V("签名"), "_", tag(base, cv))),
        adv,
        take("*"),
        setv("形参限定", 0),
        If(isT("const"), [adv, setv("指针自身限定", 1)]),
        C("绑定", tag(base, cv), 1),
    ],
    "对象类136",
    "对象限定136",
)
proc(
    "类指针实参136",
    [
        *choose(
            And(isT("nullptr"), anyof(nextT, [",", ")"])),
            [adv, *E("xor eax, eax", "push rax")],
            isT("&"),
            [
                adv,
                C("查变量", t),
                If(
                    Not(And(exact(item("类型", slot), base), anyof(nextT, [",", ")"]))),
                    [fail("E1362 对象地址类型不匹配")],
                ),
                If(
                    And(eq(cv, 0), gt(index("只读槽", slot), 0)),
                    [fail("E1363 对象指针不能丢弃 const")],
                ),
                access("reference", slot),
                *E("push rax"),
                adv,
            ],
            [
                C("查名字", t),
                If(
                    Not(
                        And(
                            anyof(item("类型", slot), [tag(base, 0), tag(base, 1)]),
                            anyof(nextT, [",", ")"]),
                        )
                    ),
                    [fail("E1362 需要同型对象指针")],
                ),
                If(
                    And(eq(cv, 0), eq(item("类型", slot), tag(base, 1))),
                    [fail("E1363 对象指针不能丢弃 const")],
                ),
                access("reference", slot),
                *E("push rax"),
                adv,
            ],
        ),
        setv("结果类型", tag(base, cv)),
    ],
    "对象类136",
    "对象限定136",
)
# Parameter slots are numbered including the implicit receiver, just like the
# declarations. Use the original name, not the decorated linker symbol.
proc(
    "指针成员136",
    [
        C(
            "指针路径136",
            n,
            item(classes, index(keys, cat(V("声明函数"), "/", n))),
            plus(0, has(item("类型", n), "op136:1:")),
            arg("写入136"),
        )
    ],
    "指针槽136",
    "写入136",
)
proc(
    "指针路径136",
    [
        If(
            eq(index("类名", base), 0),
            [fail(cat("E1353 成员访问需要完整的类定义: ", base))],
        ),
        access("reference", n),
        *E("push rax"),
        take("->"),
        If(
            eq(arg("写入136"), 1),
            [C("写入内部132", base, cv)],
            [C("读类成员", base, cv)],
        ),
    ],
    "指针槽136",
    "对象类136",
    "对象限定136",
    "写入136",
)
