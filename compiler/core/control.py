"""Scratch block definitions: control."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    E,
    a,
    access,
    adv,
    anyof,
    eat,
    fail,
    ins,
    isT,
    label,
    loop,
    q,
    slot,
    t,
    take,
)
from compiler.core.assignment import Cobj
from compiler.core.scope import at


def lab(s):
    return cat("L", q, s)


def mark(s):
    return C("定位", lab(s))


def jump(s, op="jmp "):
    return C("分支", op, {"jmp ": "e9", "jz ": "0f84", "jnz ": "0f85"}[op], lab(s))


cond = [take("("), C("表达式"), C("收齐表达式"), take(")"), C("条件标志")]
body = C("语句")
fresh = inc("标签号")
proc(
    "读取输入字节",
    [
        If(isT("std"), eat("std", "::")),
        *eat("cin", ".", "get", "("),
        *E("save and align stack", "call getchar", "restore stack"),
        If(
            isT(")"),
            [*E("push rax"), setv("结果类型", "int")],
            [C("查变量", t), fresh, C("字符流提取", slot, label), adv],
        ),
        take(")"),
    ],
)
# get(char&) used as a loop condition: 0 is data, -1 is EOF. Keep ch unchanged at EOF.
proc(
    "字符流提取",
    [
        C("检查写入", a),
        If(
            Not(And(eq(item("类型", a), "char"), And(eq(item("维数", a), 0), eq(item("引用", a), 0)))),
            [fail("cin.get 需要局部 char 变量")],
        ),
        ins("compare byte with EOF", "83f8ff"),
        jump("EOF", "jz "),
        access("store", a),
        C("立即数", 1),
        jump("Done"),
        mark("EOF"),
        *E("xor eax, eax"),
        mark("Done"),
        *E("push rax"),
        setv("结果类型", "bool"),
    ],
    "值",
    "编号",
)
proc(
    "若",
    [adv, *cond, jump("F", "jz "), body, jump("E"), mark("F"), If(isT("else"), [adv, body]), mark("E")],
    "编号",
)
proc("当", [adv, mark("A"), *cond, jump("E", "jz "), body, jump("A"), mark("E")], "编号")
proc(
    "先做后判",
    [adv, mark("A"), body, mark("C"), take("while"), *cond, jump("A", "jnz "), mark("E"), take(";")],
    "编号",
)
proc(
    "计数循环",
    [
        *eat("for", "("),
        C("进作用域"),
        If(isT("unsigned"),[C("无符号类型")]),
        If(
            Not(isT(";")),
            [
                If(
                    isT("advance"),
                    [C("移动文本位置")],
                    [
                        If(
                            Or(
                                And(isT("std"), And(eq(at(2), "string"), eq(at(4), "iterator"))),
                                And(isT("string"), eq(at(2), "iterator")),
                            ),
                            [C("字符迭代声明")],
                            [
                                If(
                                    Or(anyof(t, ["int", "char", "bool", "size_t", "double", "u32", "u64"]), Cobj(t)),
                                    [C("声明")],
                                    [C("赋值")],
                                )
                            ],
                        )
                    ],
                )
            ],
        ),
        C("标记循环体"),
        take(";"),
        C("收齐表达式"),
        mark("A"),
        If(Not(isT(";")), [C("表达式"), C("收齐表达式"), C("条件标志"), jump("E", "jz ")]),
        take(";"),
        jump("B"),
        mark("U"),
        If(
            Not(isT(")")),
            [If(isT("advance"), [C("移动文本位置")], [C("赋值")]), loop(Not(isT(",")), adv, C("赋值"))],
        ),
        take(")"),
        C("收齐表达式"),
        jump("A"),
        mark("B"),
        body,
        jump("U"),
        mark("E"),
        C("出作用域"),
    ],
    "编号",
)
proc("复合语句", [take("{"), C("进作用域"), loop(isT("}"), body), take("}"), C("出作用域")])
