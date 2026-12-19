"""Windows 16-bit wchar_t operations: code units, borrowed pointers and writable buffers."""


def install_wchar(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    ro = "wro108"
    rw = "wrw108"
    out = "wslot108"
    buf = "wbuf108"
    wc = "wchar_t"
    ty = item("类型", a)
    typ108 = V("宽字符类型")
    k = V("结果类型")

    def require(types, error):
        return If(Not(anyof(k, types)), [fail(error)])

    def addr():
        return If(
            eq(ty, buf),
            [access("reference", a), setv("结果类型", rw)],
            [access("reference", a), setv("结果类型", ty)],
        )

    load = [ins("zero extend word", "580fb70050"), setv("结果类型", wc)]
    proc(
        "宽字符函数",
        [
            If(
                isT("const"),
                [adv, adv, C("函数", nextT, ro)],
                [If(eq(nextT, "*"), [adv, C("函数", nextT, rw)], [C("函数", nextT, wc)])],
            )
        ],
    )
    proc(
        "宽字符形参",
        [
            adv,
            setv("宽字符类型", wc),
            If(
                isT("*"),
                [
                    adv,
                    If(
                        eq(V("形参限定"), 1),
                        [
                            setv("形参限定", 0),
                            If(isT("*"), [adv, setv("宽字符类型", out)], [setv("宽字符类型", ro)]),
                        ],
                        [setv("宽字符类型", rw)],
                    ),
                ],
            ),
            append("签名", cat("_", typ108)),
            C("绑定", typ108, 1),
        ],
    )
    proc(
        "宽字符声明",
        [
            setv("宽字符类型", rw),
            If(isT("const"), [adv, setv("宽字符类型", ro)]),
            take("wchar_t"),
            *choose(
                isT("*"),
                [adv, C("绑定", typ108, 0), If(isT("="), [adv, C("宽指针初始化", size(sym))])],
                eq(nextT, "["),
                [
                    C("绑定", buf, 0),
                    If(Or(Not(eq(rank, 1)), gt(count, 1024)), [fail("E1081 需要一维宽字符缓冲区")]),
                    C("分配区", mul(2, count)),
                    access("wide", size(sym)),
                ],
                [
                    C("绑定", wc, 0),
                    take("="),
                    C("表达式"),
                    C("宽字符检查"),
                    ins("narrow word", "580fb7c0"),
                    access("store", size(sym)),
                ],
            ),
            take(";"),
        ],
    )
    proc(
        "宽指针初始化",
        [
            C("表达式"),
            If(
                eq(ty, ro),
                [require([rw, ro], "E1082 需要宽字符指针")],
                [require([rw], "E1083 需要可写宽字符指针")],
            ),
            *E("pop rax"),
            access("wide", a),
        ],
        "值",
    )
    proc("宽字符检查", [require([wc, "char", "int", "u32", "u8", "i64", "u64"], "E1084 宽字符需要整数")])
    proc(
        "宽指针取址",
        [
            adv,
            C("查变量", t),
            C("检查写入", slot),
            access("address", slot),
            *E("push rax"),
            setv("结果类型", out),
            adv,
        ],
    )
    proc(
        "宽字符下标",
        [
            take("["),
            C("表达式"),
            require(["int", "u32", "char"], "E1085 宽字符下标需要整数"),
            take("]"),
            ins("index UTF-16 unit", "59584863c9488d044850"),
        ],
    )
    proc(
        "宽指针读取",
        [
            addr(),
            *E("push rax"),
            If(
                isT("["),
                [If(eq(ty, out), [fail("E1086 请使用解引用读取二级指针")]), C("宽字符下标"), *load],
            ),
        ],
        "值",
    )
    proc(
        "宽指针写入",
        [
            C("检查写入", a),
            adv,
            *choose(
                isT("["),
                [
                    If(Not(anyof(ty, [rw, buf])), [fail("E1087 不能写入只读宽字符")]),
                    addr(),
                    *E("push rax"),
                    C("宽字符下标"),
                    C("写入宽字符"),
                ],
                eq(ty, buf),
                [fail("E1088 不可重绑宽字符数组")],
                anyof(t, ["++", "--"]),
                [
                    access("reference", a),
                    If(isT("++"), [ins("advance word", "4883c002")], [ins("retreat word", "4883e802")]),
                    adv,
                    access("wide", a),
                ],
                [take("="), C("宽指针初始化", a)],
            ),
            take(";"),
        ],
        "值",
    )
    proc(
        "写入宽字符",
        [take("="), C("表达式"), C("宽字符检查"), ins("store UTF-16 code unit", "5859668901")],
    )
    proc(
        "写回宽指针",
        [
            take("="),
            C("表达式"),
            require([rw, ro], "E1082 需要宽字符指针"),
            ins("write borrowed wchar pointer", "5859488901"),
        ],
    )
    proc(
        "宽指针运算",
        [
            If(
                anyof(b, ["==", "!="]),
                [C("比较地址", b)],
                [
                    If(Not(anyof(b, ["+", "-"])), [fail("E1085 不支持此宽指针运算")]),
                    require(["int", "u32"], "E1085 需要整数偏移"),
                    ins("pop offset and base", "59584863c9"),
                    If(eq(b, "-"), [ins("negate index", "48f7d9")]),
                    ins("offset by words", "488d044850"),
                    setv("结果类型", a),
                ],
            )
        ],
        "值",
        "操作",
    )
    proc(
        "宽返回检查",
        [
            If(
                eq(V("本函数返回"), ro),
                [require([ro, rw], "E1082 需要宽字符指针")],
                [require([rw], "E1083 需要可写宽字符指针")],
            )
        ],
    )

    # Windows wchar_t is one unsigned 16-bit unit. Convert the value on the stack.
    proc(
        "宽字符转换111",
        [C("宽字符检查"), ins("zero extend low UTF-16 word", "580fb7c050"), setv("结果类型", "wchar_t")],
    )
