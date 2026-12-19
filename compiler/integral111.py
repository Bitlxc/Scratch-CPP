"""Cast integer aliases, lower compound shifts and preserve old pointer values."""


def install_integral111(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    proc(
        "别名转换111",
        [
            inc("游标", 3),
            C("原子"),
            If(
                Not(
                    anyof(
                        kind,
                        ["char", "wchar_t", "u8", "bool", "int", "u32", "u64", "i64"],
                    )
                ),
                [fail("E1111 需要整数操作数")],
            ),
            If(
                eq(a, "unsigned long long"),
                [
                    If(eq(kind, "int"), [ins("sign extend DWORD", "584863c050")]),
                    setv("结果类型", "u64"),
                ],
                [
                    If(
                        anyof(kind, ["u64", "i64"]),
                        [ins("truncate to DWORD", "5889c050")],
                    ),
                    If(
                        eq(a, "long long"),
                        [setv("结果类型", "i64")],
                        [
                            If(
                                eq(a, "int"),
                                [setv("结果类型", "int")],
                                [setv("结果类型", "u32")],
                            )
                        ],
                    ),
                ],
            ),
        ],
        "值",
    )
    proc(
        "前移指针113",
        [
            adv,
            C("查变量", t),
            C("检查写入", slot),
            access("reference", slot),
            C("步进指针113", slot, a),
            access("wide", slot),
            *E("push rax"),
            setv("结果类型", item("类型", slot)),
            adv,
        ],
        "值",
    )
    proc(
        "步进指针113",
        [
            If(
                anyof(item("类型", a), ["wrw108", "wro108"]),
                [
                    If(
                        eq(b, "++"),
                        [ins("advance UTF16", "4883c002")],
                        [ins("retreat UTF16", "4883e802")],
                    )
                ],
                [
                    If(
                        eq(b, "++"),
                        [ins("advance byte", "4883c001")],
                        [ins("retreat byte", "4883e801")],
                    )
                ],
            )
        ],
        "值",
        "操作",
    )
    proc(
        "移位表达式113",
        [
            C("查变量", t),
            C("检查写入", slot),
            C("执行移位111", slot, nextT),
            *E("push rax"),
        ],
    )
    proc(
        "复合移位111",
        [C("查变量", t), C("检查写入", slot), C("执行移位111", slot, nextT), take(";")],
    )
    proc(
        "执行移位111",
        [
            If(
                Not(anyof(item("类型", a), ["u32", "u64", "i64", "int"])),
                [fail("E1112 需要整数移位目标")],
            ),
            If(
                anyof(item("类型", a), ["u64", "i64"]),
                [access("reference", a)],
                [access("load", a)],
            ),
            *E("push rax"),
            inc("游标", 3),
            C("表达式"),
            C("按类型整数运算", item("类型", a), b),
            *E("pop rax"),
            If(
                anyof(item("类型", a), ["u64", "i64"]),
                [access("wide", a)],
                [access("store", a)],
            ),
        ],
        "值",
        "操作",
    )
    proc(
        "指针后移111",
        [
            C("查变量", t),
            C("检查写入", slot),
            C("后移旧指针111", slot, nextT),
            inc("游标", 2),
        ],
    )
    proc(
        "后移旧指针111",
        [
            access("reference", a),
            *E("push rax"),
            setv("结果类型", item("类型", a)),
            C("步进指针113", a, b),
            access("wide", a),
        ],
        "值",
        "操作",
    )
    proc(
        "只读偏移111",
        [
            C("查变量", t),
            C("检查写入", slot),
            C("重绑只读偏移111", slot, nextT),
            take(";"),
        ],
    )
    proc(
        "重绑只读偏移111",
        [
            access("reference", a),
            *E("push rax"),
            inc("游标", 2),
            C("表达式"),
            C("字符指针偏移", item("类型", a), char(b)),
            *E("pop rax"),
            access("wide", a),
        ],
        "值",
        "操作",
    )

    # Keep the resolved slot as a formal: nested expressions can overwrite the lookup cursor.
    proc(
        "前置整数更新113",
        [adv, C("查变量", t), C("检查写入", slot), C("更新整数槽113", slot, a), adv],
        "值",
    )
    st = item("类型", a)
    wide = anyof(st, ["i64", "u64"])
    proc(
        "更新整数槽113",
        [
            If(gt(item("维数", a), 0), [fail("E1139 需要整数标量")]),
            If(wide, [access("reference", a)], [access("load", a)]),
            *E("push rax"),
            C("立即数", 1),
            *E("push rax"),
            setv("结果类型", "int"),
            C("按类型整数运算", st, char(b)),
            *E("pop rax"),
            If(wide, [access("wide", a)], [access("store", a)]),
            *E("push rax"),
            setv("结果类型", st),
        ],
        "值",
        "操作",
    )
