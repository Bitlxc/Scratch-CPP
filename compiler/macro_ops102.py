"""Emit block procedures for preprocessing replacement-list operators."""


def install_macro_ops(env, ctx):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    scan = ctx["scan"]
    body = ctx["body"]
    argno = ctx["argno"]
    diag = ctx["diag"]
    tail = ctx["tail"]
    change = ctx["change"]
    out = "预替换词"
    token = item("预正文", body)
    pointer = V("预实位")
    pending = V("待拼接")
    empty = V("左空元")
    pasted = V("拼接结果")
    j = V("拼接检查位")

    def after(n):
        return item("Token", plus(scan, n))

    proc(
        "宏运算定义",
        [
            If(
                And(
                    exact(after(1), "#"), eq(item("词地址", plus(scan, 1)), plus(item("词地址", scan), 1))
                ),
                [
                    If(
                        Or(eq(size("预正文"), item("预正文始")), Not(lt(plus(scan, 1), tail))),
                        diag("E827 ## 需要左右操作数"),
                    ),
                    If(exact(item("预正文"), "##"), diag("E827 不能连续使用 ##")),
                    inc("预扫描"),
                    change("Token", scan, "##"),
                ],
                [C("查预形参", after(1)), If(eq(V("预参号"), 0), diag("E828 # 后需要宏形参"))],
            )
        ],
    )
    # Paste only the boundary tokens of multi-token arguments. The normal expansion
    # loop rescans the resulting replacement list at the invocation position.
    proc(
        "宏正文一项",
        choose(
            exact(token, "##"),
            [setv("待拼接", 1)],
            exact(token, "#"),
            [inc("预正文位"), C("宏字符串化", argno)],
            eq(argno, 0),
            [C("宏输出词", token)],
            [
                setv("预实位", item("预实参始", argno)),
                If(
                    eq(pointer, item("预实参末", argno)),
                    [If(eq(pending, 0), [setv("左空元", 1)]), setv("待拼接", 0)],
                    [
                        loop(
                            Not(lt(pointer, item("预实参末", argno))),
                            C("宏输出词", item("Token", pointer)),
                            inc("预实位"),
                        )
                    ],
                ),
            ],
        ),
    )
    proc(
        "宏输出词",
        [
            If(
                And(eq(pending, 1), eq(empty, 0)),
                [setv("拼接结果", cat(item(out), a)), C("检查拼接"), change(out, size(out), pasted)],
                [add(out, a)],
            ),
            setv("待拼接", 0),
            setv("左空元", 0),
        ],
        "值",
    )
    proc(
        "检查拼接",
        [
            If(
                one(char(pasted), letter + digit),
                [
                    setv("拼接检查位", 2),
                    loop(
                        gt(j, length(pasted)),
                        If(Not(one(char(pasted, j), letter + digit)), [fail("E827 拼接不能形成一个词")]),
                        inc("拼接检查位"),
                    ),
                ],
                [
                    If(
                        Not(
                            anyof(
                                pasted,
                                [
                                    "==",
                                    "!=",
                                    "<=",
                                    ">=",
                                    "++",
                                    "--",
                                    "->",
                                    "<<",
                                    ">>",
                                    "&&",
                                    "||",
                                    "+=",
                                    "-=",
                                    "*=",
                                    "/=",
                                    "%=",
                                    "^=",
                                    "&=",
                                    "|=",
                                    "::",
                                ],
                            )
                        ),
                        [fail("E827 拼接不能形成一个词")],
                    )
                ],
            )
        ],
    )
    # Stringify raw spelling, preserving adjacency, reducing inter-token gaps to one space.
    prev = minus(pointer, 1)
    raw = item("Token", pointer)
    ch = char(raw, V("字符串化位"))
    proc(
        "宏字符串化",
        [
            setv("宏引文", quote),
            setv("预实位", item("预实参始", a)),
            loop(
                Not(lt(pointer, item("预实参末", a))),
                If(
                    And(
                        gt(pointer, item("预实参始", a)),
                        gt(
                            item("词地址", pointer),
                            plus(item("词地址", prev), length(item("Token", prev))),
                        ),
                    ),
                    [append("宏引文", " ")],
                ),
                setv("字符串化位", 1),
                repeat(
                    length(raw),
                    If(Or(exact(ch, quote), exact(ch, "\\")), [append("宏引文", "\\")]),
                    append("宏引文", ch),
                    inc("字符串化位"),
                ),
                inc("预实位"),
            ),
            C("宏输出词", cat(V("宏引文"), quote)),
        ],
        "值",
    )
