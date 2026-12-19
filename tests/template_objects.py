"""Class-template methods in separate COFF objects must stay local in either order."""

from pathlib import Path
import json, tempfile
from tests.scratch_multi88_test import (
    ROOT,
    Workspace,
    sha,
    sync_playwright,
    inspect_obj,
)
from tests.verify_stage103 import symbols


def run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, stage):
    OUT.mkdir(parents=True, exist_ok=True)
    runs = []
    objs = {}
    methods = {}
    report = dict(
        passed=False,
        sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()),
        runs=runs,
        methods=methods,
    )
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        try:
            w = Workspace(browser, Path(td) / "build", runs)
            try:
                for n, src in [("box.h", HEADER), ("main.cpp", MAIN), ("lib.cpp", LIB)]:
                    for folder in [OUT, w.files]:
                        (folder / n).write_text(src, encoding="utf8")
                for n in ["main", "lib"]:
                    w.build("objcompile " + n)
                    raw = (w.files / (n + ".obj")).read_bytes()
                    objs[n] = raw
                    (OUT / (n + ".obj")).write_bytes(raw)
                    methods[n] = [s for s in symbols(raw) if "#cls#" in s["name"]]
                    print(n, methods[n], flush=True)
                    assert 4 in inspect_obj(raw)["relocations"] and len(
                        methods[n]
                    ) == len(METHODS[n])
                    assert all(
                        s["storage"] == 3 and s["section"] == 1 for s in methods[n]
                    )
                for n in methods:
                    assert {x["name"] for x in methods[n]} == METHODS[n]
            finally:
                w.close()
            w = Workspace(browser, Path(td) / "link", runs)
            try:
                for n, raw in objs.items():
                    (w.files / (n + ".obj")).write_bytes(raw)
                assert {p.name for p in w.files.iterdir()} == {"main.obj", "lib.obj"}
                image = w.build("objlink main lib", EXPECTED)
                (OUT / f"Template{stage}.exe").write_bytes(image)
                reverse = w.build("objlink lib main", EXPECTED)
                assert reverse != image
                (OUT / f"Reverse{stage}.exe").write_bytes(reverse)
                w.build("objlink main", error="未定义符号")
                for src, diag in BAD:
                    (w.files / "bad.cpp").write_text(src, encoding="utf8")
                    w.build("objcompile bad", error=diag)
                assert sha((ROOT / "ScratchVM.sb3").read_bytes()) == report["sb3"]
                report.update(
                    passed=True,
                    image=sha(image),
                    reverse=sha(reverse),
                    source_free_link=True,
                    rejected=1 + len(BAD),
                )
            finally:
                w.close()
        finally:
            (OUT / "report.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
            browser.close()
