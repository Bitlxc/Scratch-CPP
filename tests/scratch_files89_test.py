from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,json
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def main():
 report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':[]}
 try:
  with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(d)/'io',report['cases'])
   try:
    (w.files/'io.h').write_text('#pragma once\n#include <fstream>\n#include <string>\nstd::fstream load(); int first(std::fstream& stream);\n')
    (w.files/'ops.cpp').write_text('#include "io.h"\n#include <iostream>\nstd::fstream load(){std::fstream x;x.open("rows.txt",std::fstream::in);return x;} int first(std::fstream& stream){std::string line;std::getline(stream,line);std::cout<<line<<std::endl;return line.size();}')
    src='#include "io.h"\n#include <iostream>\nint main(){std::fstream f=load();if(!f.is_open())return 7;int n=first(f);std::string line;std::getline(f,line);std::cout<<line<<std::endl;if(!f.eof())return 9;f.close();std::fstream out;out.open("out.txt",std::fstream::out);out<<line<<std::endl;out.close();out.open("out.txt",std::fstream::app);out<<"tail";return n;}'
    (w.files/'main.cpp').write_text(src)
    payload=b'first\r\nsecond';(w.exe.parent/'rows.txt').write_bytes(payload)
    w.ev('s=>{lab.pendingAssets={"rows.txt":s}}',payload.hex());w.build('coff main ops','first\nsecond\n',5)
    assert (w.exe.parent/'out.txt').read_bytes()==bytes.fromhex(w.ev('lab.files()["out.txt"]'))==b'second\ntail'
    (w.exe.parent/'rows.txt').unlink();w.ev('()=>{lab.pendingAssets={}}');w.build('objlink ops main','',7)
    report['passed']=True
   finally:w.close();browser.close()
 finally:(OUT/'streams.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
