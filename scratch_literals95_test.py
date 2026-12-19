"""Cross-check C++ adjacent string literal phase-6 concatenation on one native EXE and the pure block VM."""
from scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import json,tempfile,ctypes,subprocess
OUT=ROOT/'out/literals95';OUT.mkdir(exist_ok=True,parents=True)
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 fragments=['""','"a"','"a" "b"','"ab" "cd" "ef"','"x\\n" "y\\t"','"\\101" "BC"','"prefix_" "middle_" "tail"','"quote: \\"" " ok"','"backslash \\\\" " end"','"line1\\n" "line2\\n"','"repeat" "repeat" "repeat"','"01" "23" "45"','"first" /* spacer */ "second"','R"tag(raw "quoted" text\\nslash\\\\end)tag"','R"q(first)q" "+second"']
 longparts=['"'+chr(65+i%26)*96+'"' for i in range(96)];fragments.append(' '.join(longparts))
 expected=['','a','ab','abcdef','x\ny\t','ABC','prefix_middle_tail','quote: " ok','backslash \\ end','line1\nline2\n','repeatrepeatrepeat','012345','firstsecond',r'raw "quoted" text\nslash\\end','first+second',''.join(chr(65+i%26)*96 for i in range(96))]
 extra=[
  ('R"(plain)"','plain'),('R"()" "tail"','tail'),
  ('R"tag(a)"b)Tag"c)tag"','a)"b)Tag"c'),
  ('R"0123456789abcdef(16)0123456789abcdef"','16'),
  ('R"!:(one\ntwo)!:"','one\ntwo'),
  (r'"\1" "23"','\x0123'),(r'"\x41" "BC"','ABC'),
  (r'"\x00004a\x4B!"','JK!'),(r'"\xC3\xA9"','é'),
  (r'"a" R"x(\n)x" "\n"','a\\n\n')]
 for text,value in extra:fragments.append(text);expected.append(value)
 assert len(fragments)==len(expected)==26
 lines=[f'cout << {expr} << endl;' for expr in fragments]
 src='#include <iostream>\n#include <string>\nusing namespace std;\nint main(){\n'+''.join(lines)+'return 0;\n}\n'
 expect=''.join(x+'\n' for x in expected)
 result={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':len(fragments),'source_bytes':len(src.encode()),'expected_sha256':sha(expect.encode()),'passed':False}
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
  try:
   w=Workspace(b,Path(td)/'concat',[])
   try:
    (w.files/'main.cpp').write_text(src,encoding='utf8');image=w.build('coff main',expect);(OUT/'Adjacent.exe').write_bytes(image);native=subprocess.run([str(w.exe)],capture_output=True,timeout=10)
    vm=w.ev("()=>[lab.get('status'),lab.get('exitCode'),lab.get('output'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length]")
    actual=native.stdout.decode('utf8','replace').replace('\r\n','\n');result.update(image=sha(image),windows=native.returncode,native_sha256=sha(actual.encode()),stderr=native.stderr.decode('utf8','replace'),vm=vm,vm_sha256=sha(vm[2].encode()),expected_matches=(actual==expect==vm[2]),passed=native.returncode==0 and not native.stderr and actual==expect==vm[2] and vm==['exited',0,expect,'',0,0])
    result['rejections']=[]
    for text,code in [('R"12345678901234567(x)12345678901234567"','E951'),('R"a b(x)a b"','E952'),(r'R"a\b(x)a\b"','E952'),('R"tag(x)Tag"','E954'),('R"tag(x)"','E954'),(r'"\x" "41"','E955'),(r'"\x100"','E956'),(r'"\400"','E918')]:
     (w.files/'main.cpp').write_text('#include <iostream>\nint main(){std::cout<<'+text+';return 0;}',encoding='utf8')
     w.build('coff main',error=code)
     result['rejections'].append(dict(source=text,error=w.log[-1]['error'],preserved=w.log[-1]['previous_exe_preserved']))
   finally:w.close()
   # Cross-translation-unit use of a string returned from an independently compiled source.
   mw=Workspace(b,Path(td)/'multi',[])
   try:
    header='#ifndef LITERALS95_H\n#define LITERALS95_H\n#include <string>\nstd::string getJoined();\n#endif\n'
    main='#include <iostream>\n#include \"join95.h\"\nint main(){std::cout<<getJoined()<<std::endl;return 0;}\n'
    helper='#include \"join95.h\"\nstd::string getJoined(){return R"t(cross-)t" "\\x75" "nit-string";}\n'
    for name,text in [('join95.h',header),('main.cpp',main),('join95.cpp',helper)]: (mw.files/name).write_text(text,encoding='utf8')
    expected='cross-unit-string\n';cross=mw.build('coff main join95',expected);(OUT/'CrossUnit.exe').write_bytes(cross);p=subprocess.run([str(mw.exe)],capture_output=True,timeout=10)
    vm=mw.ev("()=>[lab.get('status'),lab.get('exitCode'),lab.get('output'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length]")
    native=p.stdout.decode('utf8','replace').replace('\r\n','\n');result['cross_unit']={'image':sha(cross),'windows':p.returncode,'native':native,'stderr':p.stderr.decode('utf8','replace'),'vm':vm,'matched':native==expected==vm[2] and vm==['exited',0,expected,'',0,0]};result['passed']=result['passed'] and result['cross_unit']['matched'] and p.returncode==0 and not p.stderr
   finally:mw.close()
  finally:b.close()
 (OUT/'acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False,indent=2));assert result['passed']
if __name__=='__main__':main()
