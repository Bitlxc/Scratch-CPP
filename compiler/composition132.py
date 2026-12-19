"""Inline class subobjects: storage and member traversal in generated Scratch."""


def install_composition132(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("外类132")
    child = arg("内类132")
    const = arg("只读132")
    field = V("成员索引")
    typ = item("成员类型表", field)
    proc(
        "嵌入字段132",
        [
            If(
                Or(eq(owner, child), gt(index("类名", child), size("类大小"))),
                [fail("E1321 不能嵌入未完成的类")],
            ),
            If(Not(one(char(nextT), letter)), [fail("E1322 需要对象字段名")]),
            adv,
            If(
                gt(index("成员键", cat(owner, "::", t)), 0),
                [fail("E1323 重复的对象字段")],
            ),
            add("含对象132", owner),
            add("成员类型表", child),
            add("成员键", cat(owner, "::", t)),
            add("成员归属", owner),
            add("成员变量", t),
            add("成员维数", 0),
            add("成员宽度", 1),
            add("成员总数", 1),
            add("成员默认值", 0),
            add("成员偏移", V("类字节")),
            If(
                gt(item("类大小", index("类名", child)), 0),
                [inc("类字节", item("类大小", index("类名", child)))],
                [inc("类字节", 4)],
            ),
            adv,
            If(Not(isT(";")), [fail("E1324 暂仅支持单个默认初始化对象成员")]),
            take(";"),
        ],
        "外类132",
        "内类132",
    )
    proc(
        "读取嵌入132",
        [
            If(
                gt(index("类名", typ), 0),
                [take("."), C("读类成员", typ, const)],
                [C("读取字段值", field)],
            )
        ],
        "只读132",
    )
    proc(
        "写入路径132", [take("."), C("写入内部132", owner, const)], "外类132", "只读132"
    )
    proc(
        "写入内部132",
        [
            If(
                eq(nextT, "("),
                [C("限定分派", owner, t, const), C("方法语句收尾")],
                [
                    C("成员地址", owner),
                    If(
                        gt(index("类名", typ), 0),
                        [C("写入路径132", typ, const)],
                        [
                            If(eq(const, 1), [fail("E501 const 对象不能修改字段")]),
                            C("写类字段", field),
                        ],
                    ),
                ],
            ),
        ],
        "外类132",
        "只读132",
    )
    # Generate calls at compile time; only the inline address and calls remain in the image.
    root = arg("根槽132")
    delta = arg("偏移132")
    rev = arg("逆序132")
    i = item("路径索引132")

    def put(x):
        return node(
            "data_replaceitemoflist",
            dict(INDEX=size("路径索引132"), ITEM=x),
            L("路径索引132"),
        )

    def address():
        return [
            access("reference", root),
            C("小端32", delta),
            ins("subobject address", cat("4805", V("小端"))),
        ]

    proc(
        "遍历嵌入132",
        [
            If(
                eq(rev, 1),
                [add("路径索引132", size("成员键"))],
                [add("路径索引132", 1)],
            ),
            repeat(
                size("成员键"),
                If(
                    And(
                        eq(item("成员归属", i), owner),
                        gt(index("类名", item("成员类型表", i)), 0),
                    ),
                    [
                        C(
                            "生存期132",
                            root,
                            item("成员类型表", i),
                            plus(delta, item("成员偏移", i)),
                            rev,
                        )
                    ],
                ),
                If(eq(rev, 1), [put(minus(i, 1))], [put(plus(i, 1))]),
            ),
            pop("路径索引132"),
        ],
        "根槽132",
        "外类132",
        "偏移132",
        "逆序132",
    )
    ctor = cat(child, "::", child)
    dtor = cat(child, "::~", child)
    proc(
        "生存期132",
        [
            If(
                eq(rev, 0),
                [
                    *address(),
                    C("清空类实例", child),
                    C("遍历嵌入132", root, child, delta, 0),
                    If(
                        gt(index("成员名", ctor), 0),
                        [
                            *address(),
                            *E("push rax"),
                            C("请求方法124", ctor),
                            C("无参构造", ctor),
                            *E("pop rax"),
                        ],
                    ),
                ],
                [
                    If(
                        gt(index("成员名", dtor), 0),
                        [
                            *address(),
                            *E("push rax"),
                            C("请求方法124", dtor),
                            C("分支", "call ", "e8", cat("fn:", dtor, "/1")),
                            *E("pop rax"),
                        ],
                    ),
                    C("遍历嵌入132", root, child, delta, 1),
                ],
            )
        ],
        "根槽132",
        "内类132",
        "偏移132",
        "逆序132",
    )
