"""Build and verify the pinned C++ object, and compare against a source-free link."""

from pathlib import Path
import json, struct, sys, tempfile, subprocess
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright, inspect_obj
from tests.bench_7zr import OUT as BENCH
from tests.scratch_decl103_test import OUT


def symbols(raw):
    start, count = struct.unpack_from("<II", raw, 8)
    table = start + 18 * count
    (length,) = struct.unpack_from("<I", raw, table)
    assert table + length == len(raw)
    names = []
    for i in range(count):
        at = start + 18 * i
        name, value, section, kind, storage, aux = struct.unpack_from("<8sIhHBB", raw, at)
        if not any(name[:4]):
            (offset,) = struct.unpack_from("<I", name, 4)
            assert 4 <= offset < length
            name = raw[table + offset : raw.index(b"\0", table + offset)]
        names.append(
            dict(name=name.rstrip(b"\0").decode(), offset=value, section=section, storage=storage)
        )
    return names


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for command in [
        ["build_scratch_vm.py"],
        ["-m", "tests.objects_7zr"],
        ["-m", "tests.scratch_decl103_test"],
    ]:
        subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, check=True, timeout=210)
    version = sha((ROOT / "ScratchVM.sb3").read_bytes())
    upstream = json.loads((BENCH / "objects/report.json").read_bytes())
    aliases = json.loads((OUT / "aliases.json").read_bytes())
    assert upstream["sb3"] == aliases["sb3"] == version and aliases["passed"] and upstream["complete"]
    assert len(upstream["units"]) == 4 and upstream["units"]["MyVector"]["compiled"]
    entry = upstream["units"]["MyVector"]
    raw = (BENCH / "objects" / entry["object"]).read_bytes()
    assert inspect_obj(raw) == entry["details"]
    syms = symbols(raw)
    print("COFF symbols:", syms, flush=True)
    assert syms and all(
        x["section"] == 1 and x["offset"] < entry["details"]["sections"][".text"] for x in syms
    )
    report = {
        "sb3": version,
        "passed": False,
        "symbols": syms,
        "object": entry,
        "upstream_count": upstream["count"],
        "commit": upstream["commit"],
        "cases": [],
    }
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "driver", report["cases"])
        try:
            (w.files / "driver.cpp").write_text(
                "#include <iostream>\nint main(){std::cout<<42<<std::endl;return 0;}", encoding="utf8"
            )
            w.build("objcompile driver")
            driver = (w.files / "driver.obj").read_bytes()
        finally:
            w.close()
        link = Workspace(b, Path(td) / "only_objects", report["cases"])
        try:
            (link.files / "driver.obj").write_bytes(driver)
            (link.files / entry["object"]).write_bytes(raw)
            assert {f.suffix for f in link.files.iterdir()} == {".obj"}
            image = link.build("objlink driver CPP/Common/MyVector", "42\n")
            (OUT / "ObjectLink103.exe").write_bytes(image)
            (textoff,) = struct.unpack_from("<I", raw, 40)
            code = raw[textoff : textoff + entry["details"]["sections"][".text"]]
            assert code and code in image
            report.update(
                passed=True,
                image=sha(image),
                object_code_bytes=len(code),
                driver_output="42",
                upstream_functions_called=False,
            )
        finally:
            (OUT / "acceptance.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
            link.close()
            b.close()
    print("verified", version, flush=True)


if __name__ == "__main__":
    main()
