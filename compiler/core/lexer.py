"""Scratch block definitions: lexer."""

from compiler.sb3 import *
from compiler.core.dsl import (
    C,
    a,
    anyof,
    append,
    ch,
    digit,
    end,
    exact,
    fail,
    index,
    letter,
    loop,
    nx,
    one,
    pos,
    quote,
    src,
    step,
    word,
)

proc(
    "扫描字符",
    [
        step,
        setv("单词", "'"),
        If(
            eq(ch, "\\"),
            [append("单词", ch), step, If(Not(one(ch, "nrt0\\'\"")), [fail("不支持的字符转义")])],
        ),
        append("单词", ch),
        append("单词", "'"),
        step,
        If(Not(eq(ch, "'")), [fail("仅支持单个 ASCII 字符")]),
        step,
    ],
)
proc(
    "扫描串",
    [
        setv("单词", quote),
        step,
        loop(
            Or(end, eq(ch, quote)), If(eq(ch, "\\"), [append("单词", ch), step]), append("单词", ch), step
        ),
        If(end, [fail("字符串未闭合")]),
        append("单词", quote),
        step,
    ],
)
proc("连续字符", [loop(Not(one(ch, a)), append("单词", ch), step)], "值")
pairs = [
    "&=",
    "|=",
    "^=",
    "->",
    ">>",
    "++",
    "--",
    "<=",
    ">=",
    "==",
    "!=",
    "+=",
    "-=",
    "*=",
    "/=",
    "%=",
    "<<",
    "::",
    "&&",
    "||",
]
proc(
    "分词一步",
    [
        setv("词起点", pos),
        setv("单词", ""),
        *choose(
            And(exact(ch, "R"), eq(nx, quote)),
            [C("原始字面量")],
            one(ch, " \t\n\r"),
            [step],
            eq(cat(ch, nx), "//"),
            [loop(Or(end, eq(ch, "\n")), step)],
            eq(cat(ch, nx), "/*"),
            [
                inc("字符位置", 2),
                loop(Or(end, eq(cat(ch, nx), "*/")), step),
                If(end, [fail("注释未闭合")]),
                inc("字符位置", 2),
            ],
            eq(ch, "'"),
            [C("扫描字符")],
            eq(ch, quote),
            [C("扫描串")],
            one(ch, letter),
            [C("连续字符", letter + digit)],
            one(ch, digit),
            [
                C("连续字符", digit),
                If(And(exact(word,"0"),one(ch,"xXbB")),[C("连续字符",letter+digit)],
                   [If(one(ch,"uUlL"),[C("连续字符",letter+digit)])]),
                If(And(eq(ch, "."), one(nx, digit)), [append("单词", "."), step, C("连续字符", digit)]),
            ],
            anyof(cat(ch, nx), pairs),
            [setv("单词", cat(ch, nx)), inc("字符位置", 2)],
            [setv("单词", ch), step],
        ),
        If(gt(length(word), 0), [add("Token", word), add("词地址", V("词起点")), add("词源", src)]),
    ],
)
# stage4: resolve quoted project includes in the running VM, in lexical order.
proc(
    "分词",
    [
        C("目标宏初始化"),
        setv("预诊断文件", ""),
        setv("预启用", 1),
        setv("预起点", 1),
        setv("预展开数", 0),
        setv("文件名", V("入口源路径")),
        C("文件词流"),
        setv("游标", 1),
        add("Token", "<EOF>"),
        add("词地址", plus(length(src), 1)),
        add("词源", src),
    ],
)
# Conditional inclusion and macro expansion: preprocess81.py
proc(
    "展开文件",
    [
        setv("文件名", ""),
        setv("字位", 2),
        node(
            "control_repeat",
            dict(TIMES=minus(length(a), 2), SUBSTACK=[append("文件名", char(a, V("字位"))), inc("字位")]),
        ),
        pop("Token"),
        pop("词地址"),
        pop("词源"),
        pop("Token"),
        pop("词地址"),
        pop("词源"),
        pop("Token"),
        pop("词地址"),
        pop("词源"),
        C("包含路径", arg("包含者"), V("文件名")),
        If(
            And(eq(V("错误"),""),eq(index("单次包含", V("文件名")), 0)),
            [
                add("已读文件", V("文件名")),
                If(
                    Or(gt(size("已读文件"),256),Or(gt(V("包含深度"),31),eq(V("文件名"),"main.cpp"))),
                    [fail("包含过多或循环引用")],
                    [
                        setv("源码", node("localio_read", dict(FILE=V("文件名")))),
                        If(
                            Not(eq(node("localio_error"), "")),
                            [fail(node("localio_error"))],
                            [inc("包含深度"),C("文件词流"),inc("包含深度",-1)],
                        ),
                    ],
                ),
            ],
        ),
        setv("文件名",arg("包含者")),
        setv("源码", arg("父文件")),
        setv("字符位置", arg("断点")),
    ],
    "值",
    "父文件",
    "断点",
    "包含者",
)
