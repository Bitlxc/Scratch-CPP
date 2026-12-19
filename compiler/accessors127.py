"""Scratch lowering for zero-argument typed pointer accessors on COFF class templates."""

from compiler.typed_fields125 import POINTEES


def install_pointer127(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("类")
    key = arg("方法键127")
    tag = arg("指针返回127")
    cv = arg("限定127")
    result = V("结果类型")
    target = V("目标限定")
    name = V("指针名127")

    def symbol(k, qual):
        return cat(k, "#ptr127#", qual)

    def known(k):
        return gt(index("成员名", k), 0)

    def pointer_for(field):
        return [
            x
            for base, p in POINTEES.items()
            for x in (eq(field, base), [setv("指针型127", p)])
        ]

    proc(
        "登记指针返回127",
        [
            setv("返回限定127", "rw"),
            If(isT("const"), [adv, setv("返回限定127", "ro")]),
            *choose(*pointer_for(t), [fail("E1271 不支持的指针返回类型")]),
            adv,
            take("*"),
            If(
                Not(And(eq(nextT, "("), eq(at(2), ")"))),
                [fail("E1271 目前需要无参指针方法")],
            ),
            setv("指针名127", cat(owner, "::", t)),
            add("指针接口127", name),
            If(
                eq(at(3), "const"),
                [setv("指针名127", symbol(name, "ro"))],
                [setv("指针名127", symbol(name, "rw"))],
            ),
            If(known(name), [fail("E1272 重复指针方法签名")]),
            add("成员名", name),
            add("方法类型", cat("ret127:", V("返回限定127"), ":", V("指针型127"))),
            adv,
            C("解析方法尾126", owner),
        ],
        "类",
    )
    proc(
        "选择指针方法127",
        [
            If(
                And(eq(cv, 0), known(symbol(key, "rw"))),
                [setv("指针名127", symbol(key, "rw"))],
                [setv("指针名127", symbol(key, "ro"))],
            ),
            If(Not(known(name)), [fail("E551 const 对象不能调用可写方法")]),
            If(ok, [adv, C("方法实参", name), C("还原指针127", result)]),
        ],
        "方法键127",
        "限定127",
    )
    proc(
        "校验返回127",
        [
            If(
                Not(anyof(tag, [cat("ret127:ro:", result), cat("ret127:rw:", result)])),
                [fail("E1273 方法返回的指针元素类型不匹配")],
            ),
            If(
                And(has(tag, ":rw:"), eq(target, 1)),
                [fail("E1274 指针返回丢失 const 限定")],
            ),
        ],
        "指针返回127",
    )
    proc(
        "还原指针127",
        [
            *choose(
                *[
                    x
                    for p in POINTEES.values()
                    for x in (
                        anyof(tag, ["ret127:ro:" + p, "ret127:rw:" + p]),
                        [setv("结果类型", p)],
                    )
                ],
                [fail("E1273 未知指针类型")],
            ),
            setv("目标限定", plus(0, has(tag, ":ro:"))),
            If(isT("["), [C("返回元素127", result, target)]),
        ],
        "指针返回127",
    )
    proc(
        "返回元素127",
        [
            C("类型寻址125", tag),
            If(
                eq(cv, 1),
                [
                    setv(
                        "结果类型",
                        cat("ref126:ro:", item("元素名127", index("指针名表127", tag))),
                    )
                ],
                [
                    setv(
                        "结果类型",
                        cat("ref126:rw:", item("元素名127", index("指针名表127", tag))),
                    )
                ],
            ),
        ],
        "指针返回127",
        "限定127",
    )
    proc(
        "清理返回127",
        [
            clear("指针接口127"),
            clear("指针名表127"),
            clear("元素名127"),
            *[
                v
                for base, p in POINTEES.items()
                for v in (add("指针名表127", p), add("元素名127", base))
            ],
        ],
    )
