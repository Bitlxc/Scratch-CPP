"""Scratch block definitions: locals."""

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
    digit,
    eat,
    fail,
    index,
    ins,
    isT,
    letter,
    loop,
    one,
    slot,
    sym,
    t,
    take,
)
from compiler.core.assignment import Cobj, nextT
from compiler.core.scope import at, constid
from compiler.core.windows import wide

# Stack ABI: arguments pushed left to right; rbp restores the caller's stack.
# Keep 2 KiB for locals plus Win64 shadow space. Every scalar slot reserves 8 bytes.
kind = V("结果类型")
num = V("参数数")
used = V("占用")
f = arg("函数")
typ = arg("类型名")
param = arg("形参")
rank = V("数组维数")
width = V("宽度")
count = V("元素数")


def repeat(n, *seq):
    return node("control_repeat", {"TIMES": n, "SUBSTACK": list(seq)})


def disp(h):
    return cat(h, V("小端"))


proc(
    "帧访问",
    [
        If(
            eq(item("引用", a), 9),
            [C("成员帧", b, a)],
            [If(eq(item("引用", a), 8), [C("文本引用帧", b, a)], [C("局部帧", b, a)])],
        )
    ],
    "操作",
    "值",
)
proc(
    "局部帧",
    [
        C("小端32", minus(0, item("偏移", a))),
        *choose(
            *[
                x
                for key, h in [
                    ("load", "8b85"),
                    ("store", "8985"),
                    ("inc", "ff85"),
                    ("dec", "ff8d"),
                    ("input", "488d95"),
                    ("address", "488d85"),
                    ("reference", "488b85"),
                    ("wide", "488985"),
                    ("parameter", "488985"),
                ]
                for x in (
                    eq(b, key),
                    [
                        C("整型局部加载", cat(b, " ", item(sym, a)), V("小端"))
                        if key == "load"
                        else ins(cat(b, " ", item(sym, a)), disp(h))
                    ],
                )
            ],
            [fail("帧访问无效")],
        ),
    ],
    "操作",
    "值",
)
proc(
    "维度",
    [
        setv("数组维数", 0),
        setv("元素数", 1),
        setv("宽度", 1),
        loop(
            Not(isT("[")),
            adv,
            inc("数组维数"),
            If(gt(rank, 2), [fail("数组最多支持二维")]),
            If(
                And(isT("]"), And(eq(param, 1), eq(rank, 1))),
                [],
                [
                    If(gt(constid(t), 0), [setv("宽度", item("常量值", constid(t)))], [setv("宽度", t)]),
                    If(Not(And(one(char(width), digit), gt(width, 0))), [fail("需要正整数维度")]),
                    setv("元素数", mul(count, width)),
                    adv,
                ],
            ),
            take("]"),
        ),
    ],
    "形参",
)
proc(
    "绑定",
    [
        # An unnamed parameter still has an ABI slot. Leave the delimiter for the caller.
        If(And(eq(V("COFF开关"),1),And(eq(param,1),anyof(t,[",",")"]))),
           [add(sym,cat("@anonymous:",size(sym)))],
           [If(Not(one(char(t), letter)), [fail("需要变量名")]),
            C("查名字", t),
            If(gt(slot, item("边界")), [fail("重复声明")]),
            add(sym, t),adv]),
        add("类型", typ),
        C("维度", param),
        If(And(eq(typ, "double"), And(eq(param, 1), gt(rank, 0))), [fail("暂不支持浮点数组形参")]),
        add("列宽", width),
        add("维数", rank),
        add("引用", param),
        add("行数", math("divide")(count, width)),
        inc("占用", 8),
        If(
            And(eq(param, 0), gt(rank, 0)),
            [
                If(
                    eq(typ, "double"),
                    [inc("占用", mul(8, count))],
                    [If(eq(typ, "buf80"), [inc("占用", count)], [inc("占用", mul(4, count))])],
                )
            ],
        ),
        If(gt(used, plus(2048, mul(4096, V("大入口帧")))), [fail("函数局部空间超过限制")]),
        add("偏移", used),
    ],
    "类型名",
    "形参",
)
proc(
    "声明类型",
    [
        If(
            And(eq(a, "long"), eq(nextT, "long")),
            [adv, adv, C("声明一项", "i64"), loop(Not(isT(",")), adv, C("声明一项", "i64"))],
            [adv, C("声明一项", typ), loop(Not(isT(",")), adv, C("声明一项", typ))],
        )
    ],
    "类型名",
)
proc(
    "声明一项",
    [C("绑定", typ, 0), If(eq(typ, "double"), [C("小数声明", size(sym))], [C("常规一项", typ)])],
    "类型名",
)
proc(
    "常规一项",
    [
        If(
            eq(rank, 0),
            [
                If(
                    isT("="),
                    [
                        adv,
                        C("表达式"),
                        If(eq(typ,'u8'),[C('字节截断')]),If(eq(typ, "bool"), [C("布尔化")]),
                        If(And(eq(typ, "int"), eq(V("结果类型"), "double")), [C("标量转换", "int")]),
                        *E("pop rax"),
                    ],
                    E("xor eax, eax"),
                ),
                If(anyof(typ,['u64','i64']),[If(eq(V('结果类型'),'int'),[ins('extend negative int','4863c0')]),access('wide',size(sym))],[access('store',size(sym))]),
            ],
            [If(Or(isT("="), isT("{")), [If(isT("="), [adv]), C("数组初值", size(sym), count)])],
        )
    ],
    "类型名",
)
proc(
    "声明",
    [
        If(
            And(isT("string"), Not(eq(at(2), "["))),
            [adv, C("动态声明", "string"), loop(Not(isT(",")), adv, C("动态声明", "string"))],
            [C("非字符串声明")],
        )
    ],
)
proc(
    "非字符串声明",
    [
        If(
            And(isT("char"), Or(eq(nextT, "*"), eq(at(2), "["))),
            [adv, C("字符局部"), loop(Not(isT(",")), adv, C("字符局部"))],
            [C("原声明")],
        )
    ],
)
proc(
    "原声明",
    [
        If(
            Or(
                And(anyof(t, ["int", "double"]), eq(nextT, "&")),
                Or(eq(nextT, "const"), And(isT("int"), And(eq(nextT, "*"), eq(at(2), "const")))),
            ),
            [C("限定声明")],
            [If(Or(Cobj(t), anyof(nextT, ["*", "&"])), [C("对象声明")], [C("声明类型", t)])],
        )
    ],
)
proc(
    "数组下标",
    [If(eq(item("引用", a), 9), [C("字段整型下标")], [take("["), C("表达式"), take("]")])],
    "值",
)
proc(
    "寻址",
    [
        If(eq(item("引用", a), 1), [access("reference", a)], [access("address", a)]),
        *E("push rax"),
        If(
            isT("["),
            [
                If(eq(item("维数", a), 0), [fail("不能索引标量")]),
                C("数组下标", a),
                If(
                    eq(item("维数", a), 2),
                    [
                        C("立即数", item("列宽", a)),
                        *E("push rax"),
                        C("二元运算", "*"),
                        C("数组下标", a),
                        C("二元运算", "+"),
                    ],
                ),
                *E("pop rcx", "pop rax"),
                C("扩展元素下标"),
                If(
                    eq(item("类型", a), "double"),
                    [ins("lea rax,[rax+rcx*8]", "488d04c8")],
                    [ins("lea rax,[rax+rcx*4]", "488d0488")],
                ),
                *E("push rax"),
            ],
        ),
    ],
    "值",
)
proc(
    "取变量",
    [
        C("读取变量值", a),
        If(gt(index("内枚举名", item("类型", a)), 0), [setv("结果类型", item("类型", a))]),
        If(
            # A pointer returned by an object method already has its own pointee cv.
            And(anyof(V("结果类型"), ["ptr", "pu125", "pb125", "pv125"]), Or(eq(item("类型", a), V("结果类型")), gt(item("维数", a), 0))),
            [
                setv(
                    "目标限定",
                    plus(
                        0,
                        Or(
                            gt(index("只读目标", a), 0),
                            And(gt(item("维数", a), 0), gt(index("只读槽", a), 0)),
                        ),
                    ),
                )
            ],
        ),
    ],
    "值",
)
proc(
    "读取变量值",
    choose(objptr.pointer(a), [C("指针成员136",a,0)],
           ref_slot(a),[C("读取引用129",a,item("类型",a))],
           anyof(item('类型',a),['pu125','pb125','pv125']),[access('reference',a),*E('push rax'),C('读类型指针125',item('类型',a))],
        anyof(item('类型',a),['pbyte109','bytebuf109','robyte113']),[C('字节指针读取',a)],
        anyof(item('类型',a),['wro108','wrw108','wbuf108','wslot108']),[C('宽指针读取',a)],
        eq(item("类型", a), "cslot106"),
        [access("reference", a), *E("push rax"), setv("结果类型", "cslot106")],
        eq(item("类型", a), "cstr"),
        [C("只读字符读取", a)],
        anyof(item('类型',a),['u64','i64']),[access('reference',a),*E('push rax'),setv('结果类型',item('类型',a))],
        eq(item("类型", a), "sit89"),
        [access("reference", a), *E("push rax"), setv("结果类型", "sit89")],
        eq(item("类型", a), "charit89"),
        [access("reference", a), *E("push rax"), setv("结果类型", "cp80")],
        eq(item("类型", a), "fstream"),
        [C("双向流状态", a)],
        eq(item("类型", a), "svec89"),
        [C("文本向量读", a)],
        anyof(item("类型", a), ["argv84", "roargv89"]),
        [C("参数表读取", a)],
        eq(item("类型", a), "streambuf83"),
        [C("缓冲区取字节")],
        anyof(item("类型", a), ["buf80", "cp80"]),
        [C("读可写字符", a)],
        eq(item("类型", a), "cstr"),
        [C("取只读字串", a)],
        eq(item("类型", a), "vptr"),
        [access("reference", a), *E("push rax"), setv("目标限定", 0), setv("结果类型", "vptr")],
        eq(item("类型", a), "pptr"),
        [access("reference", a), *E("push rax"), setv("结果类型", "pptr")],
        And(And(eq(item("类型", a), "int"), eq(item("维数", a), 1)), Not(isT("["))),
        [C("寻址", a), setv("结果类型", "ptr")],
        has(item("类型", a), "rptr:"),
        [
            If(
                anyof(t, ["[", "->"]),
                [C("数组记录读", a, item("列宽", a))],
                [access("reference", a), *E("push rax"), setv("结果类型", item("类型", a))],
            )
        ],
        eq(item("类型", a), "dptr"),
        [
            access("reference", a),
            *E("push rax"),
            If(
                isT("["),
                [C("浮点指针下标"), ins("load heap double", "58f20f1000"), C("压入小数")],
                [setv("结果类型", "dptr")],
            ),
        ],
        has(item("类型", a), "crefbag:"),
        [C("借用向量读取", a)],
        has(item("类型", a), "bag:"),
        [C("背包读", a, item("类型", a))],
        has(item("类型", a), "heap:"),
        [C("动态读", a, item("类型", a))],
        And(gt(index("记录名", item("类型", a)), 0), gt(item("维数", a), 0)),
        [C("数组记录读", a, item("类型", a))],
        anyof(item("类型", a), ["ifstream", "ofstream"]),
        [C("文件状态", a)],
        eq(item("类型", a), "stream"),
        [access("reference", a), *eat(".", "str", "(", ")"), *E("push rax"), setv("结果类型", "string")],
        has(item("类型", a), "seq:"),
        [C("序列读取", a)],
        has(item("类型", a), "pair:"),
        [C("二元读取", a)],
        And(gt(index("前置类135", item("类型", a)), 0), And(eq(index("类名", item("类型", a)), 0),isT("."))),
        [fail(cat("E1353 成员访问需要完整的类定义: ",item("类型",a)))],
        gt(index("类名", item("类型", a)), 0),
        [C("实例读取", a)],
        [C("非类变量", a)],
    ),
    "值",
)
proc(
    "非类变量",
    [
        If(
            has(item("类型", a), "tplref:"),
            [C("模板引用读", a)],
            [If(Cobj(item("类型", a)), [C("对象值", a)], [C("普通取值", a)])],
        )
    ],
    "值",
)
proc(
    "普通取值",
    choose(
        anyof(item("类型", a), wide),
        [access("reference", a), *E("push rax"), setv("结果类型", "int")],
        eq(item("类型", a), "MSG"),
        [C("消息字段读", a)],
        eq(item("类型", a), "double"),
        [C("浮点读", a)],
        [C("整数取值", a)],
    ),
    "值",
)
proc(
    "整数取值",
    [
        If(
            gt(item("维数", a), 0),
            [
                If(
                    isT("["),
                    [C("寻址", a), *E("pop rax"), ins("load element", "8b00"), *E("push rax")],
                    [C("寻址", a)],
                )
            ],
            [
                access("load", a),
                *E("push rax"),
                If(
                    anyof(t, ["++", "--"]),
                    [C("检查写入", a), If(eq(item('类型',a),'u8'),[C('字节自增减',a,t)],[If(isT("++"), [access("inc", a)], [access("dec", a)])]), adv],
                ),
            ],
        ),
        setv("结果类型", item("类型", a)),
    ],
    "值",
)
