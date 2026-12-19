"""Typed template pointer fields. Emit only Scratch procedures, never evaluate C++ here."""

POINTEES = {"u32": "pu125", "u8": "pbyte109", "bool": "pb125", "vptr": "pv125"}
POINTER_TYPES = list(POINTEES.values())


def install_typed_fields(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    tag = arg("指针类125")
    result = V("结果类型")
    integer = ["int", "u32", "bool", "u8", "char", "wchar_t", "i64", "u64"]
    proc(
        "字段指针类型125",
        [
            *choose(
                *[
                    x
                    for n, k in POINTEES.items()
                    for x in (isT(n), [add("成员类型表", k)])
                ],
                [fail("E1251 未知元素类型")],
            ),
            adv,
            take("*"),
        ],
    )
    # Keep the pointer slot distinct from its stack backing store. 绑定 reserves
    # four bytes per array element; reserve the remainder for pointer arrays.
    proc(
        "类型数组125",
        [
            C("绑定", tag, 0),
            If(Not(eq(V("数组维数"), 1)), [fail("E1252 需要一维数组")]),
            # The binder records the bottom of the array. Store its base in the
            # reserved pointer-sized slot above the data, not in element zero.
            node(
                "data_replaceitemoflist",
                dict(INDEX=size(sym), ITEM=minus(V("占用"), mul(4, V("元素数")))),
                L("偏移"),
            ),
            If(eq(tag, "pv125"), [inc("占用", mul(4, V("元素数")))]),
            If(
                gt(V("占用"), plus(2048, mul(4096, V("大入口帧")))),
                [fail("E1252 数组超出栈帧")],
            ),
            C("小端32", minus(0, V("占用"))),
            ins("typed array base", cat("488d85", V("小端"))),
            access("wide", size(sym)),
            take(";"),
        ],
        "指针类125",
    )
    proc(
        "类型寻址125",
        [
            take("["),
            C("表达式"),
            If(Not(anyof(result, integer)), [fail("E1253 指针下标需要整数")]),
            take("]"),
            *E("pop rcx", "pop rax"),
            C("扩展元素下标"),
            *choose(
                eq(tag, "pu125"),
                [ins("unsigned int stride", "488d0488")],
                eq(tag, "pv125"),
                [ins("pointer stride", "488d04c8")],
                [ins("byte stride", "488d0408")],
            ),
            *E("push rax"),
        ],
        "指针类125",
    )
    proc(
        "读类型指针125",
        [
            setv("目标限定", 0),
            setv("结果类型", tag),
            If(
                isT("["),
                [
                    C("类型寻址125", tag),
                    *choose(
                        eq(tag, "pu125"),
                        [ins("load unsigned int", "588b0050"), setv("结果类型", "u32")],
                        eq(tag, "pv125"),
                        [ins("load pointer", "58488b0050"), setv("结果类型", "vptr")],
                        [
                            ins("load byte", "580fb60050"),
                            If(
                                eq(tag, "pb125"),
                                [setv("结果类型", "bool")],
                                [setv("结果类型", "u8")],
                            ),
                        ],
                    ),
                    setv("目标限定", 0),
                ],
            ),
        ],
        "指针类125",
    )
    proc(
        "写类型元素125",
        [
            C("类型寻址125", tag),
            take("="),
            If(
                eq(tag, "pv125"),
                [C("无型指针值"), ins("store pointer", "5859488901")],
                [
                    C("表达式"),
                    If(Not(anyof(result, integer)), [fail("E1254 整数元素需要整数值")]),
                    *choose(
                        eq(tag, "pu125"),
                        [ins("store unsigned int", "58598901")],
                        eq(tag, "pb125"),
                        [C("布尔化"), ins("store bool", "58598801")],
                        [C("字节截断"), ins("store byte", "58598801")],
                    ),
                ],
            ),
        ],
        "指针类125",
    )
    proc(
        "类型指针右值125",
        [
            take("="),
            If(
                And(anyof(t, ["nullptr", "0"]), eq(nextT, ";")),
                [adv, *E("xor eax, eax", "push rax")],
                [
                    C("表达式"),
                    If(Not(eq(result, tag)), [fail("E1255 指针元素类型不符")]),
                    If(eq(V("目标限定"), 1), [fail("E503 指针转换丢失 const 限定")]),
                ],
            ),
        ],
        "指针类125",
    )
    proc(
        "写类型字段125",
        [
            If(
                isT("["),
                [ins("typed pointer base", "58488b0050"), C("写类型元素125", tag)],
                [C("类型指针右值125", tag), ins("bind typed pointer", "5859488901")],
            )
        ],
        "指针类125",
    )
    proc(
        "写类型变量125",
        [
            adv,
            If(
                isT("["),
                [
                    If(gt(index("只读目标", a), 0), [fail("E502 不可通过指针写入 const 目标")]),
                    access("reference", a),
                    *E("push rax"),
                    C("写类型元素125", item("类型", a)),
                ],
                [
                    If(gt(item("维数", a), 0), [fail("E1256 数组不可重绑")]),
                    C("类型指针右值125", item("类型", a)),
                    *E("pop rax"),
                    access("wide", a),
                ],
            ),
        ],
        "值",
    )
