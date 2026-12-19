"""Generate block procedures for COFF integer comparator callbacks."""

from compiler.parameters128 import COMPARATORS, CALLBACKS, install_parameters128


def install_callbacks(env):
    install_parameters128(env)
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    kind = V("结果类型")
    a121 = arg("回调序")
    ok = eq(V("错误"), "")
    fp = arg("函数名121")
    out = arg("返回121")
    dest = arg("回调槽")
    typ = item("类型", dest)

    def formal(n):
        return item("类型", n)

    def ro(n):
        return gt(index("只读目标", n), 0)

    def match(seq):
        cond = eq(t, seq[0])
        for i, w in enumerate(seq[1:], 1):
            cond = And(cond, eq(at(i), w))
        return cond

    def remember(tag, arity):
        return [
            If(
                eq(index("回调名121", fp), 0),
                [
                    add("回调名121", fp),
                    add("回调型121", tag),
                    add("回调符121", cat("fn:", fp, "$", V("签名"), "$int/", arity)),
                ],
                [
                    If(
                        Not(eq(item("回调型121", index("回调名121", fp)), tag)),
                        [fail("E1215 回调原型不一致")],
                    )
                ],
            )
        ]

    proc(
        "登记回调原型",
        [
            If(
                And(eq(out, "int"), eq(V("静态作用类"), "")),
                [
                    If(
                        And(
                            eq(V("参数数"), 2),
                            And(eq(formal(1), "int"), eq(formal(2), "int")),
                        ),
                        remember("cbii121", 2),
                    ),
                    *[
                        If(
                            And(
                                eq(V("参数数"), 3),
                                And(
                                    And(eq(formal(1), p), eq(formal(2), p)),
                                    And(eq(formal(3), "vptr"), And(ro(1), ro(2))),
                                ),
                            ),
                            remember(tag, 3),
                        )
                        for p, tag in COMPARATORS.values()
                    ],
                ],
            )
        ],
        "函数名121",
        "返回121",
    )
    simple = ["int", ",", "int", ")"]

    def signatures():
        for base, (_, tag) in COMPARATORS.items():
            spellings = [[base]]
            if base == "u32":
                spellings += [["unsigned"], ["unsigned", "int"]]
            if base == "u8":
                spellings += [["unsigned", "char"]]
            if base == "vptr":
                seq = ["void", "*", "const", "*", ","] * 2 + ["void", "*", ")"]
                yield match(seq)
                yield [*eat(*seq), setv("回调类型121", tag)]
            for words in spellings:
                seq = ["const", *words, "*", ","] * 2 + ["void", "*", ")"]
                yield match(seq)
                yield [*eat(*seq), setv("回调类型121", tag)]

    proc(
        "声明回调形参",
        [
            *eat("int", "(", "*"),
            If(Not(one(char(t), letter)), [fail("E1211 需要具名函数指针")]),
            C("绑定", "cbii121", 1),
            *eat(")", "("),
            *choose(
                match(simple),
                [*eat(*simple), setv("回调类型121", "cbii121")],
                *signatures(),
                [fail("E1212 不支持的比较回调参数列表")],
            ),
            If(
                ok,
                [
                    node(
                        "data_replaceitemoflist",
                        dict(INDEX=size(sym), ITEM=V("回调类型121")),
                        L("类型"),
                    ),
                    setv("签名", cat(V("签名"), "_", V("回调类型121"))),
                ],
            ),
        ],
    )
    proc(
        "回调地址",
        [
            C("分支", "address of callback ", "488d05", item("回调符121", a121)),
            *E("push rax"),
            setv("结果类型", item("回调型121", a121)),
            adv,
        ],
        "回调序",
    )

    def checked(types):
        return [
            C("表达式"),
            If(Not(anyof(kind, types)), [fail("E1213 比较回调实参类型不匹配")]),
            add("参数队列", kind),
        ]

    proc(
        "间接调用",
        [
            adv,
            take("("),
            If(
                anyof(typ, CALLBACKS),
                [
                    *choose(
                        *[
                            part
                            for p, tag in COMPARATORS.values()
                            for part in (eq(typ, tag), checked([p]))
                        ],
                        [fail("E1213 未知指针回调")],
                    ),
                    take(","),
                    *choose(
                        *[
                            part
                            for p, tag in COMPARATORS.values()
                            for part in (eq(typ, tag), checked([p]))
                        ],
                        [fail("E1213 未知指针回调")],
                    ),
                    take(","),
                    C("无型指针值"),
                    add("参数队列", "vptr"),
                ],
                [
                    *checked(["int", "char", "bool"]),
                    take(","),
                    *checked(["int", "char", "bool"]),
                ],
            ),
            If(Not(isT(")")), [fail("E1214 比较回调参数个数不匹配")]),
            take(")"),
            If(
                ok,
                [
                    If(anyof(typ, CALLBACKS), [C("准备参数", 3)], [C("准备参数", 2)]),
                    access("reference", dest),
                    ins("indirect call rax", "ffd0"),
                    ins("restore caller stack", "488b642440"),
                    If(
                        anyof(typ, CALLBACKS),
                        [ins("discard three callback args", "4883c418")],
                        [ins("discard two callback args", "4883c410")],
                    ),
                    *E("push rax"),
                    setv("结果类型", "int"),
                ],
            ),
        ],
        "回调槽",
    )

    def known(x):
        return And(eq(index(sym, x), 0), gt(index("回调名121", x), 0))

    return [
        And(eq(V("COFF开关"), 1), And(known(t), anyof(nextT, [",", ")"]))),
        [C("回调地址", index("回调名121", t))],
        And(eq(V("COFF开关"), 1), And(isT("&"), known(nextT))),
        [adv, C("回调地址", index("回调名121", t))],
    ]
