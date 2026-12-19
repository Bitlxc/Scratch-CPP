"""Read-only byte tables in the compiler's two-section AMD64 COFF subset."""


def install_tables(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    names = "表名113"
    types = "表型113"
    widths = "表长113"
    name = V("表标识113")
    typ113 = V("表元素113")
    size113 = V("表大小113")
    key = index(names, name)
    blob = V("表内容113")
    count113 = math("divide")(length(blob), 2)
    external = V("表外部113")
    static = V("表静态113")

    def need(test, msg):
        return If(Not(test), [fail(msg)])

    def update(lst, i, value):
        return node("data_replaceitemoflist", dict(INDEX=i, ITEM=value), L(lst))

    def symbol(i):
        return cat("data:", item(names, i))

    def padding(offset):
        return math("mod")(minus(0, offset), 16)

    proc(
        "只读表声明",
        [
            setv("表静态113", 0),
            setv("表外部113", 0),
            If(isT("alignas"), eat("alignas", "(", "16", ")")),
            If(isT("__declspec"), eat("__declspec", "(", "align", "(", "16", ")", ")")),
            If(
                isT("__attribute__"),
                eat("__attribute__", "(", "(", "aligned", "(", "16", ")", ")", ")"),
            ),
            If(isT("extern"), [adv, setv("表外部113", 1)]),
            If(isT("static"), [adv, setv("表静态113", 1)]),
            take("const"),
            If(isT("unsigned"), [C("无符号类型")]),
            If(gt(index("类型别名表", t), 0), [C("标量别名使用")]),
            need(anyof(t, ["char", "u8"]), "E1130 需要字符或字节数组"),
            setv("表元素113", t),
            adv,
            need(one(char(t), letter), "E1130 需要数组名"),
            setv("表标识113", t),
            adv,
            take("["),
            setv("表大小113", 0),
            If(
                Not(isT("]")),
                [
                    C("读取整数双字", t),
                    need(
                        And(
                            eq(V("宽高"), 0),
                            And(gt(V("宽低"), 0), Not(gt(V("宽低"), 224))),
                        ),
                        "E1131 数组长度应为 1 至 224",
                    ),
                    need(exact(V("宽后缀"), ""), "E1131 需要整数长度"),
                    setv("表大小113", V("宽低")),
                    adv,
                ],
            ),
            take("]"),
            need(
                And(eq(index("外部变量", name), 0), eq(index("文件常量表", name), 0)),
                "E1132 数据声明冲突",
            ),
            If(
                gt(key, 0),
                [
                    need(
                        And(
                            eq(item(types, key), typ113),
                            And(eq(static, 0), eq(item("表共享113", key), 1)),
                        ),
                        "E1132 数组声明冲突",
                    ),
                    If(eq(size113, 0), [setv("表大小113", item(widths, key))]),
                    need(
                        Or(eq(item(widths, key), 0), eq(item(widths, key), size113)),
                        "E1132 数组长度冲突",
                    ),
                    update(widths, key, size113),
                ],
                [
                    add(names, name),
                    add(types, typ113),
                    add(widths, size113),
                    add("表共享113", external),
                ],
            ),
            If(
                isT("="),
                [C("只读表定义")],
                [need(eq(external, 1), "E1133 常量表缺少初值")],
            ),
            take(";"),
        ],
    )
    proc(
        "只读表定义",
        [
            need(eq(index("数据定义", name), 0), "E1134 重复定义数组"),
            *eat("=", "{"),
            setv("表内容113", ""),
            loop(
                isT("}"),
                need(
                    And(lt(count113, 224), Or(eq(size113, 0), lt(count113, size113))),
                    "E1135 数组初值过多",
                ),
                If(
                    eq(char(t), "'"),
                    [C("普通字符码"), setv("表字节113", V("字符码"))],
                    [
                        need(one(char(t), digit), "E1136 需要字节常量"),
                        C("读取整数双字", t),
                        need(
                            And(eq(V("宽高"), 0), anyof(V("宽后缀"), ["", "u"])),
                            "E1136 非法字节常量",
                        ),
                        setv("表字节113", V("宽低")),
                    ],
                ),
                need(
                    And(Not(lt(V("表字节113"), 0)), lt(V("表字节113"), 256)),
                    "E1136 字节越界",
                ),
                C("小端32", V("表字节113")),
                append("表内容113", cat(char(V("小端")), char(V("小端"), 2))),
                adv,
                If(Not(isT("}")), [take(",")]),
            ),
            take("}"),
            If(
                eq(size113, 0),
                [setv("表大小113", count113), update(widths, key, count113)],
            ),
            need(gt(size113, 0), "E1131 无法推断空表长度"),
            loop(Not(lt(count113, size113)), append("表内容113", "00")),
            add("数据定义", name),
            add("数据初值", blob),
            If(eq(item("表共享113", key), 0), [add("私有数据113", name)]),
        ],
    )
    proc(
        "读取只读表",
        [
            adv,
            If(
                isT("["),
                [C("表下标113", a)],
                [
                    C("分支", "const table ", "488d05", symbol(a)),
                    *E("push rax"),
                    If(
                        eq(item(types, a), "u8"),
                        [setv("结果类型", "robyte113")],
                        [setv("结果类型", "cstr")],
                    ),
                ],
            ),
        ],
        "值",
    )
    proc(
        "表下标113",
        [
            take("["),
            C("表达式"),
            take("]"),
            need(
                anyof(
                    V("结果类型"),
                    ["int", "u8", "char", "u32", "u64", "i64", "bool", "wchar_t"],
                ),
                "E1137 需要整型下标",
            ),
            *E("pop rcx"),
            If(eq(V("结果类型"), "int"), [ins("extend index", "4863c9")]),
            C("分支", "table base ", "488d05", symbol(a)),
            ins("load byte [rax+rcx]", "0fb60408"),
            *E("push rax"),
            setv("结果类型", item(types, a)),
        ],
        "值",
    )
    # Preserve eight-byte scalar slots. Tables begin on 16-byte boundaries,
    # including when an object follows another module with an odd scalar count.
    off = V("数据长")
    j113 = V("布局项113")
    dataName = item("数据定义", j113)
    proc(
        "布局数据113",
        [
            setv("数据长", 0),
            setv("布局项113", 1),
            clear("数据偏移113"),
            setv("段对齐113", "30"),
            loop(
                gt(j113, size("数据定义")),
                If(
                    gt(index(names, dataName), 0),
                    [setv("段对齐113", "50"), inc("数据长", padding(off))],
                    [inc("数据长", math("mod")(minus(0, off), 8))],
                ),
                add("数据偏移113", off),
                inc("数据长", math("divide")(length(item("数据初值", j113)), 2)),
                inc("布局项113"),
            ),
            need(Not(gt(off, 224)), "全局空间超限"),
        ],
    )
    proc(
        "写入数据113",
        [
            setv("布局项113", 1),
            setv("已写数据113", 0),
            loop(
                gt(j113, size("数据定义")),
                repeat(
                    minus(item("数据偏移113", j113), V("已写数据113")),
                    append("对象字节", "00"),
                ),
                append("对象字节", item("数据初值", j113)),
                setv(
                    "已写数据113",
                    plus(
                        item("数据偏移113", j113),
                        math("divide")(length(item("数据初值", j113)), 2),
                    ),
                ),
                inc("布局项113"),
            ),
        ],
    )
    proc(
        "登记数据113",
        [
            If(
                gt(index("私有数据113", a), 0),
                [C("对象符号", cat("data:", a), "020000000300", b)],
                [C("对象符号", cat("data:", a), "020000000200", b)],
            )
        ],
        "值",
        "操作",
    )
    proc(
        "对齐数据113",
        [
            C("读数", 98, 1),
            If(
                gt(V("数据长"), 0),
                [
                    If(
                        eq(V("读值"), 80),
                        [setv("模块对齐113", 16)],
                        [setv("模块对齐113", 4)],
                    ),
                    repeat(
                        math("mod")(minus(0, V("数据基址")), V("模块对齐113")),
                        append("全局数据", "00"),
                        inc("数据基址"),
                    ),
                ],
            ),
        ],
    )
