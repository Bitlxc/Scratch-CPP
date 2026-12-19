"""Opaque object pointers: preserve full addresses without inheriting int* arithmetic."""


def install_void_pointers(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    kind = V("结果类型")
    types = ["vptr", "ptr", "dptr", "pptr", "pbyte109", "wrw108", "cp80"]
    proc(
        "无型指针值",
        [
            If(
                And(isT("0"), eq(nextT, ";")),
                [
                    adv,
                    *E("xor eax, eax", "push rax"),
                    setv("目标限定", 0),
                    setv("结果类型", "vptr"),
                ],
                [C("表达式")],
            ),
            C("检查无型指针"),
        ],
    )
    proc(
        "检查无型指针",
        [
            If(Not(anyof(kind, types)), [fail("E1171 void* 需要对象指针或空指针")]),
            If(eq(V("目标限定"), 1), [fail("E1172 void* 不能丢弃 const")]),
            setv("结果类型", "vptr"),
        ],
    )
    proc(
        "局部无型指针",
        [
            If(isT("void"), [adv, take("*")], [adv]),
            C("绑定", "vptr", 0),
            If(
                isT("="),
                [take("="), C("无型指针值"), *E("pop rax"), access("wide", size(sym))],
            ),
            take(";"),
        ],
    )
    proc(
        "改无型指针",
        [
            C("检查写入", a),
            adv,
            take("="),
            C("无型指针值"),
            *E("pop rax"),
            access("wide", a),
        ],
        "值",
    )
    proc(
        "比较无型指针",
        [
            If(
                Not(
                    And(
                        anyof(b, ["==", "!="]), And(anyof(a, types), anyof(kind, types))
                    )
                ),
                [fail("E1173 void* 仅可与指针判等")],
            ),
            *E("pop rcx", "pop rax"),
            ins("compare full pointers", "4839c8"),
            If(
                eq(b, "=="),
                [ins("pointer equal", "0f94c0")],
                [ins("pointer unequal", "0f95c0")],
            ),
            *E("movzx eax, al", "push rax"),
            setv("结果类型", "bool"),
        ],
        "值",
        "操作",
    )
