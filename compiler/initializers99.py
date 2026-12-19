"""Class ctor-initializers. Discover balanced spans, then emit in field order.

Constructor parameters can shadow the destination. Use the layout table directly
for stores; look up names normally when evaluating the initializer expression.
"""


def install_initializers(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    scan = arg("记录位置")
    field = arg("字段")
    resume = arg("原位")
    keys = "类初值字段"
    positions = "类初值位置"
    cursor = V("类初值序")
    key = cat(owner, "::", t)
    member = index("成员键", key)
    entry = index(keys, cursor)
    dtype = item("成员类型表", field)
    proc(
        "扫描类初值",
        [
            take(":"),
            clear(keys),
            clear(positions),
            C("类初值项", owner, scan),
            loop(Not(isT(",")), adv, C("类初值项", owner, scan)),
        ],
        "类",
        "记录位置",
    )
    proc(
        "类初值项",
        [
            If(Not(one(char(t), letter)), [fail("E991 需要成员名")]),
            If(
                eq(scan, 1),
                [
                    If(eq(member, 0), [fail(cat("E992 未知初始化成员 ", t))]),
                    If(gt(index(keys, member), 0), [fail(cat("E993 重复初始化成员 ", t))]),
                    add(keys, member),
                    add(positions, plus(idx, 1)),
                ],
            ),
            adv,
            *choose(
                isT("("),
                [C("跳过配对", "(", ")")],
                isT("{"),
                [C("跳过配对", "{", "}")],
                [fail("E991 成员初值需要括号或花括号")],
            ),
        ],
        "类",
        "记录位置",
    )
    proc("类初值生成", [C("扫描类初值", owner, 1), If(ok, [C("按类布局初始化", idx)])], "类")
    proc(
        "按类布局初始化",
        [
            setv("类初值序", 1),
            loop(
                gt(cursor, size("成员键")),
                If(gt(entry, 0), [setv("游标", item(positions, entry)), C("写类初值", cursor)]),
                inc("类初值序"),
            ),
            setv("游标", resume),
            clear(keys),
            clear(positions),
        ],
        "原位",
    )
    proc(
        "写类初值",
        [
            If(gt(item("成员维数", field), 0), [fail("E994 尚不支持数组成员初始化列表")]),
            If(isT("("), [C("类标量初值", ")")], [C("类标量初值", "}")]),
            If(
                Not(Or(anyof(kind, ["int", "bool", "char"]), gt(index("内枚举名", kind), 0))),
                [fail("E995 类成员需要整型初值")],
            ),
            If(Not(anyof(dtype, ["int", "bool", "char"])), [fail("E994 当前仅支持整型成员")]),
            If(eq(dtype, "bool"), [C("布尔化")]),
            *E("pop rax"),
            If(eq(dtype, "char"), [*E("movzx eax, al")]),
            ins("reload receiver", "4c8b5df8"),
            C("小端32", item("成员偏移", field)),
            ins("initialize member", disp("418983")),
            C("收齐表达式"),
        ],
        "字段",
    )
    proc(
        "类标量初值",
        [
            adv,
            If(eq(t, a), [*E("xor eax, eax", "push rax"), setv("结果类型", "int")], [C("表达式")]),
            take(a),
        ],
        "值",
    )
