"""Generate Scratch integer literal handling for preprocessing directives."""


def install_pp_integer(env, context):
    globals().update({k: v for k, v in env.items() if not k.startswith("_")})
    diag = context["diag"]
    pos = V("预整数位")
    base = V("预进制")
    value = V("预值")
    digit_index = V("预数字值")
    suffix = V("预整数后缀")
    c = char(a, pos)
    digits = "0123456789abcdef"
    # Tokenize the suffix with its digits before macro expansion. A separate L macro
    # must never rewrite the L attached to 201103L.
    proc(
        "预数字记号",
        [
            setv("预数字起点", V("字符位置")),
            setv("单词", ""),
            loop(
                Not(one(char(V("源码"), V("字符位置")), letter + digit)),
                append("单词", char(V("源码"), V("字符位置"))),
                inc("字符位置"),
            ),
            add("Token", V("单词")),
            add("词地址", V("预数字起点")),
            add("词源", V("源码")),
        ],
    )
    proc(
        "预整数",
        [
            setv("预值", 0),
            setv("预整数位", 1),
            setv("预进制", 10),
            setv("预整数后缀", ""),
            If(
                exact(char(a), "0"),
                [
                    *choose(
                        eq(char(a, 2), "x"),
                        [setv("预进制", 16), inc("预整数位", 2)],
                        eq(char(a, 2), "b"),
                        [setv("预进制", 2), inc("预整数位", 2)],
                        [setv("预进制", 8)],
                    )
                ],
            ),
            If(Not(one(c, digits)), diag("E825 整数缺少数字")),
            loop(
                Not(one(c, digits)),
                setv("预数字值", 0),
                loop(Or(eq(digit_index, 16), eq(c, char(digits, plus(digit_index, 1)))), inc("预数字值")),
                If(Not(lt(digit_index, base)), diag("E825 整数进制不匹配")),
                setv("预值", plus(mul(value, base), digit_index)),
                If(gt(value, 9007199254740991), diag("E826 预处理整数超出精确范围")),
                inc("预整数位"),
            ),
            loop(gt(pos, length(a)), append("预整数后缀", c), inc("预整数位")),
            If(
                Or(
                    Not(anyof(suffix, ["", "u", "l", "ul", "lu", "ll", "ull", "llu"])),
                    Or(
                        exact(suffix, "Ll"),
                        Or(
                            exact(suffix, "lL"),
                            Or(
                                And(
                                    eq(length(suffix), 3),
                                    Or(
                                        exact(cat(char(suffix, 1), char(suffix, 2)), "Ll"),
                                        exact(cat(char(suffix, 1), char(suffix, 2)), "lL"),
                                    ),
                                ),
                                And(
                                    eq(length(suffix), 3),
                                    Or(
                                        exact(cat(char(suffix, 2), char(suffix, 3)), "Ll"),
                                        exact(cat(char(suffix, 2), char(suffix, 3)), "lL"),
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
                diag("E825 非法整数后缀"),
            ),
        ],
        "值",
    )

    # Character tokens in #if: both ordinary and L-prefixed ASCII use the same code point.
    escapes = {'n':10,'r':13,'t':9,'0':0,'\\':92,"'":39,'"':34}
    codes = [(chr(i),i) for i in range(32,127)]
    def lookup(ch, pairs):
        return choose(*[b for key,number in pairs for b in (exact(ch,key),[setv('预值',number)])],diag('E830 不支持的条件字符'))
    proc('预字符',[If(eq(length(a),4),lookup(char(a,3),escapes.items()),lookup(char(a,2),codes))],'值')
