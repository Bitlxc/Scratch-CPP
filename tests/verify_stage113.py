"""Rebuild the VM, run targeted checks, and reject stale or inconsistent reports."""

import json, subprocess, sys
from tests.scratch_multi88_test import ROOT, sha, inspect_obj
from tests.scratch_format113_test import OUT, OBJ, driver
from tests.scratch_tables113_test import EXPECTED, BAD
from tests.scratch_conversion111_test import driver as parse_cases
from tests.verify_stage112 import main as verify_signed

MODULES = [
    "objects_7zr",
    "scratch_tables113_test",
    "scratch_format113_test",
    "scratch_conversion111_test",
    "scratch_i64_112_test",
    "scratch_byte109_test",
    "scratch_wchar108_test",
    "scratch_multi88_test",
]


def verify():
    h = sha((ROOT / "ScratchVM.sb3").read_bytes())

    def suite(path):
        r = json.loads((ROOT / "out" / path).read_bytes())
        assert r["sb3"] == h and r.get("passed", r.get("complete")), path
        return r

    obj = suite("bench7zr/objects/report.json")

    def check(row, text, digest):
        assert (
            row["passed"]
            and row["sha256"] == digest
            and row["windows"] == 0
            and row["stdout"] == text
        )
        assert row["vm"] == ["exited", 0, text, "", 0, 0]

    fmt = suite("stage113/format.json")
    parse = suite("stage111/conversion.json")
    tab = suite("stage113/report.json")
    for r, unit, oracle, exe, n in [
        (fmt, "IntToString", driver, OUT / "IntToString113.exe", 14),
        (
            parse,
            "StringToInt",
            parse_cases,
            ROOT / "out/stage111/StringToInt111.exe",
            11,
        ),
    ]:
        entry = obj["units"][unit]
        assert entry["compiled"] and r["commit"] == obj["commit"]
        raw = (OBJ / entry["object"]).read_bytes()
        assert inspect_obj(raw) == entry["details"] and sha(raw) == r["object"]
        _, cases, text = oracle()
        assert r["tests"] == cases and len(r["exports"]) == n
        row = r["runs"][-1]
        assert row["command"] == "objlink driver CPP/Common/" + unit
        assert r["image"] == sha(exe.read_bytes())
        check(row, text, r["image"])
    assert fmt["source_free_link"] and tab["source_free_link"]
    assert tab["image"] == sha((OUT / "Tables113.exe").read_bytes())
    check(tab["runs"][2], EXPECTED, tab["image"])
    check(tab["runs"][3], EXPECTED, tab["runs"][3]["sha256"])
    assert len(tab["runs"][4:]) == len(BAD) + 1 and all(
        x["passed"] and x["previous_exe_preserved"] for x in tab["runs"][4:]
    )
    verify_signed()
    reg = {
        path: len(suite(path)["cases"])
        for path in (
            "stage112/acceptance.json",
            "stage109/report.json",
            "stage108/report.json",
            "multi88/report.json",
        )
    }
    summary = dict(
        passed=True,
        sb3=h,
        commit=obj["commit"],
        compiled=obj["count"],
        units={k: v.get("diagnostic", "COFF") for k, v in obj["units"].items()},
        format_exports=len(fmt["exports"]),
        format_cases=len(fmt["tests"]),
        parse_exports=len(parse["exports"]),
        parse_and_condition_cases=len(parse["tests"]),
        format_image=fmt["image"],
        parse_image=parse["image"],
        table_image=tab["image"],
        table_results=len(EXPECTED.splitlines()),
        rejected=tab["rejected"],
        regression_report_rows=reg,
        source_free_link=True,
        windows_exit=0,
        vm_exit=0,
        allocations=0,
        handles=0,
    )
    (OUT / "acceptance.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print(summary, flush=True)
    return summary


if __name__ == "__main__":
    if "--verify-only" not in sys.argv:
        for args in [["build_scratch_vm.py"]] + [["-m", "tests." + m] for m in MODULES]:
            subprocess.run(
                [sys.executable, "-X", "utf8", *args], cwd=ROOT, check=True, timeout=240
            )
    verify()
