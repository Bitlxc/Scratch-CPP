"""Typed pointer formals and comparator overloads for Scratch code generation."""

from compiler.typed_fields125 import POINTEES

PARAMS = {base: POINTEES[base] for base in ("u32", "bool", "vptr")}
COMPARATORS = {
    "int": ("ptr", "cbppv121"),
    **{base: (ptr, "cb" + base + "128") for base, ptr in POINTEES.items()},
}
CALLBACKS = [tag for ptr, tag in COMPARATORS.values()]


def install_parameters128(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    base = arg("形参元素128")
    proc(
        "类型形参128",
        [
            adv,
            take("*"),
            If(isT("const"), [adv, setv("指针自身限定", 1)]),
            *choose(
                *[
                    part
                    for typ, p in PARAMS.items()
                    for part in (
                        eq(base, typ),
                        [setv("签名", cat(V("签名"), "_", p)), C("绑定", p, 1)],
                    )
                ],
                [fail("E1281 不支持的指针形参")],
            ),
        ],
        "形参元素128",
    )
