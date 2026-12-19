"""Lazy specialization of single-parameter insertion members on named objects.

Use the class stack ABI: receiver then one read-only scalar or borrowed string.
No token rewriting: bind the formal with the inferred type and compile the original body.
"""


def install_member_templates(env):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    owner = arg("所属类")
    formal = arg("形参名")
    value_type = arg("实例类型")
    name = arg("实例符号")
    decl = index("插入模板类", owner)
    cursor = V("成员实例序")
    inferred = V("插入实参类型")
    proc(
        "登记插入模板",
        [
            *eat("template", "<"),
            If(Not(anyof(t, ["class", "typename"])), [fail("E1000 需要一个类型形参")]),
            adv,
            If(Not(one(char(t), letter)), [fail("E1000 需要模板类型名")]),
            setv("插入类型名", t),
            adv,
            take(">"),
            If(
                Not(And(eq(t, owner), And(eq(nextT, "&"), And(eq(at(2), "operator"), eq(at(3), "<<"))))),
                [fail("E1001 仅支持返回本类引用的成员插入模板")],
            ),
            *eat(owner, "&", "operator", "<<", "("),
            If(gt(decl, 0), [fail("E1002 重复的成员插入模板")]),
            If(
                isT("const"),
                [adv, take(V("插入类型名"))],
                [
                    take(V("插入类型名")),
                    If(Not(isT("const")), [fail("E1003 插入模板需要 const T&")]),
                    adv,
                ],
            ),
            take("&"),
            If(Not(one(char(t), letter)), [fail("E1003 需要具名 const 引用")]),
            add("插入模板类", owner),
            add("插入模板形参", t),
            adv,
            take(")"),
            add("插入模板位置", idx),
            C("跳过配对", "{", "}"),
        ],
        "所属类",
    )
    proc(
        "对象插入链",
        [
            C("查变量", t),
            If(gt(index("只读槽", slot), 0), [fail("E1004 只读对象不能调用可写插入模板")]),
            access("reference", slot),
            *E("push rax"),
            adv,
            loop(Not(isT("<<")), adv, C("加减"), C("推导成员插入", owner, kind)),
            *E("pop rax"),
            take(";"),
        ],
        "所属类",
    )
    proc(
        "推导成员插入",
        [
            If(
                Not(anyof(value_type, ["int", "bool", "char", "string"])),
                [fail(cat("E1005 不支持的插入模板实参 ", value_type))],
            ),
            C("插入实例调用", owner, value_type, cat(owner, "::operator<<$", value_type)),
        ],
        "所属类",
        "实例类型",
    )
    proc(
        "插入实例调用",
        [
            If(
                eq(index("成员实例符号", name), 0),
                [add("成员实例符号", name), add("成员实例所属", owner), add("成员实例实参", value_type)],
            ),
            C("分支", "call ", "e8", cat("fn:", name, "/2")),
            ins("drop receiver and argument", "4883c410"),
            *E("push rax"),
        ],
        "所属类",
        "实例类型",
        "实例符号",
    )
    proc(
        "生成成员实例队列",
        [
            setv("成员实例序", 1),
            loop(
                gt(cursor, size("成员实例符号")),
                C(
                    "生成成员插入",
                    item("成员实例所属", cursor),
                    item("成员实例实参", cursor),
                    item("成员实例符号", cursor),
                ),
                inc("成员实例序"),
            ),
            setv("游标", a),
        ],
        "值",
    )
    proc(
        "生成成员插入",
        [
            setv("游标", item("插入模板位置", decl)),
            setv("当前类", owner),
            setv("声明函数", name),
            setv("只读自身", 0),
            C("进作用域"),
            setv("占用", 16),
            setv("参数数", 2),
            C("绑定插入参数", "@this", owner, 8),
            C("绑定插入参数", item("插入模板形参", decl), value_type, 16),
            add("只读槽", size(sym)),
            add("内联方法名", name),
            C("函数体", name, "self_ref"),
            C("出作用域"),
            setv("当前类", ""),
        ],
        "所属类",
        "实例类型",
        "实例符号",
    )
    proc(
        "绑定插入参数",
        [
            add(sym, formal),
            add("类型", value_type),
            add("偏移", a),
            add("维数", 0),
            add("列宽", 1),
            add("行数", 1),
            add("引用", 1),
        ],
        "形参名",
        "实例类型",
        "值",
    )
