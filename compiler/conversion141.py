"""Implicit narrow string conversions in COFF ordinary classes.

Share the normal member signature/body and stack ABI. The receiver is already
on the stack; only convert in contexts requesting a read-only byte pointer.
"""

from compiler.sb3 import *
from compiler.core.dsl import C, E, eat, fail, index, ins, isT
from compiler.core.scope import at, nextT


def install_conversion141(env):
    cl = arg("类")
    kind = V("结果类型")

    def op(owner):
        return cat(owner, "::operator#cstr")

    proc(
        "声明字符转换141",
        [
            If(
                Or(
                    gt(index("特化类124", cl), 0),
                    Not(
                        And(eq(nextT, "const"), And(eq(at(2), "char"), eq(at(3), "*")))
                    ),
                ),
                [fail("E1411 仅支持普通类 operator const char *")],
            ),
            *eat("operator", "const", "char", "*"),
            If(
                Not(And(isT("("), And(eq(nextT, ")"), eq(at(2), "const")))),
                [fail("E1412 字符转换要求无参 const 方法")],
            ),
            If(gt(index("成员名", op(cl)), 0), [fail("E1413 重复的字符转换")]),
            If(Not(eq(at(3), "{")), [fail("E1414 字符转换需要类内定义")]),
            add("成员名", op(cl)),
            add("方法类型", "cstr"),
            C("解析方法尾126", cl),
        ],
        "类",
    )
    proc(
        "尝试字符转换141",
        [
            If(
                And(gt(index("类名", kind), 0), gt(index("成员名", op(kind)), 0)),
                [C("调用字符转换141", kind)],
            )
        ],
    )
    proc(
        "调用字符转换141",
        [
            C("分支", "call ", "e8", cat("fn:", op(cl), "/1")),
            ins("discard string conversion receiver", "4883c408"),
            *E("push rax"),
            setv("结果类型", "cstr"),
            setv("目标限定", 1),
        ],
        "类",
    )
