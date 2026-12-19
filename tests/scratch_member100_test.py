"""Verify typed insertion, stateful chaining, source-free linking and rejection paths."""

from tests.scratch_multi88_test import Workspace, ROOT, sha, sync_playwright, inspect_obj
from pathlib import Path
import json, tempfile, ctypes

OUT = ROOT / "out/member100"
OUT.mkdir(parents=True, exist_ok=True)
header = """#ifndef SINK_H
#define SINK_H
#include <iostream>
class Sink {
 public:
 explicit Sink(int start):count(start){}
 template<class T> Sink & operator<<(T const & value){
  count++;
  std::cout<<count<<":"<<value<<";";
  return *this;
 }
 ~Sink(){std::cout<<"end="<<count<<std::endl;}
 private:int count;
};
int helper();
#endif
"""
main = """#include "sink.h"
int main(){Sink out(0);out<<17<<'Q'<<"test"<<-2<<true;int n=helper();out<<n;return 0;}
"""
lib = """#include "sink.h"
int helper(){Sink other(8);other<<3<<"two";return 19;}
"""
expected = "1:17;2:Q;3:test;4:-2;5:1;9:3;10:two;end=10\n6:19;end=6\n"


def run():
    ctypes.windll.kernel32.SetErrorMode(3)
    result = {"passed": False, "sb3": sha((ROOT / "ScratchVM.sb3").read_bytes()), "cases": []}
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "build", result["cases"])
        try:
            for f, text in [("sink.h", header), ("main.cpp", main), ("lib.cpp", lib)]:
                (w.files / f).write_text(text, encoding="utf8")
                (OUT / f).write_text(text, encoding="utf8")
            image = w.build("coff main lib", expected)
            (OUT / "Sink100.exe").write_bytes(image)
            result["image"] = sha(image)
            result["objects"] = {
                n: inspect_obj((w.files / (n + ".obj")).read_bytes()) for n in ("main", "lib")
            }
            for change, code in [("T & value", "E1003"), ("T const & value", "E1005")]:
                (w.files / "reject.cpp").write_text(
                    header.replace("T const & value", change)
                    + "int main(){Sink out(1);out<<2.5;return 0;}",
                    encoding="utf8",
                )
                w.build("coff reject", error=code)
            # Link in an isolated workspace without C++ sources or the common header.
            link = Workspace(b, Path(td) / "link", result["cases"])
            try:
                for unit in ("main.obj", "lib.obj"):
                    (link.files / unit).write_bytes((w.files / unit).read_bytes())
                assert {p.name for p in link.files.iterdir()} == {"main.obj", "lib.obj"}
                linked = link.build("objlink main lib", expected)
                assert linked == image
                result["source_free_relink"] = sha(linked)
            finally:
                link.close()
            result["passed"] = True
        finally:
            (OUT / "report.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            b.close()


if __name__ == "__main__":
    run()
