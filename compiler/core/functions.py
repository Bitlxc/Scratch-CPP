"""Scratch block definitions: functions."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, access, adv, fail, idx, index, ins, isT, loop, take
from compiler.core.scope import at
from compiler.core.locals import disp, f, num, repeat, typ

proc(
    "函数体",
    [
        If(Not(eq(f, "main")), [setv("大入口帧", 0)]),
        setv("直构词号", 0),
        setv("直构槽", 0),
        If(gt(index("类名", typ), 0), [C("分析类返回", typ)]),
        setv("返回区峰值", 0),
        setv("临时返回字节", 0),
        If(gt(index("函数名", f), 0), [fail("重复函数定义")]),
        add("函数名", f),
        add("返回类型", typ),
        setv("本函数返回", typ),
        setv("函数标记", f),
        If(
            And(eq(V("COFF开关"), 1), Or(gt(index("内联方法名", f), 0), Not(eq(V("静态作用类"), "")))),
            [add("内部函数标签", cat("fn:", f, "/", num))],
        ),
        C("定位", cat("fn:", f, "/", num)),
        If(
            eq(V("大入口帧"), 1),
            [
                ins("large entry frame", "554889e54883e4f04881ec20080000"),
                ins("reserve additional entry storage", "4881ec00100000"),
                C("入口取参"),
            ],
            [ins("frame: push rbp; mov rbp,rsp; align; reserve", "554889e54883e4f04881ec20080000")],
        ),
        If(eq(V("COFF开关"), 1), [C("初始化临时串")]),
        setv("复制", 1),
        If(
            # A hidden friend has no `this`, but uses the operator stack ABI.
            Or(eq(typ, "LRESULT"), And(eq(V("COFF开关"), 1),
                And(eq(V("当前类"), ""), eq(index("友元键140", f), 0)))),
            [
                If(
                    And(eq(typ, "LRESULT"), Not(eq(V("签名"), "_HWND_UINT_WPARAM_LPARAM"))),
                    [fail("窗口过程签名不匹配")],
                ),
                C("接收参数", num),
                C("向量参数副本", num),
            ],
            [
                repeat(
                    num,
                    C(
                        "小端32",
                        plus(16, mul(8, plus(minus(num, V("复制")), gt(index("记录名", typ), 0)))),
                    ),
                    If(
                        And(eq(item("类型", V("复制")), "double"), eq(item("维数", V("复制")), 0)),
                        [
                            ins("receive double argument", disp("f20f1085")),
                            C("小端32", minus(0, item("偏移", V("复制")))),
                            ins("save double parameter", disp("f20f1185")),
                        ],
                        [ins("load argument", disp("488b85")), access("parameter", V("复制"))],
                    ),
                    If(
                        And(
                            gt(index("记录名", item("类型", V("复制"))), 0),
                            Not(Or(has(f, "#copy"), has(f, "#move"))),
                        ),
                        [C("传值记录", V("复制"), item("类型", V("复制")))],
                    ),
                    inc("复制"),
                )
            ],
        ),
        If(eq(f, "main"), [C("静态初始化", idx), C("全局数组初始化")]),
        If(
            Not(eq(V("当前类"), "")),
            [
                C("绑定成员", V("当前类")),
                If(
                    isT(":"),
                    [
                        If(
                            gt(index("记录名", V("当前类")), 0),
                            [C("构造成员", V("当前类"))],
                            [C("类初值生成", V("当前类"))],
                        )
                    ],
                ),
            ],
        ),
        C("复合语句"),
        If(
            gt(plus(V("占用"), V("返回区峰值")), plus(2048, mul(4096, V("大入口帧")))),
            [fail("局部变量和临时返回区超过 2048 字节")],
        ),
        If(eq(V("COFF开关"), 1), [C("释放至", item("边界"))]),
        *E("xor eax, eax"),
        ins("leave; ret", "c9c3"),
    ],
    "函数",
    "类型名",
)
proc(
    "函数",
    [
        setv("大入口帧", 0),
        If(gt(index("模板名", f), 0), [fail("E684 同名普通函数与模板暂不混用")]),
        setv("签名", ""),
        setv("声明函数", f),
        inc("游标", 2),
        take("("),
        C("进作用域"),
        setv("占用", 0),
        setv("参数数", 0),
        clear("本次缺省"),
        setv("含缺省", 0),
        If(
            Not(isT(")")),
            [
                If(
                    And(
                        And(eq(f, "main"), Or(eq(V("模式"), "single"), eq(V("COFF开关"), 1))),
                        And(isT("int"), eq(at(2), ",")),
                    ),
                    [C("入口形参")],
                    [C("普通函数参数"), loop(Not(isT(",")), adv, C("普通函数参数"))],
                )
            ],
        ),
        take(")"),
        If(And(isT("throw"), eq(V("COFF开关"), 1)), [take("throw"), take("("), take(")")]),
        If(
            And(
                eq(V("含缺省"), 1),
                Or(Not(eq(V("模式"), "single")), Or(eq(f, "main"), eq(typ, "LRESULT"))),
            ),
            [fail("E523 此函数不支持默认参数")],
        ),
        If(
            gt(index("类名", typ), 0),
            [
                If(Not(eq(V("模式"), "single")), [fail("E601 类返回限单文件")]),
                If(
                    eq(index("类工厂", f), 0),
                    [add("类工厂", f), add("工厂类型", typ), add("工厂参数数", num)],
                    [
                        If(
                            Or(
                                Not(eq(item("工厂类型", index("类工厂", f)), typ)),
                                Not(eq(item("工厂参数数", index("类工厂", f)), num)),
                            ),
                            [fail("E601 类返回声明不匹配")],
                        )
                    ],
                ),
            ],
        ),
        If(
            eq(V("COFF开关"), 1),
            [C("签名声明", f, typ)],
            [
                If(
                    And(eq(V("模式"), "single"), And(Not(eq(f, "main")), Not(eq(typ, "LRESULT")))),
                    [C("数值声明", f, typ)],
                    [C("常规声明", f, typ)],
                )
            ],
        ),
        C("出作用域"),
    ],
    "函数",
    "类型名",
)
proc(
    "常规声明",
    [
        If(eq(index("候选方法124", f), 0), [C("登记数值形参", f)]),
        If(eq(V("预登模板124"), 1),
            [C("静态候选124", f, typ)],
            [If(isT(";"), [add("原型名", f), add("原型类型", typ), adv], [C("函数体", f, typ)])]),
    ],
    "函数",
    "类型名",
)
