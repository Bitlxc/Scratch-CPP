"""COFF scalar reference parameters: retain cv and element width across units."""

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
    slot,
    sym,
    t,
    take,
)
from compiler.core.scope import nextT
from compiler.typed_fields125 import POINTEES

# Only a single binding mode for a given name and argument index is currently
# resolvable before evaluating the arguments. Reject conflicting declarations.
base = arg("元素129")
mode = arg("绑定型129")
kind = V("结果类型")
seq = arg("实值序129")
key = cat(V("声明函数"), "/", plus(V("参数数"), 1))
lookup = index("引用键129", cat(item("调用名"), "/", plus(item("实参数量"), 1)))
slot_type = item("类型", seq)
readonly = has(mode, "cr129:")


def tag(ty, ro):
    return cat("cr129:" if ro else "mr129:", ty)


def ref_type(ty):
    return anyof(mode, [tag(ty, True), tag(ty, False)])


def ref_slot(n):
    return Or(has(item("类型", n), "cr129:"), has(item("类型", n), "mr129:"))


def branch(fn):
    return choose(
        *[p for ty in POINTEES for p in (ref_type(ty), fn(ty))],
        [fail("E1291 未知引用元素")],
    )


proc(
    "声明引用129",
    [
        If(
            eq(V("形参限定"), 1),
            [setv("引用标记129", tag(base, True))],
            [setv("引用标记129", tag(base, False))],
        ),
        C("登记引用129", V("引用标记129")),
    ],
    "元素129",
)
proc(
    "登记引用129",
    [
        If(
            eq(index("引用键129", key), 0),
            [add("引用键129", key), add("引用模式129", mode)],
            [
                If(
                    Not(eq(item("引用模式129", index("引用键129", key)), mode)),
                    [fail("E1292 引用形参声明冲突")],
                )
            ],
        ),
        setv("签名", cat(V("签名"), "_", mode)),
        adv,
        take("&"),
        C("绑定", mode, 1),
    ],
    "绑定型129",
)

loads = {
    "u32": "588b0050",
    "bool": "580fb60050",
    "u8": "580fb60050",
    "vptr": "58488b0050",
}
stores = {"u32": "58598901", "bool": "58598801", "u8": "58598801", "vptr": "5859488901"}
proc(
    "读取引用129",
    [
        access("reference", seq),
        *E("push rax"),
        *branch(
            lambda ty: [ins("load through reference", loads[ty]), setv("结果类型", ty)]
        ),
        setv("目标限定", 0),
    ],
    "实值序129",
    "绑定型129",
)


def write(ty):
    ops = (
        [C("无型指针值")]
        if ty == "vptr"
        else [
            C("表达式"),
            If(
                Not(anyof(kind, ["int", "u32", "bool", "char", "u8"])),
                [fail("E1293 引用赋值类型不匹配")],
            ),
        ]
    )
    if ty == "u8":
        ops.append(C("字节截断"))
    if ty == "bool":
        ops.append(C("布尔化"))
    return [*ops, ins("store through reference", stores[ty])]


proc(
    "写入引用129",
    [
        If(readonly, [fail("E1294 不能写入只读引用")]),
        adv,
        take("="),
        access("reference", seq),
        *E("push rax"),
        *branch(write),
    ],
    "实值序129",
    "绑定型129",
)


def bind(ty):
    ptr = POINTEES[ty]
    end = anyof(nextT, [",", ")"])
    array = (
        anyof(slot_type, ["bytebuf109", "pbyte109", "robyte113"])
        if ty == "u8"
        else eq(slot_type, ptr)
    )
    deny = If(
        And(Not(readonly), Or(gt(index("只读槽", seq), 0), has(slot_type, "cr129:"))),
        [fail("E1295 可写引用不能绑定只读对象")],
    )
    return [
        *choose(
            And(And(eq(slot_type, ty), eq(item("维数", seq), 0)), end),
            [deny, adv, access("address", seq), *E("push rax")],
            And(anyof(slot_type, [tag(ty, True), tag(ty, False)]), end),
            [deny, adv, access("reference", seq), *E("push rax")],
            And(array, eq(nextT, "[")),
            [
                If(
                    And(
                        Not(readonly),
                        Or(gt(index("只读目标", seq), 0), eq(slot_type, "robyte113")),
                    ),
                    [fail("E1295 可写引用不能绑定只读元素")],
                ),
                adv,
                access("reference", seq),
                *E("push rax"),
                C("类型寻址125", ptr),
            ],
            readonly,
            [
                C("表达式"),
                If(Not(eq(kind, ty)), [fail("E1296 只读引用需要同型值")]),
                inc("占用", 8),
                If(gt(V("占用"), 2048), [fail("E1298 引用临时空间不足")]),
                C("小端32", minus(0, V("占用"))),
                *E("pop rax"),
                ins("save reference temporary", cat("488985", V("小端"))),
                ins("address reference temporary", cat("488d85", V("小端"))),
                *E("push rax"),
            ],
            [fail("E1297 可写引用需要同型左值")],
        )
    ]


proc(
    "绑定引用129",
    [C("查名字", t), C("引用地址129", slot, mode), setv("结果类型", mode)],
    "绑定型129",
)
proc("引用地址129", branch(bind), "实值序129", "绑定型129")
