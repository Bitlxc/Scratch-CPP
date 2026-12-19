"""Scratch lowering for class references returned from erased pointer slots.

A returned object reference stays an address. A member expression consumes it
as its receiver; a local reference stores the same address, without a copy.
"""


def install_objects133(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    tag = arg("对象引用133")
    owner = arg("容器133")
    target = arg("元素类133")
    ro = arg("只读133")
    names = "引用签名133"
    elements = "引用类133"
    result = V("结果类型")
    element = item(elements, index(names, tag))

    def cv(k):
        return plus(0, has(k, "objref133:ro:"))

    proc("清理引用133", [clear(names), clear(elements)])
    proc(
        "声明对象引用133",
        [
            setv("限定对象133", "rw"),
            If(isT("const"), [adv, setv("限定对象133", "ro")]),
            add(names, cat("objref133:", V("限定对象133"), ":", t)),
            add(elements, t),
            add("方法类型", item(names)),
            adv,
            take("&"),
            C("方法签名", owner),
        ],
        "容器133",
    )
    proc(
        "对象取址133",
        [
            C("查变量", t),
            access("reference", slot),
            *E("push rax"),
            setv("目标限定", plus(0, gt(index("只读槽", slot), 0))),
            setv("结果类型", "vptr"),
            adv,
        ],
    )
    # Evaluate the cast operand once. Both the direct and the parenthesized
    # forms consume a pointer value, not the address of the pointer slot.
    proc(
        "返回对象引用133",
        [
            If(Not(isT("*")), [fail("E1331 对象引用返回需要解引用对象指针")]),
            adv,
            If(
                And(isT("("), eq(nextT, "(")),
                [adv, C("转换对象地址133", element), take(")")],
                [C("转换对象地址133", element)],
            ),
            If(Not(isT(";")), [fail("E1331 对象引用需要直接返回")]),
            setv("结果类型", tag),
        ],
        "对象引用133",
    )
    proc(
        "转换对象地址133",
        [
            take("("),
            If(Not(exact(t, target)), [fail("E1332 指针与返回对象类型不匹配")]),
            adv,
            *eat("*", ")"),
            C("原子"),
            If(Not(eq(result, "vptr")), [fail("E1333 对象转换需要 void 指针")]),
            If(eq(V("目标限定"), 1), [fail("E1334 对象指针转换丢失 const")]),
        ],
        "元素类133",
    )
    proc(
        "引用读路径133",
        [
            If(
                isT("."),
                [adv, C("读类成员", element, cv(tag))],
                [fail("E1335 对象引用需要成员或绑定位置")],
            )
        ],
        "对象引用133",
    )
    proc(
        "引用写路径133",
        [
            If(
                isT("."),
                [C("写入路径132", element, cv(tag))],
                [fail("E1335 对象引用需要成员或绑定位置")],
            )
        ],
        "对象引用133",
    )
    proc(
        "绑定下标对象133",
        [
            adv,
            C("实例读取", slot),
            If(
                Not(
                    anyof(
                        result,
                        [cat("objref133:ro:", target), cat("objref133:rw:", target)],
                    )
                ),
                [fail("E1336 对象引用类型不符")],
            ),
            If(
                And(eq(ro, 0), has(result, "objref133:ro:")),
                [fail("E1337 不可绑定只读对象引用")],
            ),
            *E("pop rax"),
            access("wide", size(sym)),
        ],
        "元素类133",
        "只读133",
    )
