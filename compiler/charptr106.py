"""Block-side borrowed char pointers. A const char ** points at a writable pointer slot."""


def install_charptr(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    slot_type = item("类型", a)
    ro = "cstr"
    rw = "cp80"
    out = "cslot106"

    def require_type(types, err):
        return If(Not(anyof(kind, types)), [fail(err)])

    proc(
        "字符返回函数", [If(isT("const"), [adv, adv, C("函数", nextT, ro)], [adv, C("函数", nextT, rw)])]
    )
    proc(
        "检查字符返回",
        [
            If(
                eq(V("本函数返回"), rw),
                [require_type([rw], "E1061 返回值需要可写字符指针")],
                [C("尝试字符转换141"), require_type([ro, rw, "string"], "E1062 返回值需要字符指针")],
            )
        ],
    )
    proc(
        "字符指针参数106",
        [
            inc("游标", 2),
            If(
                eq(V("形参限定"), 1),
                [
                    setv("形参限定", 0),
                    If(
                        isT("*"),
                        [adv, append("签名", "_" + out), C("绑定", out, 1)],
                        [add("只读字符形参141",cat(V("声明函数"),"/",plus(V("参数数"),1))),append("签名", "_" + ro), C("绑定", ro, 1)],
                    ),
                ],
                [
                    If(
                        Or(isT("*"), eq(nextT, "[")),
                        [append("签名", "_argv84")],
                        [append("签名", "_" + rw)],
                    ),
                    C("字符形参"),
                ],
            ),
        ],
    )
    proc(
        "只读指针取址",
        [
            adv,
            C("查变量", t),
            C("检查写入", slot),
            access("address", slot),
            *E("push rax"),
            setv("结果类型", out),
            adv,
        ],
    )
    proc(
        "只读指针写回",
        [
            take("="),
            C("表达式"),
            require_type([ro, rw, "string"], "E1063 需要可读字符地址"),
            ins("write borrowed pointer", "5859488901"),
        ],
    )
    proc(
        "字符间接写",
        [
            take("="),
            C("表达式"),
            require_type(["char", "int", "bool", "u32"], "E1064 需要字符值"),
            ins("store byte", "58598801"),
        ],
    )
    proc(
        "只读字符读取",
        [
            access("reference", a),
            *E("push rax"),
            setv("结果类型", ro),
            If(isT("["), [C("字符寻址"), ins("load const byte", "580fb60050"), setv("结果类型", "char")]),
        ],
        "值",
    )
    proc(
        "移动只读字符指针",
        [
            C("检查写入", a),
            adv,
            *choose(
                isT("="),
                [
                    adv,
                    C("表达式"),
                    C("尝试字符转换141"),
                    require_type([ro, rw, "string"], "E1063 需要可读字符地址"),
                    *E("pop rax"),
                ],
                anyof(t, ["++", "--"]),
                [
                    access("reference", a),
                    If(isT("++"), [ins("advance byte", "4883c001")], [ins("retreat byte", "4883e801")]),
                    adv,
                ],
                [fail("E772 只读字符不可写")],
            ),
            access("wide", a),
            take(";"),
        ],
        "值",
    )
    proc(
        "字符指针偏移",
        [
            require_type(["int", "char", "u32", "u8", "u64", "i64"], "E1065 字符指针偏移必须为整数"),
            *E("pop rcx", "pop rax"),
            If(eq(kind, "int"), [ins("extend byte displacement", "4863c9")]),
            If(eq(b, "-"), [ins("subtract bytes", "4829c8")], [ins("add bytes", "4801c8")]),
            *E("push rax"),
            setv("结果类型", a),
        ],
        "值",
        "操作",
    )
