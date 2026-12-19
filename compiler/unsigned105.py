"""Build unsigned DWORD primitives. Keep x64 values in the low 32 bits."""


def install_unsigned(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    kind = V("结果类型")
    lhs = arg("左类型")
    u = "u32"

    def replace(i, v):
        return node("data_replaceitemoflist", dict(INDEX=i, ITEM=v), L("Token"))

    proc('无符号类型',[If(eq(nextT,'char'),[adv,replace(idx,'u8')],[If(And(eq(nextT,'long'),eq(at(2),'long')),[C('宽类型')],[C('无符号基本型')])])])
    proc(
        "无符号基本型",
        [
            If(eq(nextT, "int"), [adv]),
            If(
                anyof(nextT, ["short", "long", "char", "double", "unsigned"]),
                [fail("E1051 仅支持 unsigned int")],
            ),
            replace(idx, u),
        ],
    )
    proc(
        "整数常量105",
        [
            C("预整数", a),
            If(
                Or(gt(V("预值"), 4294967295), has(V("预整数后缀"), "l")),
                [fail("E1052 需要宽于当前支持范围的整数类型")],
            ),
            If(
                Or(has(V("预整数后缀"), "u"), And(Not(eq(V("预进制"), 10)), gt(V("预值"), 2147483647))),
                [setv("结果类型", u)],
                [
                    If(gt(V("预值"), 2147483647), [fail("仅支持 int 范围的十进制常数")]),
                    setv("结果类型", "int"),
                ],
            ),
            If(ok, [C("立即数", V("预值")), *E("push rax")]),
            adv,
        ],
        "值",
    )
    proc(
        "按类型整数运算",
        [If(Or(eq(lhs,'i64'),And(eq(kind,'i64'),Not(anyof(b,['<<','>>'])))),[C('有符号宽运算',lhs,b)],[If(Or(eq(lhs,'u64'),And(eq(kind,'u64'),Not(anyof(b,['<<','>>'])))),[C('宽运算',lhs,b)],[C('窄整数运算',lhs,b)])])], '左类型','操作')
    proc(
        "窄整数运算",
        [
            If(
                Or(eq(lhs, u), And(eq(kind, u), Not(anyof(b, ["<<", ">>"])))),
                [C("无符号运算", b)],
                [C("二元运算", b)],
            )
        ],
        "左类型",
        "操作",
    )
    # Multiply, add, subtract and left shift retain the same low word as signed x86.
    ops = {
        "+": "01c8",
        "-": "29c8",
        "*": "0fafc1",
        "/": "31d2f7f1",
        "%": "31d2f7f189d0",
        "&": "21c8",
        "|": "09c8",
        "^": "31c8",
        "<<": "d3e0",
        ">>": "d3e8",
    }
    cond = {"<": "92", "<=": "96", ">": "97", ">=": "93", "==": "94", "!=": "95"}
    proc(
        "无符号运算",
        [
            *E("pop rcx", "pop rax"),
            *choose(
                *[
                    x
                    for op, h in ops.items()
                    for x in (eq(b, op), [ins("uint32 " + op, h), setv("结果类型", u)])
                ],
                *[
                    x
                    for op, h in cond.items()
                    for x in (
                        eq(b, op),
                        [ins("uint32 " + op, "39c80f" + h + "c00fb6c0"), setv("结果类型", "bool")],
                    )
                ],
                [fail("E1053 无符号操作不支持")],
            ),
            *E("push rax"),
        ],
        "操作",
    )
    proc(
        "输出无符号",
        [
            *E("pop rax"),
            ins("skip %u format", "e903000000257500"),
            C("相对寻址", "uint32 format", "488d0d", minus(V("RVA"), 3)),
            ins("mov edx, eax", "89c2"),
            *E("save and align stack", "call printf", "restore stack"),
        ],
    )
