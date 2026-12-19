"""Verify stored stage 112 evidence matches the current compiler artifact."""
import json
from tests.scratch_multi88_test import ROOT, sha

def main():
 r=json.loads((ROOT/"out/stage112/acceptance.json").read_text(encoding="utf8"))
 assert r["passed"] and r["source_free_link"] and r["cases_checked"]==len(r["cases"])
 assert r["sb3"]==sha((ROOT/"ScratchVM.sb3").read_bytes())
 assert r["image"]==sha((ROOT/"out/stage112/Signed112.exe").read_bytes())
 run=r["runs"][-1]
 assert run["command"]=="objlink main lib" and run["passed"]
 assert run["vm"]==["exited",0,"\n".join(r["expected"])+"\n","",0,0]
 assert run["stdout"]=="\n".join(r["expected"])+"\n" and run["windows"]==0
 print("Stage112 evidence verified",r["cases_checked"],"cases",r["sb3"],flush=True)
if __name__=="__main__":main()
