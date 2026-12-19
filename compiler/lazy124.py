"""COFF template class declarations and demand-driven definition emission.

The compiler retains the substituted spelling of each specialization. At end of
translation unit it replays a requested body at its original token positions;
source locations stay intact. Scratch lists hold the work queue and the set of
already requested symbols, including requests made by another method.
"""


def install_lazy124(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    start = arg("起位")
    end = arg("止位")
    saved = arg("原位")
    p = V("复制词124")
    n = V("声明位124")
    name = item("成员名", n)

    def replace(i, x):
        return node("data_replaceitemoflist", dict(INDEX=i, ITEM=x), L("Token"))

    proc(
        "保存特化124",
        [
            add("特化类124", owner),
            add("特化起124", start),
            add("特化长124", minus(end, start)),
            add("特化词位124", plus(size("特化词124"), 1)),
            setv("复制词124", start),
            repeat(
                minus(end, start), add("特化词124", item("Token", p)), inc("复制词124")
            ),
        ],
        "类",
        "起位",
        "止位",
    )

    def candidate(symbol, cl, pos, ret, static):
        return [
            add("候选方法124", symbol),
            add("候选类124", cl),
            add("候选位置124", pos),
            add("候选返回124", ret),
            add("候选静态124", static),
        ]

    sn = V("静态函数序")
    skey = item("静态方法键", sn)
    proc(
        "静态候选124",
        [
            If(gt(index("候选方法124", a), 0), [fail("E1241 重复的静态模板方法")]),
            add("原型名", a),
            add("原型类型", b),
            *candidate(a, V("静态作用类"), item("静态方法位", sn), b, skey),
        ],
        "值",
        "操作",
    )
    proc(
        "预登类方法124",
        [
            setv("预登模板124", 1),
            If(
                Not(gt(V("本类静态起点"), size("静态方法键"))),
                [C("生成静态函数组", owner, saved)],
            ),
            setv("声明位124", V("方法开始")),
            loop(
                gt(n, size("成员名")),
                If(
                    gt(item("方法位置", n), 0),
                    [
                        *candidate(
                            name, owner, item("方法位置", n), item("方法类型", n), ""
                        ),
                        If(
                            And(
                                eq(index("同名方法", name), 0),
                                Not(
                                    Or(
                                        has(name, "::operator"),
                                        anyof(
                                            name,
                                            [
                                                cat(owner, "::", owner),
                                                cat(owner, "::~", owner),
                                            ],
                                        ),
                                    )
                                ),
                            ),
                            [
                                setv("游标", item("方法位置", n)),
                                C("方法体", owner, name, item("方法类型", n)),
                            ],
                        ),
                    ],
                ),
                inc("声明位124"),
            ),
            setv("预登模板124", 0),
            setv("游标", saved),
        ],
        "类",
        "原位",
    )
    proc(
        "请求方法124",
        [
            If(
                And(gt(index("候选方法124", a), 0), eq(index("待编方法124", a), 0)),
                [add("待编方法124", a)],
            )
        ],
        "值",
    )
    # Constructors, destructors and operators may be called through generated
    # branches instead of a source-level method expression. Follow those edges too.
    edge = V("引用位124")
    proc(
        "收集方法引用124",
        [
            loop(
                gt(edge, size("待定标签")),
                If(
                    has(item("待定标签", edge), "#cls#"),
                    [
                        setv("查方法124", 1),
                        loop(
                            gt(V("查方法124"), size("候选方法124")),
                            If(
                                has(
                                    item("待定标签", edge),
                                    cat(
                                        "fn:", item("候选方法124", V("查方法124")), "/"
                                    ),
                                ),
                                [C("请求方法124", item("候选方法124", V("查方法124")))],
                            ),
                            inc("查方法124"),
                        ),
                    ],
                ),
                inc("引用位124"),
            )
        ],
    )
    seq = V("待编序124")
    cn = arg("候选号")
    cl = item("候选类124", cn)
    key = item("候选方法124", cn)
    stat = item("候选静态124", cn)
    proc(
        "生成方法队列124",
        [
            setv("引用位124", 1),
            C("收集方法引用124"),
            setv("待编序124", 1),
            loop(
                gt(seq, size("待编方法124")),
                C("生成候选124", index("候选方法124", item("待编方法124", seq))),
                C("收集方法引用124"),
                inc("待编序124"),
            ),
            setv("游标", saved),
        ],
        "原位",
    )
    proc(
        "生成候选124",
        [
            C("展开特化124", index("特化类124", cl)),
            setv("游标", item("候选位置124", cn)),
            If(
                eq(stat, ""),
                [
                    add("内联方法名", key),
                    C("生成单方法", cl, key, item("候选返回124", cn)),
                ],
                [
                    setv("静态作用类", cl),
                    C("函数", stat, item("候选返回124", cn)),
                    setv("静态作用类", ""),
                ],
            ),
            repeat(
                size("特化还原124"),
                inc("复制词124", -1),
                replace(p, item("特化还原124")),
                pop("特化还原124"),
            ),
        ],
        "候选号",
    )
    proc(
        "展开特化124",
        [
            setv("复制词124", item("特化起124", a)),
            setv("词源位124", item("特化词位124", a)),
            repeat(
                item("特化长124", a),
                add("特化还原124", item("Token", p)),
                replace(p, item("特化词124", V("词源位124"))),
                inc("词源位124"),
                inc("复制词124"),
            ),
        ],
        "值",
    )
