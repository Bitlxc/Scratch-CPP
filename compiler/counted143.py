"""Emit Scratch signatures and code for count + borrowed source constructors."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    adv,
    anyof,
    eat,
    exact,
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


def counted_ctor(owner):
    # Accept both named and unnamed first parameters, without treating every
    # constructor beginning with unsigned as a two-argument constructor.
    def source(n):
        return And(
            eq(at(n), ","),
            And(
                eq(at(n + 1), "const"),
                Or(
                    And(eq(at(n + 2), "char"), eq(at(n + 3), "*")),
                    And(exact(at(n + 2), owner), eq(at(n + 3), "&")),
                ),
            ),
        )

    return And(
        eq(V("COFF开关"), 1),
        And(
            isT(owner),
            And(
                eq(nextT, "("),
                And(
                    anyof(at(2), ["unsigned", "u32"]),
                    Or(source(3), Or(source(4), source(5))),
                ),
            ),
        ),
    )


def install_counted143(env):
    owner = arg("类")
    start = arg("起位143")
    sig = arg("签名143")
    kind = V("结果类型")

    def ctor(tag):
        return cat(owner, "::", owner, "#count:", tag)

    def known(tag):
        return gt(index("成员名", ctor(tag)), 0)

    def top(k, v):
        return node("data_replaceitemoflist", dict(INDEX=size(k), ITEM=v), L(k))

    proc(
        "对象方法实参143",
        [
            If(
                eq(char(sig, plus(item("实参数量"), 1)), "u"),
                [
                    C("表达式"),
                    If(
                        Not(anyof(kind, ["int", "u32", "char", "bool", "u8"])),
                        [fail("E661 unsigned 位置需要整型参数")],
                    ),
                    top("调用类型串", cat(item("调用类型串"), "u")),
                    top("实参数量", plus(item("实参数量"), 1)),
                ],
                [C("数值一参")],
            )
        ],
        "签名143",
    )
    proc("登记计数构造143", [adv, C("扫描计数构造143", owner, idx)], "类")
    proc(
        "扫描计数构造143",
        [
            take("("),
            adv,
            If(isT("int"), [adv]),
            If(one(char(t), letter), [adv]),
            take(","),
            take("const"),
            If(
                isT("char"),
                [*eat("char", "*"), setv("计数签名143", "bytes")],
                [*eat(owner, "&"), setv("计数签名143", "object")],
            ),
            If(one(char(t), letter), [adv]),
            take(")"),
            If(known(V("计数签名143")), [fail("E1431 计数构造签名重复")]),
            add("成员名", ctor(V("计数签名143"))),
            add("方法类型", "void"),
            setv("游标", start),
            C("解析方法尾126", owner),
        ],
        "类",
        "起位143",
    )
    # Preserve the existing destination, receiver and expression stack. The
    # same two explicit slots are used by both overloads, without re-evaluation.
    proc(
        "构造实参140",
        [
            If(
                And(
                    Or(known("bytes"), known("object")),
                    And(eq(at(2), ","), Not(And(eq(nextT, "*"), eq(at(2), "this")))),
                ),
                [
                    C("查名字", nextT),
                    If(
                        exact(item("类型", V("槽")), owner),
                        [C("常规构造实参140", owner)],
                        [C("调用计数构造143", owner)],
                    ),
                ],
                [C("常规构造实参140", owner)],
            )
        ],
        "类",
    )
    proc(
        "调用计数构造143",
        [
            take("("),
            C("表达式"),
            If(
                Not(anyof(kind, ["int", "u32", "char", "bool", "u8"])),
                [fail("E1432 计数需要整数")],
            ),
            take(","),
            If(
                And(isT("*"), eq(nextT, "this")),
                [
                    If(Not(exact(V("当前类"), owner)), [fail("E1433 需要同类 this")]),
                    *eat("*", "this"),
                    ins("push current receiver as const reference", "ff75f8"),
                    setv("结果类型", owner),
                ],
                [C("表达式")],
            ),
            take(")"),
            *choose(
                exact(kind, owner),
                [setv("计数签名143", "object")],
                anyof(kind, ["cp80", "cstr", "string"]),
                [setv("计数签名143", "bytes")],
                [fail("E1433 需要字符指针或同类引用")],
            ),
            If(Not(known(V("计数签名143"))), [fail("E1434 没有匹配的计数构造函数")]),
            If(
                ok,
                [
                    C("分支", "call ", "e8", cat("fn:", ctor(V("计数签名143")), "/3")),
                    ins("discard receiver and arguments", "4883c418"),
                    *E("push rax"),
                ],
            ),
        ],
        "类",
    )
