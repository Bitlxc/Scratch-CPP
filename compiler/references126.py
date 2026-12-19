"""COFF class-template element references and int/unsigned subscript overloads."""

from compiler.typed_fields125 import POINTEES


def install_references126(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    ref = arg("引用型126")
    base = V("引用元素126")
    idx_type = V("下标型126")
    key = V("下标键126")
    qualifier = V("下标限定126")
    dst = arg("下标目标126")

    def signature(cl, ix, cv):
        return cat(cl, "::operator[]#", ix, "#", cv)

    proc(
        "声明引用方法126",
        [
            setv("引用限定126", "rw"),
            If(isT("const"), [setv("引用限定126", "ro"), adv]),
            add("方法类型", cat("ref126:", V("引用限定126"), ":", t)),
            adv,
            take("&"),
            C("方法签名", owner),
        ],
        "类",
    )
    # Preserve the parameter tokens for the lazy method emitter. At this point
    # the cursor is immediately before the opening parenthesis.
    proc(
        "登记下标126",
        [
            *eat("operator", "[", "]"),
            If(
                Not(And(isT("("), anyof(at(1), ["unsigned", "int", "u32"]))),
                [fail("E1261 下标形参需要 int 或 unsigned")],
            ),
            If(
                eq(at(1), "int"), [setv("下标型126", "int")], [setv("下标型126", "u32")]
            ),
            setv("下标限定126", "rw"),
            If(
                And(eq(at(1), "unsigned"), eq(at(2), "int")),
                [
                    If(Not(eq(at(4), ")")), [fail("E1261 需要一个具名下标参数")]),
                    If(eq(at(5), "const"), [setv("下标限定126", "ro")]),
                ],
                [
                    If(Not(eq(at(3), ")")), [fail("E1261 需要一个具名下标参数")]),
                    If(eq(at(4), "const"), [setv("下标限定126", "ro")]),
                ],
            ),
            setv("下标键126", signature(owner, idx_type, qualifier)),
            If(gt(index("成员名", key), 0), [fail("E1262 下标重载签名重复")]),
            add("下标类126", owner),
            add("成员名", key),
        ],
        "类",
    )
    # A non-const object prefers a mutable receiver. Never remove const to
    # make a candidate viable; keep the address until the context is known.
    cl = item("类型", a)
    readonly = gt(index("只读槽", a), 0)
    proc(
        "调用下标126",
        [
            take("["),
            C("表达式"),
            take("]"),
            If(
                Not(anyof(kind, ["int", "u32", "char", "bool", "u8"])),
                [fail("E1263 需要整数下标")],
            ),
            If(eq(kind, "u32"), [setv("下标型126", "u32")], [setv("下标型126", "int")]),
            setv("下标键126", ""),
            C("匹配下标126", cl, idx_type, plus(0, readonly)),
            If(
                eq(key, ""),
                [
                    If(
                        eq(idx_type, "int"),
                        [C("匹配下标126", cl, "u32", plus(0, readonly))],
                        [C("匹配下标126", cl, "int", plus(0, readonly))],
                    )
                ],
            ),
            If(
                eq(key, ""), [fail("E1264 没有可用的下标重载")], [C("执行下标126", key)]
            ),
        ],
        "值",
    )
    proc(
        "匹配下标126",
        [
            If(
                And(
                    eq(arg("只读126"), 0),
                    gt(index("成员名", signature(owner, b, "rw")), 0),
                ),
                [setv("下标键126", signature(owner, b, "rw"))],
                [
                    If(
                        gt(index("成员名", signature(owner, b, "ro")), 0),
                        [setv("下标键126", signature(owner, b, "ro"))],
                    )
                ],
            )
        ],
        "类",
        "操作",
        "只读126",
    )
    proc(
        "执行下标126",
        [
            C("请求方法124", dst),
            C("分支", "call ", "e8", cat("fn:", dst, "/2")),
            ins("discard index and receiver", "4883c410"),
            *E("push rax"),
            setv("结果类型", item("方法类型", index("成员名", dst))),
        ],
        "下标目标126",
    )
    ptrs = {"int": "ptr", **POINTEES}
    proc(
        "返回引用126",
        [
            If(isT("this"), eat("this", "->")),
            C("查名字", t),
            If(
                Not(And(eq(item("引用", slot), 9), eq(nextT, "["))),
                [fail("E1265 引用返回需要指针字段元素")],
            ),
            If(
                And(eq(V("只读自身"), 1), has(ref, ":rw:")),
                [fail("E1266 只读方法不可返回可写元素引用")],
            ),
            *choose(
                *[
                    x
                    for typ, ptr in ptrs.items()
                    for x in (
                        has(ref, cat(":", typ)),
                        [
                            If(
                                Not(eq(item("类型", slot), ptr)),
                                [fail("E1267 引用元素类型不符")],
                            ),
                            access("reference", slot),
                            *E("push rax"),
                            adv,
                            C("类型寻址125", "pu125" if typ == "int" else ptr),
                        ],
                    )
                ],
                [fail("E1267 不支持此引用类型")],
            ),
            If(Not(isT(";")), [fail("E1265 需要直接返回元素")]),
        ],
        "引用型126",
    )
    proc(
        "取引用126",
        [
            *choose(
                *[
                    x
                    for typ in ptrs
                    for x in (
                        has(ref, cat(":", typ)),
                        [
                            ins(
                                "load element reference",
                                {
                                    "int": "588b0050",
                                    "u32": "588b0050",
                                    "vptr": "58488b0050",
                                }.get(typ, "580fb60050"),
                            ),
                            setv("结果类型", typ),
                        ],
                    )
                ],
                [fail("E1267 未知引用元素")],
            )
        ],
        "引用型126",
    )
    proc(
        "写引用126",
        [
            If(has(ref, ":ro:"), [fail("E1268 不可写入只读元素引用")]),
            If(
                ok,
                [
                    *choose(
                        has(ref, ":vptr"),
                        [
                            take("="),
                            C("无型指针值"),
                            ins("store pointer reference", "5859488901"),
                        ],
                        has(ref, ":u8"),
                        [C("字节间接写")],
                        has(ref, ":bool"),
                        [
                            take("="),
                            C("表达式"),
                            C("布尔化"),
                            ins("store bool reference", "58598801"),
                        ],
                        [C("写元素", t)],
                    )
                ],
            ),
        ],
        "引用型126",
    )
