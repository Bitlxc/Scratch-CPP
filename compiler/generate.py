"""Register Scratch procedures in deterministic block-ID order."""

from compiler.sb3 import *
from compiler.core.dsl import *
from compiler.core import lexer as _lexer
from compiler.core.lexer import pairs
from compiler.core import scope as _scope
from compiler.core.scope import nextT, at, constid, ascii_chars
from compiler.core import windows as _windows
from compiler.core.windows import win_constants, apis, constants, wide, install_window
from compiler.core import conversions as _conversions
from compiler.core import pointers as _pointers
from compiler.core.pointers import intpointer
from compiler.core.atoms import nested97, static_cases
from compiler.core import operators as _operators
from compiler.core.operators import calc, prev
from compiler.core import assignment as _assignment
from compiler.core.assignment import nextT, Cobj
from compiler.core import console as _console
from compiler.core import control as _control
from compiler.core.control import lab, mark, jump, cond, body, fresh
from compiler.core import statements as _statements
from compiler.core import locals as _locals
from compiler.core.locals import kind, num, used, f, typ, param, rank, width, count, repeat, disp
from compiler.core import conditional as _conditional
from compiler.core import calls as _calls
from compiler.core import parameters as _parameters
from compiler.core import functions as _functions
from compiler.core import switch as _switch
from compiler.core import translation_unit as _translation_unit
from compiler.core.translation_unit import status

# Object grammar and storage
from compiler.streams import install_streams

install_streams(globals())
from compiler.diskblocks import install_disk

install_disk(globals())
from compiler.lines86 import install_lines86

install_lines86(globals())
from compiler.text87 import install_text87

install_text87(globals())
from compiler.stringvector89 import install_stringvector89

install_stringvector89(globals())
from compiler.fstream89 import install_fstream89

install_fstream89(globals())
from compiler.escapes89 import install_escapes89

install_escapes89(globals())
from compiler.adjacent_literals95 import install_adjacent_literals95

install_adjacent_literals95(globals())
from compiler.iterators89 import install_iterators89

install_iterators89(globals())
from compiler.arguments92 import install_arguments92

install_arguments92(globals())
from compiler.strings90 import install_strings90

install_strings90(globals())
from compiler.include_paths101 import install_include_paths
install_include_paths(globals())
from compiler.standard7 import install_standard

install_standard(globals())
from compiler.fixed import install_fixed

install_fixed(globals())
from compiler.containers import install_containers

install_containers(globals())
from compiler.c_types104 import install_c_types
install_c_types(globals())
from compiler.uint64_107 import install_u64
install_u64(globals())
from compiler.constants110 import install_constants
install_constants(globals())
from compiler.unsigned105 import install_unsigned
install_unsigned(globals())
from compiler.wchar108 import install_wchar
from compiler.utf16_108 import install_utf16
install_wchar(globals())
install_utf16(globals())
from compiler.byte109 import install_byte
install_byte(globals())
from compiler.integral111 import install_integral111
install_integral111(globals())
from compiler.charptr106 import install_charptr
install_charptr(globals())
from compiler.declarations103 import install_declarations
install_declarations(globals())
from compiler.member_templates100 import install_member_templates
install_member_templates(globals())
from compiler.initializers99 import install_initializers
install_initializers(globals())
from compiler.classes import install_classes

install_classes(globals())
from compiler.records import install_records

install_records(globals())
from compiler.bags import install_bags

install_bags(globals())
from compiler.lifetime import install_lifetime

install_lifetime(globals())
from compiler.objects import install

install(globals())
proc(
    "按键函数",
    [
        adv,
        *eat("(", ")"),
        *E("save and align stack"),
        If(eq(a, "_kbhit"), E("call _kbhit"), E("call _getch")),
        *E("restore stack", "push rax"),
    ],
    "值",
)
from compiler.scalar64 import install_scalars

install_scalars(globals())
install_window(globals())
from compiler.coff import install_coff

install_coff(globals())
from compiler.const_arrays113 import install_tables
install_tables(globals())
from compiler.constant_expr114 import install_constant_expr
install_constant_expr(globals())
from compiler.overload51 import install_overloads

install_overloads(globals())
from compiler.arithmetic62 import install_arithmetic

install_arithmetic(globals())
from compiler.temporary61 import install_temporaries

install_temporaries(globals())
from compiler.return60 import install_returns

install_returns(globals())
from compiler.bootstrap77 import install_stdio

install_stdio(globals())
from compiler.strings79 import install_strings79

install_strings79(globals())
from compiler.buffer80 import install_buffers

install_buffers(globals())
from compiler.preprocess81 import install_preprocessor

install_preprocessor(globals())
from compiler.stream83 import install_stream83

install_stream83(globals())
from compiler.argv84 import install_argv84

install_argv84(globals())
from compiler.template68 import install_templates

install_templates(globals())
from compiler.class71 import install_class_templates

install_class_templates(globals())
from compiler.lazy124 import install_lazy124
install_lazy124(globals())
from compiler.copy58 import install_copy

install_copy(globals())
from compiler.subscript56 import install_subscript

install_subscript(globals())
from compiler.cv50 import install_cv

install_cv(globals())

proc(
    "初始化",
    [
        setv("预登模板124", 0),
        setv("静态作用类", ""),
        setv("运算写回词", 0),
        setv("方法尾缀", ""),
        setv("只读自身", 0),
        setv("诊断点", ""),
        setv("帧末端", 0),
        setv("帧比较位置", 0),
        setv("帧比较", 0),
        setv("直接操作数", 0),
        setv("负常量折叠", 0),
        setv("比较末端", 0),
        setv("直接分支", 0),
        setv("寄存消除", 0),
        setv("栈窗口", 0),
        setv("栈消除", 0),
        setv("窗口前缀", ""),
        setv("压栈前缀", ""),
        setv("持久字节", 0),
        *[clear(n) for n in lists.copy().values() for n in [n[0]]],
        *[setv(n, 0) for n in ["标签号", "作用域", "槽", "命名深度"]],
        setv("游标", 1),
        setv("错误", ""),
        setv("汇编", ""),
        setv("EXE", ""),
        setv("当前类", ""),
        status("正在读取"),
    ],
)
from compiler.linker import install_linker

install_linker(globals())
save(
    [
        C("构建任务"),
        If(And(ok, Not(eq(V("任务"), "compile"))), [status("回填跳转与构建 PE32+"), C("生成PE")]),
        If(
            And(ok, Not(eq(V("任务"), "compile"))),
            [node("localio_write", dict(FILE="main.s", TEXT=asm)), setv("错误", node("localio_error"))],
        ),
        If(
            And(ok, Not(eq(V("任务"), "compile"))),
            [node("localio_binary", dict(HEX=V("EXE"))), setv("错误", node("localio_error"))],
        ),
        If(
            ok,
            [
                If(
                    eq(V("任务"), "compile"),
                    [If(eq(V("模式"),"preprocess"),[status("成功 · 预处理")],[status("成功 · 目标模块")])],
                    [status("成功 · out/main.exe"), node("localio_launch", dict(HEX=V("EXE")))],
                )
            ],
            [status(cat("失败 · ", err))],
        ),
    ]
)
