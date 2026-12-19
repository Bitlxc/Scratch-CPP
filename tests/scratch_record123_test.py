from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright
import json, tempfile
from pathlib import Path

OUT = ROOT / "out/stage123"
source = """#include <iostream>
#include <cstddef>
struct Item {
 int value;
 int Compare(int other){return value-other;}
};
int main(){
 Item data[3];
 data[0].value=7; data[1].value=14; data[2].value=36;
 unsigned s=1;
 std::cout<<data[(size_t)s+1].Compare(data[s].value)<<std::endl;
 std::cout<<data[0].Compare(data[(size_t)s+1].value)<<std::endl;
 return 0;
}
"""


def main():
    report = dict(passed=False, sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), runs=[])
    with tempfile.TemporaryDirectory(dir=OUT) as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(tmp) / "record", report["runs"])
        try:
            (OUT / "record.cpp").write_text(source, encoding="utf8")
            (w.files / "record.cpp").write_text(source, encoding="utf8")
            w.build("objcompile record")
            image = w.build("objlink record", "22\n-29\n")
            (OUT / "Record123.exe").write_bytes(image)
            report.update(passed=True, image=sha(image))
        finally:
            (OUT / "record.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            browser.close()


if __name__ == "__main__":
    main()
