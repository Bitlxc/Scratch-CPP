from compiler.core.dsl import index

"""Scratch block definitions: assignment."""

from compiler.sb3 import *
from compiler import object_ptr136 as objptr
from compiler.refparams129 import ref_slot
from compiler.core.dsl import (
    C,
    E,
    a,
    access,
    adv,
    anyof,
    b,
    eat,
    fail,
    idx,
    index,
    ins,
    isT,
    loop,
    slot,
    sym,
    t,
    take,
)
from compiler.core.pointers import intpointer

proc(
    "输入一项",
    [
        take(">>"),
        C("查变量", t),
        C("检查写入", slot),
        If(eq(item("类型", slot), "double"), [fail("暂不支持浮点输入")]),
        *E("xor ecx, ecx", "call fflush"),
        access("input", slot),
        If(eq(item("类型", slot), "char"), E("lea rcx, [rip+fmtchar]"), E("lea rcx, [rip+fmtint]")),
        *E("call scanf", "cmp eax, 1"),
        C("分支", "jnz ", "0f85", "inputEnd"),
        adv,
    ],
)
proc(
    "输入",
    [
        take("cin"),
        If(
            isT("."),
            [
                adv,
                If(anyof(t, ["get", "ignore"]), [adv], [fail("不支持的输入操作")]),
                *eat("(", ")"),
                *E("xor ecx, ecx", "call fflush", "call getchar"),
            ],
            [C("输入一项"), loop(isT(";"), C("输入一项"))],
        ),
        take(";"),
    ],
)
proc("随机种子", [*eat("srand", "("), C("表达式"), *eat(")", ";"), *E("pop rcx", "call srand")])
proc(
    "清屏",
    [
        *eat("system", "("),
        If(anyof(t, ['"cls"', '"clear"']), [adv], [fail("只允许清屏")]),
        *eat(")", ";"),
        *E("lea rcx, [rip+clear]", "call printf"),
    ],
)
proc(
    "跳出",
    [
        If(
            eq(size("循环出口"), 0),
            [fail("break 不在循环内")],
            [C("释放至", item("跳出边界")), C("分支", "jmp ", "e9", item("循环出口"))],
        ),
        *eat("break", ";"),
    ],
)
proc(
    "存入",
    [
        If(
            eq(item("类型", a), "double"),
            [If(gt(item("维数", a), 0), [fail("浮点数组需要下标")]), C("小数赋值", a, b)],
            [C("普通存入", a, b)],
        )
    ],
    "值",
    "操作",
)
# A compound operation promotes the left operand before arithmetic. Narrow only the result.
proc(
    "整型写入运算",
    [
        If(
            eq(V("结果类型"), "double"),
            [
                If(
                    Not(eq(b, "=")),
                    [
                        If(Not(anyof(b, ["+=", "-=", "*=", "/="])), [fail("浮点复合赋值不支持此运算")]),
                        C("浮点运算", char(b), "int", "double"),
                    ],
                ),
                If(Not(eq(a, "bool")), [C("标量转换", "int")]),
            ],
            [If(Not(eq(b, "=")), [C("按类型整数运算", a, char(b))])],
        ),
        If(eq(a, "u8"), [C("字节截断")]),
        If(eq(a, "bool"), [C("布尔化")]),
    ],
    "值",
    "操作",
)
proc(
    "普通存入",
    [
        If(
            Not(eq(b, "=")),
            [
                If(anyof(item("类型", a), ["u64", "i64"]), [access("reference", a)], [access("load", a)]),
                *E("push rax"),
            ],
        ),
        adv,
        C("表达式"),
        C("整型写入运算", item("类型", a), b),
        *E("pop rax"),
        If(
            anyof(item("类型", a), ["u64", "i64"]),
            [
                If(eq(V("结果类型"), "int"), [ins("extend signed assignment", "4863c0")]),
                access("wide", a),
            ],
            [access("store", a)],
        ),
    ],
    "值",
    "操作",
)
proc(
    "自增减",
    [
        C("查变量", a),
        C("检查写入", slot),
        If(eq(item("类型", slot), "double"), [fail("浮点数请用复合赋值")]),
        If(
            eq(item("类型", slot), "u8"),
            [C("字节自增减", slot, b)],
            [If(eq(b, "++"), E(access("inc", slot)), E(access("dec", slot)))],
        ),
        inc("游标", 2),
    ],
    "值",
    "操作",
)
nextT = item("Token", plus(idx, 1))


def Cobj(x):
    return Or(
        anyof(x, ["string", "set", "vector", "ptr", "ref"]),
        Or(gt(node("data_itemnumoflist", dict(ITEM=x), L("记录名")), 0), has(x, "vector:")),
    )


proc(
    "浮点指针下标",
    [
        take("["),
        C("表达式"),
        If(Not(anyof(V("结果类型"), ["int", "char", "bool", "u8", "u32", "wchar_t", "i64", "u64"])), [fail("需要整数下标")]),
        take("]"),
        *E("pop rcx", "pop rax"), C("扩展元素下标"), ins("double pointer index", "488d04c850"),
    ],
)
proc(
    "赋值",
    [
        C("查名字", t),
        If(
            And(anyof(item("类型", slot), ["cstr", "wro108", "wrw108"]), anyof(nextT, ["++", "--"])),
            [C("循环移动字符指针", slot, nextT)],
            [C("常规赋值")],
        ),
    ],
)
proc(
    "循环移动字符指针",
    [
        C("检查写入", a),
        access("reference", a),
        If(
            eq(item("类型", a), "cstr"),
            [
                If(
                    eq(b, "++"),
                    [ins("advance char pointer", "4883c001")],
                    [ins("retreat char pointer", "4883e801")],
                )
            ],
            [
                If(
                    eq(b, "++"),
                    [ins("advance wide pointer", "4883c002")],
                    [ins("retreat wide pointer", "4883e802")],
                )
            ],
        ),
        access("wide", a),
        inc("游标", 2),
    ],
    "值",
    "操作",
)
proc(
    "常规赋值",
    [
        C("查名字", t),
        If(And(eq(slot, 0), gt(index("表名113", t), 0)), [fail("E1138 常量数组不可写")]),
        If(And(eq(slot, 0), gt(index("文件常量表", t), 0)), [fail("E1109 文件常量不可写")]),
        If(eq(item("类型", slot), "cstr"), [fail("E772 只读字符指针暂不支持写入")]),
        C("赋值检查"),
        C("查名字", t),
        *choose(
            objptr.pointer(slot), [adv,C("指针成员136",slot,1)],
            ref_slot(slot), [C("写入引用129",slot,item("类型",slot))],
            anyof(item("类型", slot), ["pu125", "pb125", "pv125"]),
            [C("写类型变量125", slot)],
            eq(item("类型", slot), "vptr"),
            [C("改无型指针", slot)],
            eq(item("类型", slot), "sit89"),
            [adv, C("位置赋值", slot)],
            eq(item("类型", slot), "charit89"),
            [adv, C("字符写入", slot)],
            eq(item("类型", slot), "svec89"),
            [adv, C("文本向量写", slot)],
            eq(item("类型", slot), "roargv89"),
            [fail("E916 不可修改只读启动参数")],
            eq(item("类型", slot), "argv84"),
            [adv, C("参数表写入", slot)],
            anyof(item("类型", slot), ["buf80", "cp80"]),
            [adv, C("字符写入", slot)],
            has(item("类型", slot), "tplref:"),
            [C("模板引用写", slot)],
            And(intpointer(item("类型", slot)), Not(eq(nextT, "["))),
            [adv, C("重绑指针", slot)],
            And(anyof(t, ["++", "--"]), intpointer(item("类型", index(sym, nextT)))),
            [C("查变量", nextT), C("指针前置步进", slot)],
            has(item("类型", slot), "rptr:"),
            [If(eq(nextT, "="), [C("更换记录指针", slot)], [C("记录写", slot, item("列宽", slot))])],
            And(eq(item("类型", slot), "dptr"), eq(nextT, "=")),
            [adv, C("重绑指针", slot)],
            eq(item("类型", slot), "dptr"),
            [access("reference", slot), *E("push rax"), adv, C("浮点指针下标"), C("写小数元素", t)],
            And(eq(slot, 0), gt(index("外部变量", t), 0)),
            [C("全局存入", t, nextT)],
            has(item("类型", slot), "bag:"),
            [adv, C("背包写", slot, item("类型", slot))],
            has(item("类型", slot), "heap:"),
            [adv, C("动态写", slot, item("类型", slot))],
            gt(index("记录名", item("类型", slot)), 0),
            [C("记录写", slot, item("类型", slot))],
            has(item("类型", slot), "seq:"),
            [adv, C("序列写入", slot)],
            And(anyof(t, ["++", "--"]), eq(item("Token", plus(idx, 2)), "[")),
            [
                C("查名字", nextT),
                If(
                    gt(index("类名", item("类型", slot)), 0),
                    [C("前置对象下标", slot, t)],
                    [C("前置索引", t)],
                ),
            ],
            gt(index("类名", item("类型", slot)), 0),
            [C("实例写入", slot)],
            isT("*"),
            [C("间接写入")],
            And(gt(slot, 0), Cobj(item("类型", slot))),
            [C("对象赋值", slot)],
            eq(nextT, "["),
            [
                C("查变量", t),
                adv,
                If(
                    eq(item("类型", slot), "double"),
                    [C("寻址", slot), C("写小数元素", t)],
                    [C("寻址", slot), C("写元素", t)],
                ),
            ],
            anyof(t, ["++", "--"]),
            [C("自增减", nextT, t)],
            anyof(nextT, ["++", "--"]),
            [C("自增减", t, nextT)],
            anyof(nextT, ["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^="]),
            [C("查变量", t), adv, C("存入", slot, t)],
            [fail("需要赋值或自增减")],
        ),
    ],
)
