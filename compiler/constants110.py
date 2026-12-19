"""Translation-unit integer constants. Preserve both DWORDs through lookup and emission."""


def install_constants(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    high, low = V("宽高"), V("宽低")
    suffix = V("宽后缀")
    radix = V("宽进制")
    ty = V("文件常量型")
    key = V("文件常量名")
    names = "文件常量表"
    cursor = V("文件常量号")
    proc(
        "查文件常量",
        [
            setv("文件常量号", size(names)),
            loop(Or(eq(cursor, 0), exact(item(names, cursor), a)), inc("文件常量号", -1)),
        ],
        "值",
    )
    # LLP64: unsuffixed non-decimal literals select int or unsigned int first.
    # A 64-bit positive signed candidate may initialize an unsigned destination.
    proc(
        "检查常量字面量",
        [
            If(
                Not(
                    reduce(
                        Or,
                        [
                            exact(suffix, s)
                            for s in [
                                "",
                                "u",
                                "U",
                                "ull",
                                "uLL",
                                "Ull",
                                "ULL",
                                "llu",
                                "llU",
                                "LLu",
                                "LLU",
                            ]
                        ],
                    )
                ),
                [fail("E1101 不支持的整数字面量后缀")],
            ),
            If(
                And(eq(radix, 10), And(exact(suffix, ""), gt(high, 2147483647))),
                [fail("E1102 十进制常量需要无符号后缀")],
            ),
        ],
    )
    proc(
        "无后缀非十进制",
        [
            C("读取整数双字", a),
            C("检查常量字面量"),
            If(
                gt(high, 0),
                [
                    If(
                        And(exact(suffix, ""), lt(high, 2147483648)),
                        [fail("E1103 此字面量需要有符号 long long")],
                    ),
                    C("产生宽常量"),
                ],
                [
                    If(
                        Or(gt(low, 2147483647), has(suffix, "u")),
                        [setv("结果类型", "u32")],
                        [setv("结果类型", "int")],
                    ),
                    C("立即数", low),
                    *E("push rax"),
                ],
            ),
            adv,
        ],
        "值",
    )
    proc(
        "文件整常量",
        [
            take("static"),
            take("const"),
            If(isT("unsigned"), [C("无符号类型")]),
            If(gt(index("类型别名表", t), 0), [C("标量别名使用")]),
            If(Not(anyof(t, ["int", "u32", "u64", "i64"])), [fail("E1104 暂不支持该文件常量类型")]),
            setv("文件常量型", t),
            adv,
            If(Not(one(char(t), letter)), [fail("E1105 需要常量名称")]),
            setv("文件常量名", t),
            C("查文件常量", t),
            If(Or(gt(cursor, 0), gt(constid(t), 0)), [fail("E1106 重复文件常量")]),
            adv,
            take("="),
            If(Not(one(char(t), digit)), [fail("E1107 需要整数字面量初值")]),
            If(
                ok,
                [
                    C("读取整数双字", t),
                    C("检查常量字面量"),
                    If(
                        And(eq(ty, "int"), Or(gt(high, 0), gt(low, 2147483647))),
                        [fail("E1108 超出当前 int 常量范围")],
                    ),
                    If(Not(anyof(ty, ["u64", "i64"])), [setv("宽高", 0)]),
                    adv,
                    take(";"),
                ],
            ),
            If(
                ok,
                [
                    add(names, key),
                    add("文件常量类型", ty),
                    add("文件常量高", high),
                    add("文件常量低", low),
                ],
            ),
        ],
    )
    proc(
        "读取文件常量",
        [
            C("查文件常量", t),
            If(
                eq(cursor, 0),
                [fail(cat("未知文件常量 ", t))],
                [
                    setv("宽高", item("文件常量高", cursor)),
                    setv("宽低", item("文件常量低", cursor)),
                    setv("结果类型", item("文件常量类型", cursor)),
                    If(anyof(V("结果类型"), ["u64", "i64"]), [C("产生宽常量")], [C("立即数", low), *E("push rax")]),
                    adv,
                ],
            ),
        ],
    )
