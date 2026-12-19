"""Generate the compiler's Scratch scripts. No source C++ is read by this generator."""

from compiler.sb3 import *
from functools import reduce

C = call
src = V("源码")
pos = V("字符位置")
ch = char(src, pos)
nx = char(src, plus(pos, 1))
word = V("单词")
idx = V("游标")
t = item("Token", idx)
err = V("错误")
label = V("标签号")
asm = V("汇编")
slot = V("槽")
sym = "符号表"
depth = V("作用域")
a = arg("值")
b = arg("操作")
q = arg("编号")


def exact(x, y):
    return node("localio_same", dict(A=x, B=y))


def anyof(x, choices):
    return reduce(Or, [eq(x, k) for k in choices])


def isT(x):
    return eq(t, x)


def take(x):
    return C("匹配", x)


def fail(x):
    return C("报错", x)


from compiler.native import E, access, backend, codes


def eat(*ts):
    return [take(x) for x in ts]


def loop(stop, *body):
    return until(Or(Not(eq(err, "")), stop), *body)


def append(n, x):
    return setv(n, cat(V(n), x))


def one(c, chars):
    return And(gt(length(c), 0), has(chars, c))


adv = inc("游标")
step = inc("字符位置")
end = gt(pos, length(src))
bad = Not(eq(err, ""))
ok = eq(err, "")
letter = "_abcdefghijklmnopqrstuvwxyz"
digit = "0123456789"
quote = '"'
proc(
    "报错",
    [If(ok, [C("诊断位置"), setv("错误", cat("Token ", idx, " 「", t, "」: ", a, " · ", V("诊断点")))])],
    "值",
)
proc("匹配", [If(exact(t, a), [adv], [fail(cat("需要 ", a))])], "值")


def ins(text, h):
    return C("指令", text, h)


def index(n, x):
    return node("data_itemnumoflist", dict(ITEM=x), L(n))


backend()
