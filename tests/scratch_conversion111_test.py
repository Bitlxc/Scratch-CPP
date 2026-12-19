"""Execute the pinned 7-Zip conversion object. Driver has declarations but no conversion bodies."""
from pathlib import Path
import json, tempfile, sys, subprocess, ctypes
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright, inspect_obj
from tests.bench_7zr import SRC, MANIFEST
from tests.verify_stage103 import symbols
OUT=ROOT/'out/stage111'
OBJ=ROOT/'out/bench7zr/objects'

def driver():
    declarations=['#include <iostream>', 'typedef unsigned int UInt32;', 'typedef unsigned long long UInt64;', 'typedef int Int32;']
    calls=[];cases=[]
    def add(fn,ty,wide,s,expected,end):
        ch='wchar_t' if wide else 'char'
        declaration=f'{ty} {fn}(const {ch} *s, const {ch} **end) throw();'
        if declaration not in declarations: declarations.append(declaration)
        prefix='L' if wide else ''
        init='' if wide else '=""'
        calls.append('{const '+ch+' *s='+prefix+'"'+s+'";const '+ch+' *e'+init+';'+ty+' n='+fn+'(s,&e);std::cout<<n<<":"<<(e==s+'+str(end)+')<<std::endl;}')
        cases.append(dict(function=fn,wide=wide,input=s,result=str(expected),end=end))
    for bits in (32,64):
        ty='UInt'+str(bits);fn='ConvertStringTo'+ty;limit=(1<<bits)-1
        for wide in (False,True):
            for s,value,end in [('123!',123,3),(str(limit)+'x',limit,len(str(limit))),(str(limit+1),0,0),('x',0,0),('0000',0,4),('',0,0)]:
                add(fn,ty,wide,s,value,end)
        for base,radix in [('Oct',8),('Hex',16)]:
            fmt='o' if radix==8 else 'x';s=format(limit,fmt)
            add('Convert'+base+'StringTo'+ty,ty,False,s+'z',limit,len(s))
            add('Convert'+base+'StringTo'+ty,ty,False,format(limit+1,fmt),0,0)
    for s,x,end in [('-2147483648x',-2147483648,11),('2147483647',2147483647,10),('-2147483649',0,0),('2147483648',0,0),('-',0,0),('-19!',-19,3)]:
        add('ConvertStringToInt32','Int32',True,s,x,end)
    # Pin both high-only and low-only truth values independently of the library's overflow path.
    for literal,value in [('0x100000000ULL',1),('0ULL',0),('1ULL',1),('0x8000000000000000ULL',1)]:
        calls.append('{UInt64 x='+literal+';if(x){std::cout<<"1:1"<<std::endl;}else{std::cout<<"0:1"<<std::endl;}}')
        cases.append(dict(function='condition',wide=False,input=literal,result=str(value),end=None))
    declarations+=['const char *FindNonHexChar(const char *s) throw();','typedef unsigned char Byte;', 'Byte *ParseHexString(const char *s, Byte *dest) throw();']
    calls.append('{const char *src="0AfZ";const char *p=FindNonHexChar(src);std::cout<<(*p+0)<<":"<<(p==src+3)<<std::endl;}')
    cases.append(dict(function='FindNonHexChar',wide=False,input='0AfZ',result='90',end=3))
    calls.append('{const char *src="aB07x";Byte buf[3];buf[2]=77;Byte *p=ParseHexString(src,buf);std::cout<<(buf[0]*256+buf[1])<<":"<<((p==buf+2)&&(buf[2]==77))<<std::endl;}')
    cases.append(dict(function='ParseHexString',wide=False,input='aB07x',result=str(0xab07),end=2))
    src='\n'.join(declarations+['int main(){']+calls+['return 0;}'])+'\n'
    return src,cases,''.join(r['result']+':1\n' for r in cases)


def run():
    ctypes.windll.kernel32.SetErrorMode(3)
    OUT.mkdir(exist_ok=True,parents=True)
    h=sha((ROOT/'ScratchVM.sb3').read_bytes());up=json.loads((OBJ/'report.json').read_bytes())
    raw=(SRC/'sources.json').read_bytes();assert sha(raw)==MANIFEST
    meta=json.loads(raw);assert meta['commit']==up['commit'] and up['sb3']==h and up['complete']
    for name,digest in meta['files'].items():assert sha((SRC/name).read_bytes())==digest,name
    row=up['units']['StringToInt'];obj=(OBJ/row['object']).read_bytes();assert inspect_obj(obj)==row['details']
    exports=[s['name'] for s in symbols(obj) if s['section']==1 and s['storage']==2]
    src,cases,expected=driver();(OUT/'driver.cpp').write_text(src,encoding='utf8')
    assert all(any(c['function'] in name for name in exports) for c in cases if c['function']!='condition')
    result=dict(sb3=h,passed=False,commit=up['commit'],source=meta['files'][row['source']],object=sha(obj),exports=exports,tests=cases,runs=[])
    def save(): (OUT/'conversion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    save();print('exports',exports,flush=True)
    with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
        w=Workspace(browser,Path(td)/'build',result['runs'])
        try:
            (w.files/'driver.cpp').write_text(src,encoding='utf8');w.build('objcompile driver');driver_obj=(w.files/'driver.obj').read_bytes()
            (OUT/'driver.obj').write_bytes(driver_obj)
        finally:w.close();save()
        w=Workspace(browser,Path(td)/'link',result['runs'])
        try:
            (w.files/'driver.obj').write_bytes(driver_obj)
            (w.files/row['object']).write_bytes(obj)
            assert {p.name for p in w.files.iterdir()}=={'driver.obj',row['object']}
            image=w.build('objlink driver CPP/Common/StringToInt',expected)
            (OUT/'StringToInt111.exe').write_bytes(image);result.update(passed=True,image=sha(image),cases_checked=len(cases))
        finally:
            if w.exe.is_file() and not result['passed']:(OUT/'candidate.exe').write_bytes(w.exe.read_bytes())
            save();w.close();browser.close()
    print('verified',len(cases),h,flush=True)
if __name__=='__main__':run()
