"""Scratch procedures for directly spelled unsigned fields and method results."""


def install_unsigned_members(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    # Never rewrite declaration tokens here: each specialization reuses the body.
    proc(
        "无符号类项",
        [
            take("unsigned"),
            setv("基础字段", "u32"),
            *choose(
                isT("char"),
                [adv, setv("基础字段", "u8")],
                isT("int"),
                [adv],
                anyof(
                    t,
                    [
                        "long",
                        "short",
                        "double",
                        "float",
                        "unsigned",
                        "signed",
                        "bool",
                        "void",
                    ],
                ),
                [fail("E1181 仅支持 unsigned、unsigned int 或 unsigned char 类成员")],
                [],
            ),
            If(Not(one(char(t), letter)), [fail("E1182 需要无符号成员名称")]),
            If(
                ok,
                [
                    If(
                        eq(nextT, "("),
                        [add("方法类型", V("基础字段")), C("方法签名", owner)],
                        [
                            C("单字段", owner),
                            loop(Not(isT(",")), adv, C("单字段", owner)),
                            take(";"),
                        ],
                    )
                ],
            ),
        ],
        "类",
    )
