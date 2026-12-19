"""Scratch block definitions: windows."""

from compiler.sb3 import *
from compiler.core.dsl import C, E, adv, anyof, eat, fail, ins, t, take
from compiler.core.scope import constid

# User32 calls: only a null owner, string arguments and integer flags.
win_constants = {
    "MB_OK": 0,
    "MB_OKCANCEL": 1,
    "MB_YESNOCANCEL": 3,
    "MB_YESNO": 4,
    "MB_ICONERROR": 16,
    "MB_ICONQUESTION": 32,
    "MB_ICONWARNING": 48,
    "MB_ICONINFORMATION": 64,
    "IDOK": 1,
    "IDCANCEL": 2,
    "IDYES": 6,
    "IDNO": 7,
}
from compiler.window21 import apis, constants, wide, install_window

win_constants.update(constants)
proc(
    "窗口常量",
    [
        If(
            eq(constid("MB_OK"), 0),
            [op for k, v in win_constants.items() for op in (add("常量名", k), add("常量值", v))],
        )
    ],
)
proc(
    "消息框",
    [
        *eat("MessageBoxA", "("),
        If(anyof(t, ["NULL", "nullptr", "0"]), [adv], [fail("消息框只支持空父窗口")]),
        take(","),
        C("表达式"),
        If(Not(eq(V("结果类型"), "string")), [fail("需要消息文本")]),
        take(","),
        C("表达式"),
        If(Not(eq(V("结果类型"), "string")), [fail("需要窗口标题")]),
        take(","),
        C("表达式"),
        If(Not(eq(V("结果类型"), "int")), [fail("需要整数标志")]),
        take(")"),
        ins("flags r9d, caption r8, message rdx", "448b0c244c8b442408488b5424104883c418"),
        *E("xor ecx, ecx", "save and align stack", "call MessageBoxA", "restore stack", "push rax"),
        setv("结果类型", "int"),
    ],
)
