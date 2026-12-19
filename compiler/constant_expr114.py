"""Scratch-side integral constant expressions for 32-bit LLP64 declarations."""


def install_constant_expr(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    val = V("常式值")
    ty = V("常式型")
    depth = V("常式深度")
    ident = V("常式名称")
    target = V("常式目标")
    entry = V("文件常量号")
    mod = math("mod")
    div = math("divide")
    M = 4294967296

    def floor(x):
        return node("operator_mathop", {"NUM": x}, {"OPERATOR": ["floor", None]})

    def need(test, msg):
        return If(Not(test), [fail(msg)])

    def put(x):
        return setv("常式值", x)

    def cast(k):
        return [setv("常式型", k), C("规整常式")]

    def unsigned_type(tok):
        return Or(
            eq(tok, "unsigned"),
            eq(item("类型别名签名", index("类型别名表", tok)), "unsigned int"),
        )

    proc(
        "规整常式",
        [
            If(
                eq(ty, "u32"),
                [put(mod(val, M))],
                [put(minus(mod(plus(val, 2147483648), M), 2147483648))],
            )
        ],
    )
    proc(
        "常式整数声明",
        [
            If(isT("static"), [adv]),
            If(anyof(t, ["const", "constexpr"]), [adv], [fail("E1140 需要 const")]),
            If(isT("unsigned"), [C("无符号类型")]),
            If(gt(index("类型别名表", t), 0), [C("标量别名使用")]),
            need(anyof(t, ["int", "u32"]), "E1140 需要 32 位整型"),
            setv("常式目标", t),
            adv,
            need(one(char(t), letter), "E1105 需要常量名称"),
            setv("常式名称", t),
            C("查文件常量", t),
            need(
                And(
                    And(eq(entry, 0), eq(constid(t), 0)),
                    And(eq(index("表名113", t), 0), eq(index("外部变量", t), 0)),
                ),
                "E1106 重复文件常量",
            ),
            adv,
            take("="),
            setv("常式深度", 0),
            C("常式或"),
            take(";"),
            If(
                ok,
                [
                    *cast(target),
                    add("文件常量表", ident),
                    add("文件常量类型", target),
                    add("文件常量高", 0),
                    add("文件常量低", val),
                ],
            ),
        ],
    )
    proc(
        "常式引用",
        [
            C("查文件常量", t),
            *choose(
                gt(entry, 0),
                [
                    setv("常式型", item("文件常量类型", entry)),
                    need(anyof(ty, ["int", "u32"]), "E1141 不支持宽整数常式"),
                    put(item("文件常量低", entry)),
                    C("规整常式"),
                ],
                gt(constid(t), 0),
                [setv("常式型", "int"), put(item("常量值", constid(t)))],
                [fail("E1107 需要已定义的整型常量")],
            ),
            adv,
        ],
    )
    proc(
        "常式字面量",
        [
            C("读取整数双字", t),
            C("检查常量字面量"),
            need(eq(V("宽高"), 0), "E1141 不支持宽整数常式"),
            need(anyof(V("宽后缀"), ["", "u"]), "E1141 不支持宽整数常式"),
            put(V("宽低")),
            need(
                Not(
                    And(
                        eq(V("宽进制"), 10),
                        And(gt(val, 2147483647), exact(V("宽后缀"), "")),
                    )
                ),
                "E1141 十进制常量超出 int",
            ),
            If(
                Or(gt(val, 2147483647), eq(V("宽后缀"), "u")),
                [setv("常式型", "u32")],
                [setv("常式型", "int")],
            ),
            adv,
        ],
    )
    proc(
        "常式一元",
        [
            inc("常式深度"),
            If(
                gt(depth, 48),
                [fail("E1142 常式嵌套过深")],
                choose(
                    And(
                        isT("("),
                        And(
                            unsigned_type(nextT),
                            Or(eq(at(2), ")"), And(eq(at(2), "int"), eq(at(3), ")"))),
                        ),
                    ),
                    [
                        inc("游标", 2),
                        If(isT("int"), [adv]),
                        take(")"),
                        C("常式一元"),
                        *cast("u32"),
                    ],
                    And(isT("("), And(eq(nextT, "int"), eq(at(2), ")"))),
                    [inc("游标", 3), C("常式一元"), *cast("int")],
                    isT("("),
                    [adv, C("常式或"), take(")")],
                    anyof(t, ["+", "-", "~"]),
                    [C("常式单目", t)],
                    one(char(t), digit),
                    [C("常式字面量")],
                    one(char(t), letter),
                    [C("常式引用")],
                    [fail("E1143 需要整型常式")],
                ),
            ),
            inc("常式深度", -1),
        ],
    )
    proc(
        "常式单目",
        [
            adv,
            C("常式一元"),
            If(
                eq(a, "-"),
                [
                    need(
                        Not(And(eq(ty, "int"), eq(val, -2147483648))),
                        "E1144 有符号溢出",
                    ),
                    put(minus(0, val)),
                ],
            ),
            If(eq(a, "~"), [put(minus(-1, val))]),
            C("规整常式"),
        ],
        "值",
    )
    # A procedure argument, unlike a global Scratch variable, survives recursion.
    levels = [
        ("常式或", ["|"]),
        ("常式异或", ["^"]),
        ("常式与", ["&"]),
        ("常式位移", ["<<", ">>"]),
        ("常式加减", ["+", "-"]),
        ("常式乘除", ["*", "/", "%"]),
    ]
    for i, (name, ops) in enumerate(levels):
        sub = levels[i + 1][0] if i + 1 < len(levels) else "常式一元"
        proc(name, [C(sub), loop(Not(anyof(t, ops)), C(name + "右项", val, t, ty))])
        proc(
            name + "右项",
            [adv, C(sub), If(ok, [C("常式合并", a, b, arg("左型"))])],
            "值",
            "操作",
            "左型",
        )
    x = V("常式左")
    y = V("常式右")
    left = arg("左型")
    signed = eq(ty, "int")
    proc(
        "常式合并",
        [
            setv("常式左", a),
            setv("常式右", val),
            If(
                anyof(b, ["<<", ">>"]),
                [setv("常式型", left), C("常式移位计算", b)],
                [
                    If(
                        Or(eq(left, "u32"), eq(ty, "u32")),
                        [
                            setv("常式型", "u32"),
                            setv("常式左", mod(x, M)),
                            setv("常式右", mod(y, M)),
                        ],
                    ),
                    *choose(
                        eq(b, "+"),
                        [put(plus(x, y))],
                        eq(b, "-"),
                        [put(minus(x, y))],
                        eq(b, "*"),
                        [
                            If(
                                signed,
                                [put(mul(x, y))],
                                [
                                    put(
                                        plus(
                                            mul(mod(x, 65536), y),
                                            mul(
                                                mul(
                                                    floor(div(x, 65536)), mod(y, 65536)
                                                ),
                                                65536,
                                            ),
                                        )
                                    )
                                ],
                            )
                        ],
                        anyof(b, ["/", "%"]),
                        [C("常式除余", b)],
                        [C("常式按位", b)],
                    ),
                    If(
                        And(signed, Or(gt(val, 2147483647), lt(val, -2147483648))),
                        [fail("E1144 有符号溢出")],
                    ),
                ],
            ),
            C("规整常式"),
        ],
        "值",
        "操作",
        "左型",
    )
    proc(
        "常式移位计算",
        [
            If(
                Or(lt(y, 0), gt(y, 31)),
                [fail("E1145 移位量应为 0 至 31")],
                [
                    put(x),
                    If(
                        eq(a, "<<"),
                        [
                            need(Or(Not(signed), Not(lt(x, 0))), "E1145 负数左移"),
                            repeat(
                                y,
                                put(mul(val, 2)),
                                If(
                                    And(signed, gt(val, 4294967295)),
                                    [fail("E1144 有符号溢出")],
                                ),
                                put(mod(val, M)),
                            ),
                        ],
                        [repeat(y, put(floor(div(val, 2))))],
                    ),
                ],
            )
        ],
        "值",
    )

    def absolute(v):
        return node("operator_mathop", {"NUM": v}, {"OPERATOR": ["abs", None]})

    proc(
        "常式除余",
        [
            If(
                eq(y, 0),
                [fail("E1146 常式除数为零")],
                [
                    need(Not(And(eq(x, -2147483648), eq(y, -1))), "E1144 有符号溢出"),
                    put(floor(div(absolute(x), absolute(y)))),
                    If(
                        Or(And(lt(x, 0), gt(y, 0)), And(gt(x, 0), lt(y, 0))),
                        [put(minus(0, val))],
                    ),
                    If(eq(a, "%"), [put(minus(x, mul(val, y)))]),
                ],
            )
        ],
        "值",
    )
    bit = V("常式位")
    p = mod(x, 2)
    r = mod(y, 2)
    proc(
        "常式按位",
        [
            put(0),
            setv("常式位", 1),
            repeat(
                32,
                If(
                    Or(
                        And(eq(a, "&"), eq(plus(p, r), 2)),
                        Or(
                            And(eq(a, "|"), gt(plus(p, r), 0)),
                            And(eq(a, "^"), Not(eq(p, r))),
                        ),
                    ),
                    [inc("常式值", bit)],
                ),
                setv("常式左", floor(div(x, 2))),
                setv("常式右", floor(div(y, 2))),
                setv("常式位", mul(bit, 2)),
            ),
            C("规整常式"),
        ],
        "值",
    )
