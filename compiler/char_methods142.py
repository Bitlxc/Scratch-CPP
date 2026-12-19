"""Scratch lowering of narrow pointer accessors for ordinary COFF classes."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    adv,
    anyof,
    fail,
    idx,
    index,
    ins,
    isT,
    letter,
    ok,
    one,
    t,
    take,
)
from compiler.core.scope import at, nextT


def char_method142(owner):
    def pointer_at(i):
        return And(eq(at(i), "char"), And(eq(at(i + 1), "*"), eq(at(i + 3), "(")))

    return And(
        And(eq(V("COFF开关"), 1), eq(index("特化类124", owner), 0)),
        Or(pointer_at(0), And(isT("const"), pointer_at(1))),
    )


def install_char_methods142(env):
    owner = arg("类")
    key = arg("接口142")
    cv = arg("限定142")
    sig = arg("参数142")
    name = arg("目标142")
    start = arg("起位142")
    kind = V("结果类型")
    formal = V("字符形参142")
    base = V("字符名142")

    def symbol(k, code, qual):
        return cat(k, "#char142:", code, ":", qual)

    def known(n):
        return gt(index("成员名", n), 0)

    proc(
        "登记字符方法142",
        [
            If(isT("const"), [adv, add("方法类型", "cstr")], [add("方法类型", "cp80")]),
            take("char"),
            take("*"),
            setv("字符名142", cat(owner, "::", t)),
            add("字符接口142", base),
            adv,
            C("扫描字符方法142", owner, idx),
        ],
        "类",
    )
    # Inspect the signature without consuming the parameter tokens used by 方法体.
    proc(
        "扫描字符方法142",
        [
            take("("),
            setv("字符形参142", "none"),
            If(
                Not(isT(")")),
                [
                    *choose(
                        isT("int"),
                        [adv, setv("字符形参142", "int")],
                        anyof(t, ["unsigned", "u32"]),
                        [adv, If(isT("int"), [adv]), setv("字符形参142", "u32")],
                        [fail("E1421 字符指针方法仅接受无参、int 或 unsigned")],
                    ),
                    If(one(char(t), letter), [adv]),
                    If(Not(isT(")")), [fail("E1421 字符指针方法只接受一个位置参数")]),
                ],
            ),
            take(")"),
            If(
                isT("const"),
                [setv("字符名142", symbol(base, formal, "ro"))],
                [setv("字符名142", symbol(base, formal, "rw"))],
            ),
            If(known(base), [fail("E1422 字符指针方法签名重复")]),
            add("成员名", base),
            setv("游标", start),
            C("解析方法尾126", owner),
        ],
        "类",
        "起位142",
    )
    # The receiver has already been pushed. Evaluate a position exactly once,
    # preserving the outer key/cv across nested calls in Scratch argument frames.
    proc(
        "选择字符方法142",
        [
            adv,
            take("("),
            If(
                isT(")"),
                [adv, C("匹配字符方法142", key, cv, "none")],
                [
                    C("表达式"),
                    If(
                        Not(And(isT(")"), anyof(kind, ["int", "u32"]))),
                        [fail("E1423 需要一个整数位置")],
                    ),
                    take(")"),
                    If(ok, [C("匹配字符方法142", key, cv, kind)]),
                ],
            ),
        ],
        "接口142",
        "限定142",
    )
    rw = symbol(key, sig, "rw")
    ro = symbol(key, sig, "ro")
    proc(
        "匹配字符方法142",
        [
            *choose(
                And(eq(cv, 0), known(rw)),
                [C("调用字符方法142", rw, sig)],
                known(ro),
                [C("调用字符方法142", ro, sig)],
                known(rw),
                [fail("E551 const 对象不能调用可写方法")],
                [fail("E1424 没有匹配的字符指针方法")],
            )
        ],
        "接口142",
        "限定142",
        "参数142",
    )
    proc(
        "调用字符方法142",
        [
            If(
                eq(sig, "none"),
                [
                    C("分支", "call ", "e8", cat("fn:", name, "/1")),
                    ins("discard receiver", "4883c408"),
                ],
                [
                    C("分支", "call ", "e8", cat("fn:", name, "/2")),
                    ins("discard receiver and position", "4883c410"),
                ],
            ),
            *E("push rax"),
            setv("结果类型", item("方法类型", index("成员名", name))),
            setv("目标限定", plus(0, eq(kind, "cstr"))),
            If(
                isT("["),
                [
                    C("字符寻址"),
                    ins("load byte at returned pointer", "580fb60050"),
                    setv("结果类型", "char"),
                    setv("目标限定", 0),
                ],
            ),
        ],
        "目标142",
        "参数142",
    )
