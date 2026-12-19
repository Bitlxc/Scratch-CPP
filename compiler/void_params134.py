"""COFF void pointer declarators. Track the pointer slot and the outer binding independently."""

from compiler.sb3 import *
from compiler.core.dsl import C, a, adv, append, fail, idx, index, isT, slot, take

proc(
    "无型形参134",
    [
        *[take(x) for x in ["void", "*"]],
        If(eq(V("形参限定"), 1), [fail("E1341 暂不支持指向 const void 的形参")]),
        If(isT("const"), [adv, setv("指针自身限定", 1)]),
        If(
            isT("*"),
            [
                adv,
                setv("形参限定", V("指针自身限定")),
                setv("指针自身限定", 0),
                If(isT("const"), [adv, setv("指针自身限定", 1)]),
                If(isT("*"), [fail("E1342 暂不支持三级 void 指针")]),
                C("指针槽契约134", cat(V("声明函数"), "/", plus(V("参数数"), 1))),
                append("签名", "_pv125"),
                C("绑定", "pv125", 1),
            ],
            [append("签名", "_vptr"), C("绑定", "vptr", 1)],
        ),
    ],
)

# Keep declarations separate from the old int* qualifier lists. A previous
# translation unit must not make a writable parameter appear read-only.
keys = "槽参数键134"
quals = "槽参数限定134"
proc(
    "指针槽契约134",
    [
        If(
            eq(index(keys, a), 0),
            [add(keys, a), add(quals, V("形参限定"))],
            [
                If(
                    Not(eq(item(quals, index(keys, a)), V("形参限定"))),
                    [fail("E1343 指针槽限定冲突")],
                )
            ],
        )
    ],
    "值",
)
formal = index(keys, cat(item("调用名"), "/", plus(item("实参数量"), 1)))
proc(
    "检查槽实参134",
    [
        If(
            And(
                gt(formal, 0),
                And(eq(item(quals, formal), 0), eq(V("结果类型"), "pv125")),
            ),
            [
                If(eq(V("目标限定"), 1), [fail("E503 指针实参丢失 const 限定")]),
                If(
                    eq(idx, plus(a, 1)),
                    [
                        C("查名字", item("Token", a)),
                        If(
                            gt(index("只读目标", slot), 0),
                            [fail("E503 指针实参丢失 const 限定")],
                        ),
                    ],
                ),
            ],
        )
    ],
    "值",
)
