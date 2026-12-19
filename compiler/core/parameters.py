"""Scratch block definitions: parameters."""

from compiler.sb3 import *
from compiler import object_ptr136 as objptr
from compiler import incomplete135
from compiler import void_params134
from compiler import class_alias130 as aliases130
from compiler.core.dsl import C, adv, anyof, append, eat, fail, index, isT, sym, t, take, idx
from compiler.core.scope import at
from compiler.core.atoms import nested97
from compiler.core.assignment import nextT
from compiler.core.locals import num, typ, used
from compiler.core.windows import wide

proc(
    "形参",
    [
        setv("指针自身限定", 0),
        setv("形参限定", 0),
        If(isT("const"), [adv, setv("形参限定", 1)]),
        If(anyof(t,["size_t","UINT_PTR"]),[node("data_replaceitemoflist",dict(INDEX=idx,ITEM="u64"),L("Token"))]),
        If(isT("unsigned"), [C("无符号类型")]),
        If(And(isT("long"), eq(nextT, "long")), [adv, node("data_replaceitemoflist", dict(INDEX=idx, ITEM="i64"), L("Token"))]),
        If(aliases130.known(t), [C("类名展开130",idx)]),
        If(gt(index("类型别名表", t), 0), [C("标量别名使用")]),
        If(isT("std"), eat("std", "::")),
        If(isT("LPWSTR"),[adv,append("签名","_wrw108"),C("绑定","wrw108",1)],
           [If(And(eq(V("COFF开关"),1),objptr.formal()),
           [C("类指针形参136",t,V("形参限定"))],
           [If(And(eq(V("COFF开关"),1),incomplete135.ref_formal(t)),
           [C("对象形参131",t,V("形参限定"))],
           [If(And(eq(V("COFF开关"),1),And(anyof(t,["u32","bool","vptr","u8"]),eq(nextT,"&"))),
           [C("声明引用129",t)],
           [If(And(eq(V("COFF开关"),1),And(anyof(t,["u32","bool","vptr"]),eq(nextT,"*"))),
           [C("类型形参128",t)],
           [If(And(eq(V("COFF开关"),1),And(isT("int"),And(eq(nextT,"("),eq(at(2),"*")))),
           [C("声明回调形参")],
           [If(And(isT("void"),eq(nextT,"*")),[If(eq(V("COFF开关"),1),[C("无型形参134")],[adv,take("*"),append("签名","_vptr"),C("绑定","vptr",1)])],
            [If(
            isT("u8"),
            [C("字节形参")],
            [
                If(
                    isT("wchar_t"),
                    [C("宽字符形参")],
                    [
                        If(
                            isT("ostream"),
                            [C("输出流形参")],
                            [
                                If(
                                    nested97,
                                    [C("嵌套枚举形参")],
                                    [
                                        If(
                                            And(isT("fstream"), eq(V("COFF开关"), 1)),
                                            [
                                                adv,
                                                take("&"),
                                                append("签名", "_fstream"),
                                                C("绑定", "fstream", 1),
                                            ],
                                            [
                                                If(
                                                    And(
                                                        eq(V("COFF开关"), 1),
                                                        Or(
                                                            isT("vector"), gt(index("文本向量别名", t), 0)
                                                        ),
                                                    ),
                                                    [
                                                        If(
                                                            Or(
                                                                Not(isT("vector")),
                                                                Or(
                                                                    eq(at(2), "string"),
                                                                    And(
                                                                        eq(at(2), "std"),
                                                                        eq(at(4), "string"),
                                                                    ),
                                                                ),
                                                            ),
                                                            [C("向量传参声明")],
                                                            [C("只读记录容器形参")],
                                                        )
                                                    ],
                                                    [
                                                        If(
                                                            Not(
                                                                Or(
                                                                    Or(
                                                                        gt(index("类名", t), 0),
                                                                        gt(index("枚举名", t), 0),
                                                                    ),
                                                                    Or(
                                                                        gt(index("记录名", t), 0),
                                                                        anyof(
                                                                            t,
                                                                            [
                                                                                "int",
                                                                                "vptr",
                                                                                    "u32",
                                                                                "u64",
                                                                                "i64",
                                                                                "bool",
                                                                                "char",
                                                                                "string",
                                                                                "short",
                                                                                "double",
                                                                                "UINT",
                                                                            ]
                                                                            + wide,
                                                                        ),
                                                                    ),
                                                                )
                                                            ),
                                                            [fail("不支持的参数类型")],
                                                        ),
                                                        If(
                                                            And(
                                                                eq(nextT, "*"), gt(index("记录名", t), 0)
                                                            ),
                                                            [
                                                                append("签名", cat("_rptr:", t)),
                                                                C("指针形参", t),
                                                            ],
                                                            [
                                                                If(
                                                                    And(
                                                                        eq(V("COFF开关"), 1),
                                                                        And(isT("char"), eq(nextT, "*")),
                                                                    ),
                                                                    [C("字符指针参数106")],
                                                                    [
                                                                        append("签名", cat("_", t)),
                                                                        C("形参名", t),
                                                                    ],
                                                                )
                                                            ],
                                                        ),
                                                    ],
                                                )
                                            ],
                                        )
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
        ]),]),]),]),]),]),]),
        C("登记限定"),
        inc("参数数"),
    ],
)
proc("指针形参", [adv, C("绑定记录指针", typ)], "类型名")
proc(
    "形参名",
    [
        If(
            And(And(eq(V("COFF开关"), 1), eq(V("当前类"), "")), And(eq(typ, "string"), eq(nextT, "&"))),
            [C("文本引用形参")],
            [C("非文本引用形参名", typ)],
        )
    ],
    "类型名",
)
proc(
    "非文本引用形参名",
    [
        If(
            And(
                And(eq(V("COFF开关"), 1), eq(V("当前类"), "")),
                And(eq(typ, "string"), Not(eq(nextT, "&"))),
            ),
            [
                adv,
                C("绑定", "stringCopy89", 1),
                inc("占用", 8),
                node("data_replaceitemoflist", dict(INDEX=size(sym), ITEM=used), L("偏移")),
            ],
            [C("基础形参名", typ)],
        )
    ],
    "类型名",
)
proc(
    "基础形参名",
    [If(And(eq(typ, "char"), eq(nextT, "*")), [inc("游标", 2), C("字符形参")], [C("非字符形参名", typ)])],
    "类型名",
)
proc(
    "非字符形参名",
    [
        If(And(eq(typ, "int"), eq(nextT, "const")), [adv, setv("形参限定", 1)]),
        If(And(eq(typ, "int"), eq(nextT, "*")), [C("整数指针形参")], [C("普通形参名", typ)]),
    ],
    "类型名",
)
proc(
    "普通形参名",
    [
        adv,
        If(
            And(isT("&"), And(has(V("声明函数"), "#tpl#"), eq(index("类名", typ), 0))),
            [adv, C("绑定模板引用", typ)],
            [C("非模板形参名", typ)],
        ),
    ],
    "类型名",
)
proc(
    "非模板形参名",
    [
        If(
            And(isT("&"), anyof(typ, ["int", "bool"])),
            [adv, add("引用位置", cat(V("声明函数"), "/", plus(num, 1))), C("绑定", "ref", 1)],
            [
                If(
                    And(isT("&&"), gt(index("类名", typ), 0)),
                    [
                        If(
                            eq(index("重载方法符号", V("声明函数")), 0),
                            [fail("E591 暂仅支持类重载的同类右值引用")],
                        ),
                        adv,
                    ],
                    [If(isT("&"), [adv])],
                ),
                C("绑定", typ, 1),
            ],
        )
    ],
    "类型名",
)

