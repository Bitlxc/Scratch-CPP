"""Block-side declarations and LLP64 layout for C interfaces. No Python source parsing."""


def install_c_types(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    tag = arg("标签名")
    anon = arg("匿名")
    base = V("声明基本型")
    sig = V("别名签名")
    alias = V("新别名")
    extent = V("结构尺寸")
    alignment = V("结构对齐")
    width = V("声明宽度")
    align = V("声明对齐")
    field = V("声明字段")

    def valid():
        return If(Not(one(char(t), letter)), [fail("E1040 需要标识符")])

    def setat(n, i, v):
        return node("data_replaceitemoflist", dict(INDEX=i, ITEM=v), L(n))

    def padded(n, k):
        return plus(n, math("mod")(minus(0, n), k))

    def store_alias():
        return [
            C("查类型别名", alias),
            If(
                gt(V("别名序号"), 0),
                [
                    If(
                        Not(exact(item("类型别名签名", V("别名序号")), sig)),
                        [fail("E1032 冲突的类型别名")],
                    )
                ],
                [add("类型别名表", alias), add("类型别名签名", sig)],
            ),
        ]

    def size_pair(n):
        return [setv("声明宽度", n), setv("声明对齐", n)]

    # Scan tags exactly: Scratch's default list lookup is case-insensitive.
    atag = V("结构类型号")
    proc(
        "查结构标签",
        [
            setv("结构类型号", size("结构标签")),
            loop(Or(eq(atag, 0), exact(item("结构标签", atag), a)), inc("结构类型号", -1)),
        ],
        "值",
    )
    proc(
        "确保结构标签",
        [
            C("查结构标签", a),
            If(
                eq(atag, 0),
                [
                    add("结构标签", a),
                    add("结构大小", 0),
                    add("结构对齐表", 0),
                    setv("结构类型号", size("结构标签")),
                ],
            ),
        ],
        "值",
    )
    proc("前置结构声明", [adv, valid(), C("确保结构标签", cat("struct ", t)), adv, take(";")])
    proc(
        "限定声明型",
        [
            If(
                isT("const"),
                [adv, C("声明非限定型"), setv("声明基本型", cat("const ", base))],
                [C("声明非限定型")],
            )
        ],
    )
    proc(
        "声明非限定型",
        [
            If(
                isT("struct"),
                [
                    adv,
                    valid(),
                    setv("声明基本型", cat("struct ", t)),
                    C("确保结构标签", base),
                    adv,
                    loop(Not(isT("*")), append("声明基本型", "*"), adv),
                ],
                [
                    C("查结构标签", cat("struct ", t)),
                    If(
                        And(gt(atag, 0), eq(index("类型别名表", t), 0)),
                        [
                            setv("声明基本型", cat("struct ", t)),
                            adv,
                            loop(Not(isT("*")), append("声明基本型", "*"), adv),
                        ],
                        [C("别名基本型"), If(eq(V("声明基本型"), "long long"), [setv("声明基本型", "i64")])],
                    ),
                ],
            )
        ],
    )
    proc(
        "C结构别名",
        [
            adv,
            If(
                eq(nextT, "{"),
                [adv, C("C结构布局", cat("@anon", idx), 1)],
                [
                    C("限定声明型"),
                    setv("别名签名", base),
                    valid(),
                    setv("新别名", t),
                    adv,
                    take(";"),
                    *store_alias(),
                ],
            ),
        ],
    )
    proc(
        "C枚举别名",
        [
            *eat("typedef", "enum", "{"),
            setv("枚举值", 0),
            loop(
                isT("}"),
                valid(),
                add("常量名", t),
                adv,
                If(
                    isT("="),
                    [
                        adv,
                        If(Not(one(char(t), digit)), [fail("E1041 需要枚举整数初值")]),
                        setv("枚举值", t),
                        adv,
                    ],
                ),
                add("常量值", V("枚举值")),
                inc("枚举值"),
                If(Not(isT("}")), [take(",")]),
            ),
            adv,
            valid(),
            setv("新别名", t),
            adv,
            take(";"),
            setv("别名签名", "int"),
            *store_alias(),
        ],
    )
    proc(
        "C结构布局",
        [
            C("确保结构标签", cat("struct ", tag)),
            If(gt(item("结构大小", atag), 0), [fail(cat("E1042 结构体重复定义 ", tag))]),
            If(eq(anon, 0), [adv]),
            take("{"),
            setv("结构尺寸", 0),
            setv("结构对齐", 1),
            loop(isT("}"), C("C字段声明", tag)),
            take("}"),
            C("查结构标签", cat("struct ", tag)),
            If(eq(extent, 0), [setv("结构尺寸", 1)]),
            setat("结构大小", atag, padded(extent, alignment)),
            setat("结构对齐表", atag, alignment),
            If(
                eq(anon, 1),
                [valid(), setv("新别名", t), adv, setv("别名签名", cat("struct ", tag)), *store_alias()],
            ),
            take(";"),
        ],
        "标签名",
        "匿名",
    )
    proc(
        "C字段声明",
        [
            C("限定声明型"),
            setv("别名签名", base),
            If(
                isT("("),
                [
                    *eat("(", "*"),
                    valid(),
                    setv("声明字段", t),
                    adv,
                    take(")"),
                    append("别名签名", "(*)"),
                    C("C参数列表"),
                    *size_pair(8),
                ],
                [valid(), setv("声明字段", t), adv, C("声明型尺寸", base)],
            ),
            If(gt(index("C字段键", cat(tag, "::", field)), 0), [fail("E1043 重复的结构字段")]),
            setv("结构尺寸", padded(extent, align)),
            add("C字段键", cat(tag, "::", field)),
            add("C字段签名", sig),
            add("C字段偏移", extent),
            inc("结构尺寸", width),
            If(gt(align, alignment), [setv("结构对齐", align)]),
            take(";"),
        ],
        "标签名",
    )
    proc(
        "声明型尺寸",
        [
            *choose(
                Or(exact(char(a, length(a)), "*"), has(a, "(*)(")),
                size_pair(8),
                anyof(a, ["char", "unsigned char", "bool"]),
                size_pair(1),
                anyof(a, ["short", "unsigned short", "wchar_t"]),
                size_pair(2),
                anyof(a, ["int", "unsigned int", "long", "unsigned long", "float"]),
                size_pair(4),
                anyof(a, ["double", "size_t", "long long", "unsigned long long"]),
                size_pair(8),
                [
                    C("查结构标签", a),
                    If(
                        Or(eq(atag, 0), Not(gt(item("结构大小", atag), 0))),
                        [fail(cat("E1044 需要完整对象类型 ", a))],
                    ),
                    setv("声明宽度", item("结构大小", atag)),
                    setv("声明对齐", item("结构对齐表", atag)),
                ],
            )
        ],
        "值",
    )
    proc(
        "C类型大小",
        [
            *eat("sizeof", "("),
            C("限定声明型"),
            take(")"),
            C("声明型尺寸", base),
            If(ok, [C("立即数", width), *E("push rax"), setv("结果类型", "int")]),
        ],
    )
    proc(
        "C参数列表",
        [
            take("("),
            append("别名签名", "("),
            If(
                And(isT("void"), eq(nextT, ")")),
                [adv],
                [
                    If(
                        Not(isT(")")),
                        [C("别名形参"), loop(Not(isT(",")), adv, append("别名签名", ","), C("别名形参"))],
                    )
                ],
            ),
            take(")"),
            append("别名签名", ")"),
        ],
    )
    proc(
        "C函数原型",
        [
            C("限定声明型"),
            setv("别名签名", base),
            valid(),
            setv("C原型名", t),
            adv,
            C("C参数列表"),
            take(";"),
            C("记录C原型", V("C原型名")),
        ],
    )
    proc(
        "记录C原型",
        [
            If(
                gt(index("C外部声明", a), 0),
                [
                    If(
                        Not(exact(item("C外部签名", index("C外部声明", a)), sig)),
                        [fail("E1045 C 函数声明冲突")],
                    )
                ],
                [add("C外部声明", a), add("C外部签名", sig)],
            )
        ],
        "值",
    )
