"""Verify separate class template instances and the unchanged 7-Zip benchmark."""

import json, sys, subprocess
from tests.scratch_multi88_test import ROOT, sha, inspect_obj

from tests.verify_stage103 import symbols
from tests.bench_7zr import SRC, MANIFEST


def verify(case, stage):
    OUT, EXPECTED, BAD = case.OUT, case.EXPECTED, case.BAD
    h = sha((ROOT / "ScratchVM.sb3").read_bytes())
    r = json.loads((OUT / "report.json").read_bytes())
    bench = json.loads((ROOT / "out/bench7zr/objects/report.json").read_bytes())
    assert (
        h == r["sb3"] == bench["sb3"]
        and r["passed"]
        and r["source_free_link"]
        and bench["complete"]
    )
    meta = (SRC / "sources.json").read_bytes()
    assert sha(meta) == MANIFEST and json.loads(meta)["commit"] == bench["commit"]
    for name, digest in json.loads(meta)["files"].items():
        assert sha((SRC / name).read_bytes()) == digest, name
    for unit in ["MyVector", "IntToString", "StringToInt"]:
        obj = bench["units"][unit]
        assert (
            obj["compiled"]
            and inspect_obj(
                (ROOT / "out/bench7zr/objects" / obj["object"]).read_bytes()
            )
            == obj["details"]
        )
    unit = bench["units"]["CommandLineParser"]
    assert bench["count"] == sum(u["compiled"] for u in bench["units"].values())
    if unit["compiled"]:
        raw = (ROOT / "out/bench7zr/objects" / unit["object"]).read_bytes()
        assert inspect_obj(raw) == unit["details"]
        parser = "COFF"
    else:
        parser = unit["diagnostic"]
        # A different early failure must not count as reaching the vector typedef.
        assert "CPP/Common/MyVector.h" in unit["headers"]
        lines = (
            (SRC / "CPP/Common/MyVector.h").read_text(encoding="utf-8-sig").splitlines()
        )
        # The scanner visits typedefs near the end before instantiating the body.
        if parser == "CPP/Common/CommandLineParser: Token 6664 「throw」: 需要 { · 行 432 列 55":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[431].strip() == "bool IsPrefixedBy_Ascii_NoCase(const char *s) const throw();", parser
        elif stage < 143 and parser == "CPP/Common/CommandLineParser: Token 6548 「unsigned」: E652 需要标量或同类 const 引用 · 行 418 列 15":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[417].strip() == 'AString Mid(unsigned startIndex, unsigned count) const { return AString(count, _chars + startIndex); }', parser
        elif stage < 142 and parser == "CPP/Common/CommandLineParser: Token 6038 「(」: E571 指针字段需单独声明 · 行 334 列 22":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[333].strip() == 'char *Ptr_non_const() const { return _chars; }', parser
        elif stage < 141 and parser == "CPP/Common/CommandLineParser: Token 6023 「operator」: 不支持的类字段类型 operator · 行 333 列 3":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[332].strip() == 'operator const char *() const { return _chars; }', parser
        elif stage < 140 and parser == "CPP/Common/CommandLineParser: Token 4969 「friend」: 不支持的类字段类型 friend · 行 294 列 3":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[293].strip() == "friend AString operator+(const AString &s, char c) { return AString(s, c); }", parser
        elif stage < 139 and parser == "CPP/Common/CommandLineParser: Token 4827 「_chars」: 需要 ; · 行 270 列 9":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[269].strip() == "char *_chars;", parser
        elif stage < 138 and parser == "CPP/Common/CommandLineParser: Token 4562 「UINT_PTR」: 未声明的变量 UINT_PTR · 行 178 列 34":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[177].strip() == "return (wchar_t)(unsigned)(UINT_PTR)CharUpperW((LPWSTR)(UINT_PTR)(unsigned)c);", parser
        elif stage < 137 and parser == "CPP/Common/CommandLineParser: Token 4157 「=」: 需要 ) · 行 67 列 19":
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[66].strip() == "while ((*dest++ = *src++) != 0);", parser
        elif stage < 136 and parser == "CPP/Common/CommandLineParser: Token 3382 「AString」: 不支持的参数类型 · 行 543 列 37":
            assert lines[542].strip() == "unsigned AddInReserved_Ptr_of_new(T *ptr)", parser
        elif stage < 135 and parser == "CPP/Common/CommandLineParser: Token 3327 「AString」: 不支持的参数类型 · 行 527 列 22":
            assert lines[526].strip() == "unsigned Add(const T& item)", parser
        elif stage < 134 and parser == "CPP/Common/CommandLineParser: Token 3988 「*」: 需要 ) · 行 716 列 45":
            assert lines[715].strip() == "static int CompareObjectItems(void *const *a1, void *const *a2, void * /* param */)", parser
        elif stage < 133 and parser == "CPP/Common/CommandLineParser: Token 3131 「AString」: 需要 int · 行 516 列 9":
            assert lines[515].strip() == "const T& operator[](unsigned index) const { return *((T *)_v[index]); }", parser
        elif stage < 132 and parser == "CPP/Common/CommandLineParser: Token 2855 「CPointerVector」: 不支持的类字段类型 CPointerVector · 行 473 列 3":
            origin = "CPP/Common/MyVector.h"
            assert origin in unit["headers"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[472].strip() == "CPointerVector _v;", parser
        elif stage < 131 and (
            parser
            == "CPP/Common/CommandLineParser: Token 11290 「CObjectVector」: E712 类模板需要标量类型 · 行 946 列 9"
        ):
            origin = "CPP/Common/MyString.h"
            assert origin in unit["headers"] or origin == unit["source"]
            assert (SRC / origin).read_text(encoding="utf-8-sig").splitlines()[945].strip() == "typedef CObjectVector<AString> AStringVector;", parser
        elif stage < 130 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2828 「CRecordVector#cls#int」: E1033 未知别名基础类型 CRecordVector#cls#int · 行 464 列 9"
        ):
            assert lines[463].strip() == "typedef CRecordVector<int> CIntVector;", parser
        elif stage < 129 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2255 「&」: 需要变量名 · 行 363 列 39"
        ):
            assert lines[362].strip() == "unsigned AddToUniqueSorted2(const T &item)", parser
        elif stage < 128 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2354 「*」: 需要变量名 · 行 383 列 28"
        ):
            assert (
                lines[382].strip()
                == "static void SortRefDown(T* p, unsigned k, unsigned size, int (*compare)(const T*, const T*, void *), void *param)"
            ), parser
        elif stage < 127 and (
            parser
            == "CPP/Common/CommandLineParser: Token 1828 「u32」: 需要 int · 行 272 列 9"
        ):
            assert (
                lines[271].strip() == "const T* ConstData()    const { return _items; }"
            ), parser
        elif stage < 126 and (
            parser
            == "CPP/Common/CommandLineParser: Token 1750 「u32」: 需要 int · 行 267 列 9"
        ):
            assert (
                lines[266].strip()
                == "const T& operator[](unsigned index) const { return _items[index]; }"
            ), parser
        elif stage < 125 and (
            parser
            == "CPP/Common/CommandLineParser: Token 768 「u32」: E1243 尚不支持此类指针字段: u32* · 行 15 列 3"
        ):
            assert lines[14].strip() == "T *_items;", parser
        elif stage < 124 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2675 「Compare」: 未知成员操作 · 行 431 列 40"
        ):
            assert "p[(size_t)s + 1].Compare(p[s])" in lines[430], parser
        elif stage < 123 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2668 「size_t」: 未声明的变量 size_t · 行 431 列 26"
        ):
            assert (
                lines[430].strip()
                == "if (s < size && p[(size_t)s + 1].Compare(p[s]) > 0)"
            ), parser
        elif stage < 122 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2429 「+」: 指针偏移需要整数 · 行 391 列 37"
        ):
            assert (
                lines[390].strip()
                == "if (s < size && compare(p + s + 1, p + s, param) > 0)"
            ), parser
        elif stage < 121 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2364 「(」: 需要变量名 · 行 383 列 64"
        ):
            assert (
                lines[382].strip()
                == "static void SortRefDown(T* p, unsigned k, unsigned size, int (*compare)(const T*, const T*, void *), void *param)"
            ), parser
        elif stage < 120 and (
            parser
            == "CPP/Common/CommandLineParser: Token 2351 「SortRefDown」: 需要 int · 行 383 列 15"
        ):
            assert (
                lines[382].strip()
                == "static void SortRefDown(T* p, unsigned k, unsigned size, int (*compare)(const T*, const T*, void *), void *param)"
            ), parser
        elif stage < 119 and (
            parser
            == "CPP/Common/CommandLineParser: Token 1830 「ConstData」: 需要 = · 行 272 列 12"
        ):
            assert (
                lines[271].strip() == "const T* ConstData()    const { return _items; }"
            ), parser
        elif (
            stage < 118
            and "Token 772 「unsigned」: 不支持的类字段类型 unsigned" in parser
        ):
            assert (
                parser.endswith("行 16 列 3") and lines[15].strip() == "unsigned _size;"
            ), parser
        else:
            assert stage < 117 and "「CRecordVector」: E712 " in parser, parser
            allowed = {468: "void *"}
            if stage == 115:
                allowed[465] = "unsigned int"
            assert any(
                parser.endswith(f"行 {line} 列 9")
                and f"CRecordVector<{typ}>" in lines[line - 1]
                for line, typ in allowed.items()
            ), parser
    for name, text in [
        ("box.h", case.HEADER),
        ("main.cpp", case.MAIN),
        ("lib.cpp", case.LIB),
    ]:
        assert (OUT / name).read_text(encoding="utf8") == text
    assert r["image"] != r["reverse"]
    runs = r["runs"]
    assert len(runs) == 5 + len(BAD) and all(x["passed"] for x in runs)
    for i, name in enumerate(["main", "lib"]):
        assert runs[i]["command"] == "objcompile " + name
        raw = (OUT / (name + ".obj")).read_bytes()
        assert 4 in inspect_obj(raw)["relocations"]
        if stage == 143:
            expected = {"fn:AString::AString#count:bytes/3", "fn:AString::AString#count:object/3",
                        "fn:AString::Mid/3", "fn:AString::Left/2"}
            local = [x for x in symbols(raw) if x["name"] in expected]
            assert len(local) == 4 and {x["name"] for x in local} == expected, local
            assert all(x["section"] == 1 and x["storage"] == 3 for x in local)
        if stage == 142:
            local = [x for x in symbols(raw) if "#char142:" in x["name"]]
            expected = {"fn:Window::" + method + "#char142:" + sig + ":" + cv + ("/1" if sig == "none" else "/2")
                        for method, sig, cv in [("Ptr_non_const", "none", "ro"), ("Ptr", "none", "ro"),
                        ("Ptr", "int", "ro"), ("Ptr", "u32", "ro"), ("RightPtr", "u32", "ro"),
                        ("pick", "int", "ro"), ("pick", "u32", "ro"), ("base", "none", "ro"), ("base", "none", "rw")]}
            assert len(local) == 9 and {x["name"] for x in local} == expected, local
            assert all(x["section"] == 1 and x["storage"] == 3 for x in local)
        if stage == 141:
            conv = [x for x in symbols(raw) if x["name"] == "fn:View::operator#cstr/1"]
            assert len(conv) == 1 and conv[0]["section"] == 1 and conv[0]["storage"] == 3
            if name == "main":
                imports = {x["name"] for x in symbols(raw) if x["section"] == 0}
                assert {"fn:readAt$_cstr_int$int/2", "fn:second$_int_cstr$int/2"} <= imports
        if stage == 140:
            local = [x for x in symbols(raw) if x["name"].startswith("fn:#friend+") or "#append:" in x["name"]]
            assert len(local) == 3 and {x["name"] for x in local} == case.LOCAL
            assert all(x["section"] == 1 and x["storage"] == 3 for x in local)
        methods = [s for s in symbols(raw) if "#cls#" in s["name"]]
        assert r["methods"][name] == methods and all(
            s["section"] == 1 and s["storage"] == 3 for s in methods
        )
        assert {s["name"] for s in methods} == case.METHODS[name]
        assert len(methods) == len(case.METHODS[name])
    for i, (args, exe, key) in enumerate(
        [
            ("main lib", f"Template{stage}.exe", "image"),
            ("lib main", f"Reverse{stage}.exe", "reverse"),
        ],
        2,
    ):
        row = runs[i]
        assert row["command"] == "objlink " + args and row["sha256"] == r[key] == sha(
            (OUT / exe).read_bytes()
        )
        assert (
            row["stdout"] == EXPECTED
            and row["windows"] == 0
            and row["vm"] == ["exited", 0, EXPECTED, "", 0, 0]
        )
        assert not any("#cls#" in n for n in row["exports"])
    for row, diag in zip(runs[4:], ["未定义符号"] + [x[1] for x in BAD]):
        assert diag in row["error"] and row["previous_exe_preserved"]
    summary = dict(
        passed=True,
        sb3=h,
        images=[r["image"], r["reverse"]],
        source_free_link=True,
        methods=r["methods"],
        windows_exit=0,
        vm_exit=0,
        allocations=0,
        handles=0,
        stdout=EXPECTED,
        rejected=len(BAD) + 1,
        upstream=bench["commit"],
        objects=bench["count"],
        parser=parser,
    )
    if hasattr(case, "verify_binary"):
        summary["callbacks"] = case.verify_binary()
    (OUT / "acceptance.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print("Verified", summary)


def run(case, stage):
    if "--verify-only" not in sys.argv:
        for args in [
            ["build_scratch_vm.py"],
            ["-m", "tests.objects_7zr"],
            ["-m", case.__name__],
        ]:
            subprocess.run(
                [sys.executable, "-X", "utf8", *args], cwd=ROOT, check=True, timeout=240
            )
    verify(case, stage)
