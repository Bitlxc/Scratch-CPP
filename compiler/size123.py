"""Emit Win64 size_t conversions without changing tokens shared by templates."""


def install_size_casts(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    kind = V("结果类型")
    proc(
        "转换尺寸类型",
        [
            *choose(
                eq(kind, "int"),
                [ins("sign extend int to size_t", "584863c050")],
                anyof(kind, ["u32", "u8", "wchar_t", "char", "bool"]),
                [ins("zero extend to size_t", "5889c050")],
                anyof(kind, ["i64", "u64"]),
                [],
                [fail("E1231 size_t 转换需要整型操作数")],
            ),
            setv("结果类型", "u64"),
        ],
    )

    def match(words):
        cond = isT(words[0])
        for n, w in enumerate(words[1:], 1):
            cond = And(cond, eq(at(n), w))
        return cond

    cases = []
    for name in [("size_t",), ("std", "::", "size_t")]:
        for prefix, expr in [
            (("(", *name, ")"), [C("原子")]),
            ((*name, "("), [C("表达式"), take(")")]),
            (("static_cast", "<", *name, ">", "("), [C("表达式"), take(")")]),
        ]:
            cases.extend([match(prefix), [*eat(*prefix), *expr, C("转换尺寸类型")]])
    return cases
