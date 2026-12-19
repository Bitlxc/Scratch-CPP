"""Object arguments for COFF class templates. Emit Scratch code only."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    access,
    adv,
    anyof,
    exact,
    fail,
    idx,
    index,
    isT,
    letter,
    one,
    slot,
    sym,
    t,
    take,
)
from compiler.core.scope import at, nextT

# While scanning later template uses, only remember declarations encountered
# before that use. This table supplies names, never an incomplete layout.
seen = "后续类名131"
actual = "后续原类131"
keys = "对象参数键131"
classes = "对象参数类131"
quals = "对象参数限定131"
base = arg("对象类型131")
name = arg("对象名131")
cv = arg("对象限定131")
argno = arg("参数位131")
key = cat(V("声明函数"), "/", plus(V("参数数"), 1))
lookup = index(keys, cat(item("调用名"), "/", plus(item("实参数量"), 1)))


def known(x):
    return Or(gt(index("前置类135", x), 0), Or(gt(index("类名", x), 0), gt(index(seen, x), 0)))


def sig(x, q):
    return cat("obj", q, ":", x)


proc(
    "清理对象131",
    [clear(keys), clear(classes), clear(quals), clear(seen), clear(actual)],
)
proc(
    "记录对象名131",
    [If(eq(index(seen, name), 0), [add(seen, name), add(actual, base)])],
    "对象名131",
    "对象类型131",
)
proc(
    "识别对象名131",
    [
        *choose(
            And(
                isT("class"),
                And(one(char(nextT), letter), anyof(at(2), ["{", ":", ";"])),
            ),
            [C("记录对象名131", nextT, nextT)],
            And(isT("typedef"), And(known(nextT), eq(at(3), ";"))),
            [C("记录对象别名131", at(2), nextT)],
            And(isT("using"), And(eq(at(2), "="), And(known(at(3)), eq(at(4), ";")))),
            [C("记录对象别名131", nextT, at(3))],
            [],
        )
    ],
)
proc(
    "记录对象别名131",
    [
        If(
            gt(index(seen, base), 0),
            [C("记录对象名131", name, item(actual, index(seen, base)))],
            [C("记录对象名131", name, base)],
        )
    ],
    "对象名131",
    "对象类型131",
)
proc(
    "对象类实参131",
    [
        If(
            Or(gt(index("类名", base), 0),gt(index("前置类135",base),0)),
            [setv("类实参类型", base)],
            [
                If(
                    gt(index(seen, base), 0),
                    [setv("类实参类型", item(actual, index(seen, base)))],
                    [fail(cat("E1311 未声明的类模板实参 ", base))],
                )
            ],
        ),
        inc("类实参偏移"),
    ],
    "对象类型131",
)
proc(
    "对象形参131",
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
                    [fail("E1312 对象引用形参冲突")],
                )
            ],
        ),
        setv("签名", cat(V("签名"), "_", sig(base, cv))),
        adv,
        take("&"),
        C("绑定", base, 1),
    ],
    "对象类型131",
    "对象限定131",
)
proc(
    "对象实参131",
    [
        C("查名字", t),
        If(
            Not(
                And(
                    gt(slot, 0),
                    And(
                        exact(item("类型", slot), item(classes, argno)),
                        anyof(nextT, [",", ")"]),
                    ),
                )
            ),
            [fail("E1313 对象引用需要同类具名对象")],
        ),
        If(
            And(eq(item(quals, argno), 0), gt(index("只读槽", slot), 0)),
            [fail("E1314 对象引用不能丢弃 const")],
        ),
        If(
            eq(V("错误"), ""),
            [
                access("reference", slot),
                *E("push rax"),
                setv("结果类型", sig(item(classes, argno), item(quals, argno))),
                adv,
            ],
        ),
    ],
    "参数位131",
)
