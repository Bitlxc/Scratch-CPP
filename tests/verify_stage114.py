"""Check constant expressions, previous constants and pinned upstream objects together."""

import json, sys, subprocess
from tests.scratch_multi88_test import ROOT, sha
from tests.scratch_expr114_test import OUT, CASES, BAD, EXPECTED
from tests.scratch_format113_test import driver


def verify():
    h = sha((ROOT / "ScratchVM.sb3").read_bytes())

    def read(path):
        data = json.loads((ROOT / "out" / path).read_bytes())
        assert data["sb3"] == h and data.get("passed", data.get("complete")), path
        return data

    expr = read("stage114/report.json")
    prev = read("stage110/report.json")
    fmt = read("stage113/format.json")
    bench = read("bench7zr/objects/report.json")
    assert expr["cases"] == [list(x) for x in CASES] and expr["source_free_link"]
    assert expr["image"] == sha((OUT / "Constants114.exe").read_bytes())
    assert [x["command"] for x in expr["runs"][:3]] == [
        "objcompile main",
        "objcompile lib",
        "objlink main lib",
    ]
    assert len(expr["runs"]) == 3 + len(BAD) and all(x["passed"] for x in expr["runs"])
    for row, (_, diagnostic) in zip(expr["runs"][3:], BAD):
        assert row["previous_exe_preserved"] and diagnostic in row["error"]
    _, tests, expected = driver()
    assert fmt["tests"] == tests and fmt["source_free_link"]
    assert fmt["image"] == sha((ROOT / "out/stage113/IntToString113.exe").read_bytes())
    assert fmt["object"] == bench["units"]["IntToString"]["details"]["sha256"]
    for row, digest, text in [
        (expr["runs"][2], expr["image"], EXPECTED),
        (fmt["runs"][-1], fmt["image"], expected),
    ]:
        assert (
            row["passed"]
            and row["sha256"] == digest
            and row["windows"] == 0
            and row["stdout"] == text
        )
        assert row["vm"] == ["exited", 0, text, "", 0, 0]
    assert all(r["passed"] for r in prev["cases"]) and bench["count"] >= 3
    assert all(
        bench["units"][n]["compiled"]
        for n in ["StringToInt", "IntToString", "MyVector"]
    )
    blocker = bench["units"]["CommandLineParser"].get("diagnostic", "COFF")
    assert "Token 746 " not in blocker
    result = dict(
        passed=True,
        sb3=h,
        image=expr["image"],
        values=len(CASES),
        rejected=len(BAD),
        source_free_link=True,
        windows_exit=0,
        vm_exit=0,
        allocations=0,
        handles=0,
        stage110=True,
        format_cases=len(tests),
        commit=bench["commit"],
        objects=bench["count"],
        parser=blocker,
    )
    (OUT / "acceptance.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print(result)


if __name__ == "__main__":
    if "--verify-only" not in sys.argv:
        for cmd in [["build_scratch_vm.py"]] + [
            ["-m", "tests." + name]
            for name in [
                "objects_7zr",
                "scratch_expr114_test",
                "scratch_constants110_test",
                "scratch_format113_test",
            ]
        ]:
            subprocess.run(
                [sys.executable, "-X", "utf8", *cmd], cwd=ROOT, check=True, timeout=240
            )
    verify()
