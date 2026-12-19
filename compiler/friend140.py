"""COFF hidden friends: collect typed signatures, then emit ordinary two-argument bodies."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    ins,
    adv,
    anyof,
    eat,
    exact,
    fail,
    idx,
    index,
    isT,
    letter,
    loop,
    one,
    slot,
    sym,
    t,
    take,
)
from compiler.core.scope import nextT, at


def pair_ctor140(cl, nth):
    # Distinguish the (const T&, character) overload from the copy constructor.
    return And(
        eq(V("COFF开关"), 1),
        And(
            isT(cl),
            And(
                eq(nextT, "("),
                And(
                    eq(nth(2), "const"),
                    And(
                        exact(nth(3), cl),
                        And(
                            eq(nth(4), "&"),
                            And(eq(nth(6), ","), anyof(nth(7), ["char", "wchar_t"])),
                        ),
                    ),
                ),
            ),
        ),
    )


def install_friends140(env):
    cl = arg("类")
    name = arg("函数")
    rhs = arg("右型")
    op = arg("运算")
    saved = arg("原位")
    keys = "友元键140"
    bodies = "友元体140"
    owners = "友元类140"
    n = V("友元序140")
    kind = V("结果类型")
    lhs = V("左参140")
    typ = V("参型140")

    def key(a, b):
        return cat("#friend+", cl, "@", a, ":", b)

    def ctor(c):
        return cat(cl, "::", cl, "#append:", c)

    proc("清理友元140", [clear(keys), clear(bodies), clear(owners)])
    proc(
        "友元形参140",
        [
            If(
                isT("const"),
                [
                    adv,
                    If(
                        isT(cl),
                        [adv, take("&"), setv("参型140", cl)],
                        [
                            If(
                                Not(anyof(t, ["char", "wchar_t"])),
                                [fail("E1402 不支持的友元指针形参")],
                            ),
                            setv("参型140", cat(t, "*")),
                            adv,
                            take("*"),
                        ],
                    ),
                ],
                [
                    If(
                        Not(anyof(t, ["char", "wchar_t", "int"])),
                        [fail("E1402 友元需要同类 const 引用或字符、整数")],
                    ),
                    setv("参型140", t),
                    adv,
                ],
            ),
            If(one(char(t), letter), [adv]),
        ],
        "类",
    )
    proc(
        "友元声明140",
        [
            If(
                Or(Not(eq(V("COFF开关"), 1)), gt(index("特化类124", cl), 0)),
                [fail("E1401 仅支持 COFF 普通类友元")],
            ),
            adv,
            If(
                Not(And(exact(t, cl), And(eq(nextT, "operator"), eq(at(2), "+")))),
                [fail("E1401 需要返回同类的二元 operator+")],
            ),
            *eat(cl, "operator", "+"),
            setv("友元起140", idx),
            take("("),
            C("友元形参140", cl),
            setv("左参140", typ),
            take(","),
            C("友元形参140", cl),
            take(")"),
            If(
                Not(Or(exact(lhs, cl), exact(typ, cl))),
                [fail("E1402 友元至少需要一个同类参数")],
            ),
            C("登记友元140", cl, key(lhs, typ)),
        ],
        "类",
    )
    proc(
        "登记友元140",
        [
            If(gt(index(keys, name), 0), [fail("E1403 友元签名重复")]),
            add(keys, name),
            add(owners, cl),
            If(
                isT(";"),
                [add(bodies, 0), adv],
                [add(bodies, V("友元起140")), C("跳过配对", "{", "}")],
            ),
        ],
        "类",
        "函数",
    )
    # Replay after layout and constructor registration. No receiver or field binding.
    proc(
        "生成友元140",
        [
            setv("友元序140", 1),
            loop(
                gt(n, size(keys)),
                If(
                    And(exact(item(owners, n), cl), gt(item(bodies, n), 0)),
                    [
                        setv("游标", item(bodies, n)),
                        C("友元定义140", cl, item(keys, n)),
                    ],
                ),
                inc("友元序140"),
            ),
            setv("游标", saved),
        ],
        "类",
        "原位",
    )
    proc(
        "友元定义140",
        [
            setv("声明函数", name),
            setv("当前类", ""),
            setv("签名", ""),
            setv("占用", 0),
            setv("参数数", 0),
            C("进作用域"),
            take("("),
            C("形参"),
            take(","),
            C("形参"),
            take(")"),
            add("内联方法名", name),
            C("函数体", name, cl),
            C("出作用域"),
        ],
        "类",
        "函数",
    )
    target = key(cl, kind)
    proc(
        "选择二元140",
        [
            If(
                And(eq(op, "+"), gt(index(keys, target), 0)),
                [
                    If(
                        eq(item(bodies, index(keys, target)), 0),
                        [fail("E1404 友元只有声明，缺少定义")],
                    ),
                    If(
                        gt(index("重载名", cat(cl, "::operator+")), 0),
                        [fail("E1405 暂不混合成员与友元重载")],
                    ),
                    setv("运算目标名", target),
                ],
                [C("解析运算目标", cl, op)],
            )
        ],
        "类",
        "运算",
    )
    proc(
        "追加构造140",
        [
            If(gt(index("成员名", ctor(at(7))), 0), [fail("E1406 重复构造函数")]),
            add("成员名", ctor(at(7))),
            add("方法类型", "void"),
            adv,
            C("解析方法尾126", cl),
        ],
        "类",
    )
    proc(
        "常规构造实参140",
        [
            If(
                And(
                    eq(at(2), ","),
                    Or(
                        gt(index("成员名", ctor("char")), 0),
                        gt(index("成员名", ctor("wchar_t")), 0),
                    ),
                ),
                [
                    C("查名字", nextT),
                    If(
                        Or(eq(slot, 0), Not(exact(item("类型", slot), cl))),
                        [fail("E1407 构造需要同类对象")],
                    ),
                    adv,
                    C("表达式"),
                    take(","),
                    C("表达式"),
                    take(")"),
                    C("调用追加140", cl, kind),
                ],
                [C("方法实参", cat(cl, "::", cl))],
            )
        ],
        "类",
    )
    proc(
        "调用追加140",
        [
            If(
                eq(index("成员名", ctor(rhs)), 0),
                [fail("E1407 未找到匹配的字符构造函数")],
            ),
            C("分支", "call ", "e8", cat("fn:", ctor(rhs), "/3")),
            ins("discard destination and constructor arguments", "4883c418"),
            *E("push rax"),
        ],
        "类",
        "右型",
    )
    proc(
        "直接返回构造140",
        [
            If(gt(index("含对象132", cl), 0), [fail("E1408 直接返回暂不支持嵌入对象")]),
            C("返回区地址"),
            C("清空类实例", cl),
            C("返回区地址"),
            *E("push rax"),
            adv,
            C("构造实参140", cl),
            *E("pop rax"),
        ],
        "类",
    )
