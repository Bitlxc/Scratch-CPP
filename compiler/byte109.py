"""Unsigned byte scalars, load/store narrowing and one-byte-stride pointers."""


def install_byte(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    u = "u8"
    ptr = "pbyte109"
    buf = "bytebuf109"
    ro = "robyte113"
    kind = V("结果类型")
    st = item("类型", a)
    proc(
        "字节截断",
        [
            If(
                Not(
                    anyof(
                        kind, ["int", "u32", "i64", "u64", "char", "bool", "wchar_t", u]
                    )
                ),
                [fail("E1091 字节值需要整数")],
            ),
            ins("narrow unsigned byte", "580fb6c050"),
            setv("结果类型", u),
        ],
    )
    proc(
        "只读字节局部113",
        [
            adv,
            C("标量别名使用"),
            take("u8"),
            take("*"),
            C("绑定", ro, 0),
            take("="),
            C("表达式"),
            If(Not(anyof(kind, [ptr, ro])), [fail("E1093 需要字节指针")]),
            *E("pop rax"),
            access("wide", size(sym)),
            take(";"),
        ],
    )
    proc("字节转换", [adv, take("("), C("表达式"), take(")"), C("字节截断")])
    proc(
        "字节形参",
        [
            adv,
            If(
                isT("*"),
                [
                    adv,
                    If(
                        eq(V("形参限定"), 1),
                        [
                            setv("形参限定", 0),
                            append("签名", "_" + ro),
                            C("绑定", ro, 1),
                        ],
                        [append("签名", "_" + ptr), C("绑定", ptr, 1)],
                    ),
                ],
                [append("签名", "_" + u), C("绑定", u, 1)],
            ),
        ],
    )
    proc(
        "字节局部",
        [
            adv,
            *choose(
                isT("*"),
                [
                    adv,
                    C("绑定", ptr, 0),
                    take("="),
                    C("表达式"),
                    If(Not(eq(kind, ptr)), [fail("E1093 需要字节指针")]),
                    *E("pop rax"),
                    access("wide", size(sym)),
                ],
                eq(nextT, "["),
                [
                    C("绑定", buf, 0),
                    If(Not(eq(V("数组维数"), 1)), [fail("E1094 需要一维字节数组")]),
                    C("分配区", V("元素数")),
                    access("wide", size(sym)),
                ],
                [C("声明一项", u), loop(isT(";"), take(","), C("声明一项", u))],
            ),
            take(";"),
        ],
    )
    proc(
        "字节基址",
        [
            access("reference", a),
            *E("push rax"),
            If(eq(st, ro), [setv("结果类型", ro)], [setv("结果类型", ptr)]),
        ],
        "值",
    )
    proc(
        "字节指针读取",
        [
            C("字节基址", a),
            If(
                isT("["),
                [C("字符寻址"), ins("byte load", "580fb60050"), setv("结果类型", u)],
            ),
        ],
        "值",
    )
    proc(
        "字节间接写",
        [take("="), C("表达式"), C("字节截断"), ins("byte store", "58598801")],
    )
    proc(
        "字节指针写",
        [
            C("检查写入", a),
            adv,
            *choose(
                isT("["),
                [
                    If(eq(st, ro), [fail("E1138 常量数组不可写")]),
                    C("字节基址", a),
                    C("字符寻址"),
                    C("字节间接写"),
                ],
                eq(st, buf),
                [fail("E1094 数组不可整体赋值")],
                anyof(t, ["++", "--"]),
                [
                    access("reference", a),
                    If(
                        isT("++"),
                        [ins("advance byte", "4883c001")],
                        [ins("retreat byte", "4883e801")],
                    ),
                    access("wide", a),
                    adv,
                ],
                [fail("E1093 不支持的字节指针写入")],
            ),
            take(";"),
        ],
        "值",
    )
    proc(
        "字节自增减",
        [
            C("检查写入", a),
            access("load", a),
            If(
                eq(b, "++"),
                [ins("increment byte", "83c001")],
                [ins("decrement byte", "83e801")],
            ),
            ins("truncate byte", "0fb6c0"),
            access("store", a),
        ],
        "值",
        "操作",
    )
