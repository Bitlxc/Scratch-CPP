"""Unsigned 64-bit scalar literals and real x86-64 qword instructions."""


def install_u64(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    k = V("结果类型")
    h = V("宽高")
    l = V("宽低")
    radix = V("宽进制")
    i = V("宽位")
    d = V("宽数码")
    c = char(a, i)
    digits = "0123456789abcdef"

    def floor(x):
        return node("operator_mathop", {"NUM": x}, {"OPERATOR": ["floor", None]})

    proc(
        "读取整数双字",
        [
            setv("宽高", 0),
            setv("宽低", 0),
            setv("宽位", 1),
            setv("宽进制", 10),
            If(
                exact(char(a), "0"),
                choose(
                    eq(char(a, 2), "x"),
                    [setv("宽进制", 16), inc("宽位", 2)],
                    eq(char(a, 2), "b"),
                    [setv("宽进制", 2), inc("宽位", 2)],
                    [setv("宽进制", 8)],
                ),
            ),
            If(Not(one(c, digits)), [fail("E1070 宽整数缺少数字")]),
            loop(
                Not(one(c, digits)),
                setv("宽数码", 0),
                loop(Or(eq(d, 16), eq(c, char(digits, plus(1, d)))), inc("宽数码")),
                If(Not(lt(d, radix)), [fail("E1070 宽整数进制不匹配")]),
                setv("宽低", plus(mul(l, radix), d)),
                setv("宽高", plus(mul(h, radix), floor(math("divide")(l, 4294967296)))),
                setv("宽低", math("mod")(l, 4294967296)),
                If(gt(h, 4294967295), [fail("E1071 整数超出 unsigned long long 范围")]),
                inc("宽位"),
            ),
            setv("宽后缀", ""),
            loop(gt(i, length(a)), append("宽后缀", c), inc("宽位")),
        ],
        "值",
    )
    proc(
        "产生宽常量",
        [
            If(
                ok,
                [
                    C("小端32", l),
                    setv("宽低编码", V("小端")),
                    C("小端32", h),
                    ins("mov rax, uint64 immediate", cat("48b8", V("宽低编码"), V("小端"))),
                    *E("push rax"),
                    If(anyof(V("宽后缀"), ["LL", "ll", "Ll", "lL"]), [setv("结果类型", "i64")], [setv("结果类型", "u64")]),
                ],
            ),
        ],
    )
    proc(
        "宽字面量",
        [
            C("读取整数双字", a),
            If(
                Not(
                    reduce(
                        Or,
                        [
                            exact(V("宽后缀"), s)
                            for s in ["LL", "ll", "Ll", "lL", "ULL", "ull", "uLL", "Ull", "LLU", "llu", "LLu", "llU"]
                        ],
                    )
                ),
                [fail("E1072 需要 LL 或 ULL 后缀")],
            ),
            C("产生宽常量"),
            adv,
        ],
        "值",
    )
    proc(
        "宽类型",
        [
            *eat("unsigned", "long"),
            If(Not(isT("long")), [fail("E1073 需要 unsigned long long")]),
            If(eq(nextT, "int"), [adv]),
            node("data_replaceitemoflist", dict(INDEX=idx, ITEM="u64"), L("Token")),
        ],
    )
    ops = {
        "+": "4801c8",
        "-": "4829c8",
        "*": "480fafc1",
        "/": "31d248f7f1",
        "%": "31d248f7f14889d0",
        "&": "4821c8",
        "|": "4809c8",
        "^": "4831c8",
        "<<": "48d3e0",
        ">>": "48d3e8",
    }
    cond = {"<": "92", "<=": "96", ">": "97", ">=": "93", "==": "94", "!=": "95"}
    proc(
        "宽运算",
        [
            *E("pop rcx", "pop rax"),
            If(eq(a, "int"), [ins("sign extend left", "4863c0")]),
            If(eq(k, "int"), [ins("sign extend right", "4863c9")]),
            *choose(
                *[
                    v
                    for op, code in ops.items()
                    for v in (eq(b, op), [ins("uint64 " + op, code), setv("结果类型", "u64")])
                ],
                *[
                    v
                    for op, code in cond.items()
                    for v in (
                        eq(b, op),
                        [ins("uint64 " + op, "4839c80f" + code + "c00fb6c0"), setv("结果类型", "bool")],
                    )
                ],
                [fail("E1074 不支持的宽整数操作")],
            ),
            *E("push rax"),
        ],
        "值",
        "操作",
    )
    signed_ops = {
        "+": "4801c8", "-": "4829c8", "*": "480fafc1",
        "/": "489948f7f9", "%": "489948f7f94889d0",
        "&": "4821c8", "|": "4809c8", "^": "4831c8",
        "<<": "48d3e0", ">>": "48d3f8",
    }
    signed_cond = {"<": "9c", "<=": "9e", ">": "9f", ">=": "9d", "==": "94", "!=": "95"}
    proc(
        "有符号宽运算",
        [
            *E("pop rcx", "pop rax"),
            If(eq(a, "int"), [ins("sign extend left", "4863c0")]),
            If(eq(k, "int"), [ins("sign extend right", "4863c9")]),
            *choose(
                *[v for op, code in signed_ops.items() for v in (eq(b, op), [ins("int64 " + op, code), setv("结果类型", "i64")])],
                *[v for op, code in signed_cond.items() for v in (eq(b, op), [ins("int64 " + op, "4839c80f" + code + "c00fb6c0"), setv("结果类型", "bool")])],
                [fail("E1075 不支持的有符号宽整数操作")],
            ),
            *E("push rax"),
        ],
        "值", "操作",
    )
    proc(
        "输出宽整数",
        [
            *E("pop rdx"),
            ins("skip %I64u format", "e906000000254936347500"),
            C("相对寻址", "uint64 format", "488d0d", minus(V("RVA"), 6)),
            *E("save and align stack", "call printf", "restore stack"),
        ],
    )

    proc(
        "输出有符号宽整数",
        [
            *E("pop rdx"),
            ins("skip %I64d format", "e906000000254936346400"),
            C("相对寻址", "int64 format", "488d0d", minus(V("RVA"), 6)),
            *E("save and align stack", "call printf", "restore stack"),
        ],
    )

