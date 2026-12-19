"""Exercise declaration order, shadowing, defaults, and reverse scope exit."""

from tests.scratch_multi88_test import Workspace, ROOT, sha, sync_playwright
from pathlib import Path
import json, tempfile, ctypes

OUT = ROOT / "out/initializers99"
OUT.mkdir(parents=True, exist_ok=True)
program = """#include <iostream>
class Guard {
 public:
 explicit Guard(int id) : next(first+1),first{id*2},active(id),id(id),empty{} {
  std::cout<<first<<":"<<next<<":"<<active<<":"<<empty<<std::endl;
 }
 ~Guard(){std::cout<<"drop "<<id<<std::endl;}
 private:
 int first;
 int next;
 bool active;
 int id;
 int empty=8;
};
int run(int n){Guard a(n);{Guard b(0);if(n==4)return 7;}return 2;}
int main(){int r=run(4);std::cout<<r<<std::endl;int s=run(3);std::cout<<s<<std::endl;return 0;}
"""
expected = "8:9:1:0\n0:1:0:0\ndrop 0\ndrop 4\n7\n6:7:1:0\n0:1:0:0\ndrop 0\ndrop 3\n2\n"


def run():
    ctypes.windll.kernel32.SetErrorMode(3)
    result = {"passed": False, "sb3": sha((ROOT / "ScratchVM.sb3").read_bytes()), "cases": []}
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "build", result["cases"])
        try:
            for base in [OUT, w.files]:
                (base / "main.cpp").write_text(program, encoding="utf8")
            image = w.build("coff main", expected)
            (OUT / "Guard99.exe").write_bytes(image)
            result["image"] = sha(image)
            for init, code in [
                ("y(1)", "E992"),
                ("x(1),x{2}", "E993"),
                ("x 2", "E991"),
                ('x("bad")', "E995"),
            ]:
                (w.files / "bad.cpp").write_text(
                    "class A{public:A():" + init + "{} int x;};int main(){return 0;}", encoding="utf8"
                )
                w.build("coff bad", error=code)
            result["passed"] = True
        finally:
            (OUT / "report.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            b.close()


if __name__ == "__main__":
    run()
