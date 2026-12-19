"""Object-only benchmark for pinned CPP/Common units. Never execute an upstream binary."""

import json
from pathlib import Path
import tempfile
from tests.bench_7zr import SRC, OUT, MANIFEST
from tests.scratch_multi88_test import ROOT, Workspace, inspect_obj, sha, sync_playwright


def measure():
    raw = (SRC / "sources.json").read_bytes()
    if sha(raw) != MANIFEST:
        raise ValueError("source manifest changed")
    meta = json.loads(raw)
    target = OUT / "objects"
    target.mkdir(exist_ok=True, parents=True)
    report = dict(
        commit=meta["commit"], sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), units={}, complete=False
    )

    def save():
        (target / "report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
        )

    save()
    with tempfile.TemporaryDirectory(dir=target) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(td) / "units", [])
        try:
            for name, digest in meta["files"].items():
                b = (SRC / name).read_bytes()
                if sha(b) != digest:
                    raise ValueError("source changed: " + name)
                if name.endswith((".cpp", ".h")):
                    dst = w.files / name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(b)
            for unit in meta["units"]:
                source = "CPP/Common/" + unit
                cmd = "objcompile " + source
                before = set(w.files.glob("*.obj"))
                try:
                    w.build(cmd)
                except AssertionError:
                    if (
                        not w.log
                        or w.log[-1]["command"] != cmd
                        or not w.log[-1]["status"].startswith("失败")
                        or not w.log[-1]["error"]
                    ):
                        raise
                    assert set(w.files.glob("*.obj")) == before
                    diagnostic = w.log[-1]["error"]
                    if "Failed to fetch" in diagnostic:
                        report["transport_error"] = dict(unit=unit, diagnostic=diagnostic)
                        save()
                        raise RuntimeError(f"{unit}: workspace fetch failed: {diagnostic}")
                    if "Token " not in diagnostic:
                        raise
                    row = dict(compiled=False, diagnostic=diagnostic)
                else:
                    (obj,) = set(w.files.glob("*.obj")) - before
                    b = obj.read_bytes()
                    details = inspect_obj(b)
                    row = dict(compiled=True, object=obj.name, details=details)
                    (target / obj.name).write_bytes(b)
                assert not w.exe.exists()
                row["headers"] = w.ev("lab.vars['l已读文件'].value")
                row["source"] = source + ".cpp"
                report["units"][unit] = row
                save()
        finally:
            w.close()
            browser.close()
    report["count"] = sum(int(v["compiled"]) for v in report["units"].values())
    assert sha((ROOT / "ScratchVM.sb3").read_bytes()) == report["sb3"]
    report["complete"] = True
    save()
    print("objects:", report["count"], flush=True)
    return report


if __name__ == "__main__":
    measure()
