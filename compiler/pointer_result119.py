"""Class methods returning int* or const int*; receiver cv is independent."""


def install_pointer_results(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    kind119 = V("结果类型")
    declared = V("本函数返回")
    proc(
        "登记指针方法",
        [
            If(
                isT("const"),
                [adv, add("方法类型", "iptr_ro")],
                [add("方法类型", "iptr_rw")],
            ),
            take("int"),
            take("*"),
            C("方法签名", owner),
        ],
        "类",
    )
    proc(
        "检查指针方法返回",
        [
            If(
                Not(eq(kind119, "ptr")), [fail("E1191 方法必须返回 int 指针或 nullptr")]
            ),
            If(
                And(eq(declared, "iptr_rw"), eq(V("目标限定"), 1)),
                [fail("E1192 指针返回丢失 const 限定")],
            ),
        ],
    )
    proc(
        "还原指针方法结果",
        [
            If(
                anyof(kind119, ["iptr_ro", "iptr_rw"]),
                [
                    setv("目标限定", plus(0, eq(kind119, "iptr_ro"))),
                    setv("结果类型", "ptr"),
                ],
            )
        ],
    )
