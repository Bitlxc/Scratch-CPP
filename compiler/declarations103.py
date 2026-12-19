"""Parse C-style type declarations in the block frontend. Alias records are per unit."""


def install_declarations(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    base = V("声明基本型")
    alias = V("新别名")
    signature = V("别名签名")

    def identifier():
        return If(Not(one(char(t), letter)), [fail("E1031 需要别名标识符")])

    proc(
        "登记类型别名",
        [
            take("typedef"),
            C("限定声明型"),
            setv("别名签名", base),
            If(
                isT("("),
                [
                    adv,
                    take("*"),
                    identifier(),
                    setv("新别名", t),
                    adv,
                    *eat(")", "("),
                    append("别名签名", "(*)("),
                    If(
                        And(isT("void"), eq(nextT, ")")),
                        [adv],
                        [
                            If(
                                Not(isT(")")),
                                [
                                    C("别名形参"),
                                    loop(Not(isT(",")), adv, append("别名签名", ","), C("别名形参")),
                                ],
                            )
                        ],
                    ),
                    take(")"),
                    append("别名签名", ")"),
                ],
                [identifier(), setv("新别名", t), adv],
            ),
            take(";"),
            If(gt(index("类别名130", alias),0), [fail("E1302 类型别名冲突")]),
            C("查类型别名", alias),
            If(
                gt(V("别名序号"), 0),
                [
                    If(
                        Not(exact(item("类型别名签名", V("别名序号")), signature)),
                        [fail(cat("E1032 冲突的类型别名 ", alias))],
                    )
                ],
                [add("类型别名表", alias), add("类型别名签名", signature)],
            ),
        ],
    )
    proc(
        "查类型别名",
        [
            setv("别名序号", size("类型别名表")),
            loop(
                Or(eq(V("别名序号"), 0), exact(item("类型别名表", V("别名序号")), a)), inc("别名序号", -1)
            ),
        ],
        "值",
    )
    proc(
        "别名基本型",
        [
            setv("声明基本型", ""),
            If(
                anyof(t, ["unsigned", "signed"]),
                [If(isT("unsigned"), [setv("声明基本型", "unsigned ")]), adv],
            ),
            *choose(
                anyof(t, ["char", "short", "long", "int"]),
                [
                    append("声明基本型", t),
                    adv,
                    If(And(isT("long"), has(base, "long")), [append("声明基本型", " long"), adv]),
                    If(And(isT("int"), Or(has(base, "long"), has(base, "short"))), [adv]),
                ],
                Not(eq(base, "")),
                [append("声明基本型", "int")],
                anyof(t, ["void", "bool", "double", "float", "wchar_t", "size_t"]),
                [setv("声明基本型", t), adv],
                [
                    C("查类型别名", t),
                    If(eq(V("别名序号"), 0), [fail(cat("E1033 未知别名基础类型 ", t))]),
                    setv("声明基本型", item("类型别名签名", V("别名序号"))),
                    adv,
                ],
            ),
            loop(Not(isT("*")), append("声明基本型", "*"), adv),
        ],
    )
    proc(
        "别名形参",
        [
            C("限定声明型"),
            If(eq(base, "void"), [fail("E1034 void 只能单独出现")]),
            append("别名签名", base),
            If(one(char(t), letter), [adv]),
            If(isT('['),[adv,If(one(char(t),digit),[adv]),take(']'),append('别名签名','*')]),
        ],
    )
    # Use the common scalar function and variable machinery after canonicalization.
    proc(
        "标量别名使用",
        [
            C("查类型别名", t),
            If(eq(V("别名序号"), 0), [fail("E1033 未知别名")]),
            setv("声明基本型", item("类型别名签名", V("别名序号"))),
            If(eq(base,'unsigned char'),[setv('声明基本型','u8')]),
            If(
                Not(anyof(base, ["u8", "i64", "int", "char", "bool", "double", "short", "void", "unsigned int","unsigned long long","long long"])),
                [fail(cat("E1035 尚不支持此别名的值语义 ", base))],
            ),
            If(eq(base,"unsigned long long"),[setv("声明基本型","u64")]),
            If(eq(base,"long long"),[setv("声明基本型","i64")]),
            If(eq(base,"unsigned int"),[setv("声明基本型","u32")]),
            If(ok, [node("data_replaceitemoflist", dict(INDEX=idx, ITEM=base), L("Token"))]),
        ],
    )

