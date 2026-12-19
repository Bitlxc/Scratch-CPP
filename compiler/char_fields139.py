"""Scratch lowering for borrowed character pointer fields in ordinary classes."""


def install_char_fields139(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    tag = arg("字符字段139")
    kind = V("结果类型")
    wide = eq(tag, "wrw108")
    # The receiver path leaves an address of the inline eight-byte pointer slot.
    proc(
        "读字符字段139",
        [
            ins("load borrowed character pointer", "58488b0050"),
            setv("结果类型", tag),
            setv("目标限定", 0),
            If(
                isT("["),
                [
                    If(
                        wide,
                        [
                            C("宽字符下标"),
                            ins("load UTF16 unit", "580fb70050"),
                            setv("结果类型", "wchar_t"),
                        ],
                        [
                            C("字符寻址"),
                            ins("load byte", "580fb60050"),
                            setv("结果类型", "char"),
                        ],
                    )
                ],
            ),
        ],
        "字符字段139",
    )
    proc(
        "写字符字段139",
        [
            If(
                isT("["),
                [
                    ins("load borrowed character pointer", "58488b0050"),
                    If(
                        wide,
                        [C("宽字符下标"), C("写入宽字符")],
                        [C("字符寻址"), C("字符间接写")],
                    ),
                ],
                [
                    take("="),
                    If(
                        And(anyof(t, ["nullptr", "0"]), eq(nextT, ";")),
                        [adv, *E("xor eax, eax", "push rax")],
                        [
                            C("表达式"),
                            If(
                                Not(eq(kind, tag)),
                                [fail("E1391 字符字段需要同宽可写指针")],
                            ),
                            If(
                                eq(V("目标限定"), 1),
                                [fail("E1392 字符字段不能丢弃 const")],
                            ),
                        ],
                    ),
                    ins("bind borrowed character pointer", "5859488901"),
                ],
            )
        ],
        "字符字段139",
    )
