"""Scratch block definitions: calls."""

from compiler.sb3 import *
from compiler import object_ptr136 as objptr
from compiler.object_args131 import lookup as object_lookup131
from compiler.refparams129 import lookup as ref_lookup129
from compiler.parameters128 import CALLBACKS
from compiler.core.dsl import C, E, a, adv, anyof, idx, index, ins, isT, loop, slot, take
from compiler.core.locals import disp, f, kind, num, repeat

proc(
    "调用",
    [
        C("查名字", f),
        If(anyof(item("类型",slot),["cbii121", *CALLBACKS]),[C("间接调用",slot)],
            [If(gt(index("类名", item("类型", slot)), 0), [C("对象括号", slot)], [C("命名调用", f)])]),
    ],
    "函数",
)
proc(
    "命名调用",
    [
        If(
            And(
                anyof(f, ["strlen", "strcmp", "strcpy", "strcat"]),
                And(eq(index("函数名", f), 0), eq(index("原型名", f), 0)),
            ),
            [C("字串库调用", f)],
            [C("普通命名调用", f)],
        )
    ],
    "函数",
)
proc(
    "普通命名调用",
    [
        If(
            And(
                anyof(f, ["getchar", "putchar", "exit"]),
                And(eq(index("函数名", f), 0), eq(index("原型名", f), 0)),
            ),
            [C("标准字符调用", f)],
            [C("源程序调用", f)],
        )
    ],
    "函数",
)
proc(
    "源程序调用",
    [If(gt(index("模板名", f), 0), [C("模板调用", f, index("模板名", f))], [C("非模板调用", f)])],
    "函数",
)
proc(
    "非模板调用",
    [
        If(
            gt(index("类工厂", f), 0),
            [C("临时工厂", item("工厂类型", index("类工厂", f)), f)],
            [
                If(
                    And(eq(V("模式"), "single"), gt(index("重载名", f), 0)),
                    [C("数值调用", f)],
                    [C("原调用", f)],
                )
            ],
        )
    ],
    "函数",
)
proc(
    "原调用",
    [
        adv,
        take("("),
        add("实参签名", ""),
        add("调用名", f),
        add("实参数量", 0),
        If(Not(isT(")")), [C("实参"), loop(Not(isT(",")), adv, C("实参"))]),
        take(")"),
        If(eq(V("COFF开关"), 1), [C("签名调用", f)], [C("调用目标", f)]),
        pop("实参签名"),
    ],
    "函数",
)
proc(
    "调用目标",
    [
        If(
            gt(index("函数名", f), 0),
            [setv("结果类型", item("返回类型", index("函数名", f)))],
            [setv("结果类型", item("原型类型", index("原型名", f)))],
        ),
        If(gt(index("记录名", kind), 0), [C("准备记录返回", kind)]),
        If(eq(V("COFF开关"), 1), [C("准备参数", item("实参数量"))]),
        C("分支", "call ", "e8", cat("fn:", f, "/", item("实参数量"))),
        If(eq(V("COFF开关"), 1), [ins("restore caller stack", "488b642440")]),
        If(gt(index("记录名", kind), 0), [ins("discard result argument", "4883c408")]),
        C("小端32", mul(item("实参数量"), 8)),
        ins("discard arguments", disp("4881c4")),
        pop("实参数量"),
        pop("调用名"),
        If(
            gt(index("函数名", f), 0),
            [setv("结果类型", item("返回类型", index("函数名", f)))],
            [setv("结果类型", item("原型类型", index("原型名", f)))],
        ),
        If(And(eq(V("COFF开关"), 1), eq(kind, "string")), [C("登记临时串")]),
        If(eq(kind, "double"), [C("压入小数")], E("push rax")),
    ],
    "函数",
)
# The name and 1-based argument position are stable across nested calls.
# Record only value scalars: array and reference arguments carry addresses.
proc(
    "登记数值形参",
    [
        setv("形参序号", 1),
        repeat(
            num,
            If(
                And(
                    eq(item("维数", V("形参序号")), 0),
                    anyof(item("类型", V("形参序号")), ["double", "int", "bool", "i64", "u64", "vptr"]),
                ),
                [
                    add("数值形参键", cat(f, "/", V("形参序号"))),
                    add("数值形参类型", item("类型", V("形参序号"))),
                ],
            ),
            inc("形参序号"),
        ),
    ],
    "函数",
)
proc(
    "数值实参转换",
    [
        If(
            And(eq(V("COFF开关"), 0), anyof(kind, ["int", "bool", "char", "double"])),
            [
                setv(
                    "目标形参",
                    item(
                        "数值形参类型",
                        index("数值形参键", cat(item("调用名"), "/", plus(item("实参数量"), 1))),
                    ),
                ),
                If(eq(V("目标形参"), "bool"), [C("布尔化")]),
                If(eq(V("目标形参"), "double"), [C("提升小数")]),
                If(And(eq(V("目标形参"), "int"), eq(kind, "double")), [C("标量转换", "int")]),
            ],
        )
    ],
)
proc("实参", [C("求调用实参", idx)])
proc(
    "求调用实参",
    [
        If(And(eq(V("COFF开关"),1),gt(objptr.lookup,0)),
           [C("类指针实参136",item(objptr.classes,objptr.lookup),item(objptr.quals,objptr.lookup))],
           [If(And(eq(V("COFF开关"),1),gt(object_lookup131,0)), [C("对象实参131",object_lookup131)],
           [If(And(eq(V("COFF开关"),1),gt(ref_lookup129,0)), [C("绑定引用129",item("引用模式129",ref_lookup129))], [C("一般实参")])])]),
        If(And(eq(V("COFF开关"),1),gt(index("只读字符形参141",cat(item("调用名"),"/",plus(item("实参数量"),1))),0)), [C("尝试字符转换141")]),
        If(eq(V("结果类型"),"pv125"),[C("检查槽实参134",a)]),
        If(And(eq(V("COFF开关"), 1), gt(size("实参签名"), 0)), [C("登记实参来源", a)]),
        C("登记实参"),
    ],
    "值",
)
proc(
    "一般实参",
    [
        If(
            gt(index("引用位置", cat(item("调用名"), "/", plus(item("实参数量"), 1))), 0),
            [
                C(
                    "引用实值",
                    plus(
                        0,
                        gt(index("只读引用参数", cat(item("调用名"), "/", plus(item("实参数量"), 1))), 0),
                    ),
                )
            ],
            [C("表达式"), C("检查指针参数"),
             If(eq(item("数值形参类型", index("数值形参键", cat(item("调用名"), "/", plus(item("实参数量"), 1)))), "vptr"),
                [C("检查无型指针")]),
             C("数值实参转换")],
        )
    ],
)
proc(
    "登记实参",
    [
        If(
            gt(size("实参签名"), 0),
            [
                If(eq(V("COFF开关"), 1), [add("参数队列", kind)]),
                node(
                    "data_replaceitemoflist",
                    dict(INDEX=size("实参签名"), ITEM=cat(item("实参签名"), "_", kind)),
                    L("实参签名"),
                ),
            ],
        ),
        setv("本次参数", plus(1, item("实参数量"))),
        pop("实参数量"),
        add("实参数量", V("本次参数")),
    ],
)
