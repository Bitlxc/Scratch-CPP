"""Scratch block definitions: pointers."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, a, access, adv, anyof, b, fail, idx, index, ins, isT, slot, sym, t, take
from compiler.core.scope import nextT


# int* arithmetic and lvalues. Keep the address in a Win64 register even when
# widening a DWORD index. An existing 64-bit index keeps its full width.
INDEX_TYPES = ["int", "bool", "char", "u8", "u32", "wchar_t", "u64", "i64"]
def intpointer(x):
    return anyof(x, ["ptr", "pptr", "pu125", "pb125", "pv125"])


proc(
    "扩展元素下标",
    [If(Not(anyof(V("结果类型"), ["u64", "i64"])), [
        If(anyof(V("结果类型"), ["u32", "u8", "wchar_t", "bool"]),
        [ins("zero extend index", "89c9")],
        [ins("sign extend index", "4863c9")])])],
)
proc(
    "指针偏移",
    [
        If(Not(anyof(V("结果类型"), INDEX_TYPES)), [fail("指针偏移需要整数")]),
        *E("pop rcx", "pop rax"),
        # Widen before negation: -(uint32_t)0xffffffff must not wrap to +1.
        C("扩展元素下标"),
        If(eq(b, "-"), [ins("negate widened offset", "4889ca31c94829d1")]),
        If(anyof(a, ["pptr", "pv125"]), [ins("offset int**", "488d04c8")], [If(eq(a,"pb125"),[ins("offset bool*","488d0408")],[ins("offset integer*","488d0488")])]),
        *E("push rax"),
        setv("结果类型", a),
    ],
    "值",
    "操作",
)
proc(
    "指针算术",
    [
        *choose(
            And(intpointer(a), intpointer(V("结果类型"))),
            [
                If(Not(And(eq(b, "-"), eq(a, V("结果类型")))), [fail("指针相减需要相同类型")]),
                ins("difference in bytes", "59584829c8"),
                If(
                    anyof(a, ["pptr", "pv125"]),
                    [ins("pointer size", "b908000000")],
                    [If(eq(a,"pb125"),[ins("bool size","b901000000")],[ins("integer size","b904000000")])],
                ),
                *E("cdq", "idiv ecx", "push rax"),
                setv("结果类型", "int"),
            ],
            intpointer(a),
            [C("指针偏移", a, b)],
            [
                If(Not(And(eq(b, "+"), anyof(a, INDEX_TYPES))), [fail("指针仅支持整数加法")]),
                ins("swap offset and base", "58595051"),
                C("交换指针偏移", V("结果类型"), a),
            ],
        )
    ],
    "值",
    "操作",
)
proc("交换指针偏移", [setv("结果类型", b), C("指针偏移", a, "+")], "值", "操作")
proc(
    "整数左值地址",
    [
        *choose(
            Or(eq(item("类型", a), "ref"), has(item("类型", a), "tplref:")),
            [access("reference", a), *E("push rax")],
            And(eq(item("类型", a), "ptr"), isT("[")),
            [
                access("reference", a),
                *E("push rax"),
                adv,
                C("表达式"),
                take("]"),
                C("指针偏移", "ptr", "+"),
            ],
            gt(item("维数", a), 0),
            [C("寻址", a)],
            [access("address", a), *E("push rax")],
        ),
        If(
            And(eq(item("类型", a), "ptr"), Not(eq(item("Token", minus(idx, 1)), "]"))),
            [
                setv("结果类型", "pptr"),
                If(
                    Or(gt(index("只读槽", a), 0), gt(index("只读目标", a), 0)),
                    [fail("E509 暂不支持多层 const 指针")],
                ),
            ],
            [setv("结果类型", "ptr")],
        ),
        setv("目标限定", plus(0, Or(gt(index("只读槽", a), 0), gt(index("只读目标", a), 0)))),
    ],
    "值",
)
proc(
    "绑定整数引用",
    [
        If(
            isT("*"),
            [adv, C("原子"), If(Not(eq(V("结果类型"), "ptr")), [fail("引用需要整数左值")])],
            [C("查变量", t), adv, C("引用地址", slot)],
        )
    ],
)
proc(
    "引用地址",
    [
        If(
            Or(
                And(eq(item("类型", a), "ptr"), Not(isT("["))), And(gt(item("维数", a), 0), Not(isT("[")))
            ),
            [fail("引用需要整数左值")],
        ),
        If(Not(anyof(item("类型", a), ["int", "bool", "ref", "ptr"])), [fail("引用需要整数左值")]),
        C("整数左值地址", a),
        setv("结果类型", "ptr"),
    ],
    "值",
)
proc(
    "间接写入",
    [
        adv,
        C("原子"),
        If(eq(V("目标限定"), 1), [fail("E502 不可通过指针写入 const 目标")]),
        *choose(
            eq(V('结果类型'),'wslot108'),[C('写回宽指针')],eq(V('结果类型'),'wrw108'),[C('写入宽字符')],eq(V('结果类型'),'wro108'),[fail('E1087 不能写入只读宽字符')],
            eq(V('结果类型'),'robyte113'),[fail('E1138 常量数组不可写')],eq(V('结果类型'),'pbyte109'),[C('字节间接写')],eq(V("结果类型"), "cslot106"),
            [C("只读指针写回")],
            eq(V("结果类型"), "cstr"),
            [fail("E772 只读字符不可写")],
            eq(V("结果类型"), "cp80"),
            [C("字符间接写")],
            eq(V("结果类型"), "pptr"),
            [
                take("="),
                C("表达式"),
                If(Not(eq(V("结果类型"), "ptr")), [fail("需要 int 指针")]),
                ins("store pointer through pointer", "5859488901"),
            ],
            eq(V("结果类型"), "ptr"),
            [C("写元素", t)],
            [fail("写入需要整数指针")],
        ),
    ],
)
# Only the nullptr literal can adopt a double* destination; never reinterpret int*.
proc(
    "指针右值",
    [
        If(
            And(eq(a, "dptr"), And(isT("nullptr"), anyof(nextT, [";", ",", ")"]))),
            [adv, *E("xor eax, eax", "push rax"), setv("目标限定", 0), setv("结果类型", "dptr")],
            [C("表达式")],
        )
    ],
    "值",
)
proc(
    "重绑指针",
    [
        If(
            isT("="),
            [
                adv,
                C("指针右值", item("类型", a)),
                C("校验指针", a),
                If(Not(eq(V("结果类型"), item("类型", a))), [fail("指针赋值类型不符")]),
            ],
            [access("reference", a), *E("push rax"), C("指针步进", item("类型", a), t)],
        ),
        *E("pop rax"),
        access("wide", a),
    ],
    "值",
)
proc(
    "指针步进",
    [
        If(Not(anyof(b, ["++", "--", "+=", "-="])), [fail("不支持的指针操作")]),
        adv,
        If(
            anyof(b, ["++", "--"]),
            [C("立即数", 1), *E("push rax"), setv("结果类型", "int")],
            [C("表达式")],
        ),
        C("指针偏移", a, char(b)),
    ],
    "值",
    "操作",
)
proc(
    "指针前置步进",
    [
        access("reference", a),
        *E("push rax"),
        C("指针步进", item("类型", a), t),
        adv,
        *E("pop rax"),
        access("wide", a),
    ],
    "值",
)
proc(
    "整数指针形参",
    [
        adv,
        take("*"),
        If(isT("const"), [adv, setv("指针自身限定", 1)]),
        If(
            isT("*"),
            [
                If(
                    Or(eq(V("形参限定"), 1), eq(V("指针自身限定"), 1)),
                    [fail("E509 暂不支持多层 const 指针")],
                ),
                adv,
                C("绑定", "pptr", 1),
            ],
            [C("绑定", "ptr", 1)],
        ),
    ],
)

from compiler.void117 import install_void_pointers
install_void_pointers(globals())
