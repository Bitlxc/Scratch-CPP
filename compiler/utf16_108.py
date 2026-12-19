"""Emit Scratch blocks that convert the literal decoder's UTF-8 bytes to UTF-16LE."""


def install_utf16(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    src = V("UTF16字节108源")
    p = V("UTF16字节108位")
    byte = V("UTF16字节108值")
    cp = V("UTF16码点108")
    count = V("宽续字节")
    digits = "0123456789abcdef"
    j = V("宽数码")
    hexout = V("宽编码")

    def div(x, n):
        return node("operator_mathop", {"NUM": math("divide")(x, n)}, {"OPERATOR": ["floor", None]})

    def mod(x, n):
        return math("mod")(x, n)

    def nibble(x):
        return char(digits, plus(1, mod(x, 16)))

    proc(
        "取UTF16字节108",
        [
            setv("UTF16字节108值", 0),
            repeat(
                2,
                setv("宽数码", 0),
                loop(Or(eq(j, 16), eq(char(src, p), char(digits, plus(1, j)))), inc("宽数码")),
                If(eq(j, 16), [fail("E1089 非法 UTF-8 字节")]),
                setv("UTF16字节108值", plus(mul(byte, 16), j)),
                inc("UTF16字节108位"),
            ),
        ],
    )
    proc(
        "UTF16单元108",
        [append("宽编码", cat(nibble(div(a, 16)), nibble(a), nibble(div(a, 4096)), nibble(div(a, 256))))],
        "值",
    )
    proc(
        "UTF16码点108转换",
        [
            C("取UTF16字节108"),
            setv("UTF16码点108", byte),
            setv("宽续字节", 0),
            *choose(
                lt(byte, 128),
                [],
                Or(lt(byte, 194), gt(byte, 244)),
                [fail("E1089 无效 UTF-8 首字节")],
                lt(byte, 224),
                [setv("UTF16码点108", mod(byte, 32)), setv("宽续字节", 1)],
                lt(byte, 240),
                [setv("UTF16码点108", mod(byte, 16)), setv("宽续字节", 2)],
                [setv("UTF16码点108", mod(byte, 8)), setv("宽续字节", 3)],
            ),
            repeat(
                count,
                C("取UTF16字节108"),
                If(Or(lt(byte, 128), gt(byte, 191)), [fail("E1089 无效 UTF-8 续字节")]),
                setv("UTF16码点108", plus(mul(cp, 64), mod(byte, 64))),
            ),
            If(
                Or(
                    Or(And(eq(count, 2), lt(cp, 2048)), And(eq(count, 3), lt(cp, 65536))),
                    Or(gt(cp, 1114111), And(gt(cp, 55295), lt(cp, 57344))),
                ),
                [fail("E1089 非法 Unicode 码点")],
            ),
            If(
                lt(cp, 65536),
                [C("UTF16单元108", cp)],
                [
                    inc("UTF16码点108", -65536),
                    C("UTF16单元108", plus(55296, div(cp, 1024))),
                    C("UTF16单元108", plus(56320, mod(cp, 1024))),
                ],
            ),
        ],
    )
    proc(
        "UTF16常量108",
        [
            adv,
            C("字面量编码", t),
            setv("UTF16字节108源", V("串编码")),
            setv("UTF16字节108位", 1),
            setv("宽编码", ""),
            loop(gt(p, length(src)), C("UTF16码点108转换")),
            If(
                exact(char(t), "'"),
                [
                    If(Not(eq(length(hexout), 8)), [fail("E1090 宽字符需要一个 UTF-16 单元")]),
                    ins(
                        "wide literal",
                        cat(
                            "b8",
                            char(hexout, 1),
                            char(hexout, 2),
                            char(hexout, 3),
                            char(hexout, 4),
                            "000050",
                        ),
                    ),
                    setv("结果类型", "wchar_t"),
                ],
                [
                    C("小端32", div(length(hexout), 2)),
                    ins("jump over UTF-16LE", cat("e9", V("小端"))),
                    setv("宽常量地址", V("RVA")),
                    C("追加机器码", hexout),
                    C("相对寻址", "UTF-16LE address", "488d05", V("宽常量地址")),
                    *E("push rax"),
                    setv("结果类型", "wro108"),
                ],
            ),
            adv,
        ],
    )
