"""Validate source-level record layout, opaque types and callback declarations."""
from pathlib import Path
import tempfile,json
from tests.scratch_multi88_test import ROOT,Workspace,sha,sync_playwright
OUT=ROOT/'out/stage104'
HEADER='''#ifndef API_H
#define API_H
extern "C" {
struct Channel_;
struct Channel_;
typedef const struct Channel_ * ReadHandle;
typedef struct Channel_ Channel;
typedef unsigned char Octet;
typedef int Status;
struct Channel_ {
 Octet flag;
 Status (*read)(ReadHandle src, void *buf, size_t *size);
 void (*close)(ReadHandle src);
};
typedef struct { Octet prefix; Channel byValue; ReadHandle peer; } Packet;
Status fetch(ReadHandle src, Octet *dest);
Status fetch(ReadHandle other, Octet *target);
}
int packetSize();
#endif
'''
MAIN='''#include <iostream>
#include "api.h"
int main(){std::cout<<sizeof(ReadHandle)<<":"<<sizeof(Channel)<<":"<<packetSize()<<std::endl;return 0;}
'''
LIB='''#include "api.h"
int packetSize(){return sizeof(Packet);}
'''
BAD=[('struct O; typedef struct O O; int main(){return sizeof(O);}', 'E1044'),
 ('extern "C" {struct O;struct X{struct O value;};}', 'E1044'),
 ('extern "C" {struct A{int x;};struct A{int y;};}', 'E1042'),
 ('extern "C" {struct A{int (*run)(int x);void (*run)(void);};}', 'E1043'),
 ('extern "C" {typedef int Code;Code run(int a);Code run(double a);}', 'E1045'),
 ('extern "C" {struct A{int (*run)(BadType data);};}', 'E1033')]
def main():
 OUT.mkdir(exist_ok=True,parents=True);r=dict(sb3=sha((ROOT/'ScratchVM.sb3').read_bytes()),passed=False,cases=[])
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'build',r['cases'])
  try:
   for name,source in [('api.h',HEADER),('main.cpp',MAIN),('layout.cpp',LIB)]:
    (w.files/name).write_text(source,encoding='utf8');(OUT/name).write_text(source,encoding='utf8')
   w.build('objcompile layout')
   r['fields']=w.ev("[lab.vars['lC字段键'].value,lab.vars['lC字段偏移'].value,lab.vars['lC字段签名'].value]")
   print('fields',r['fields'],flush=True)
   assert r['fields'][1]==[0,8,16,0,8,32] and r['fields'][2][1]=='int(*)(const struct Channel_*,void*,size_t*)'
   image=w.build('coff main layout','8:24:40\n');(OUT/'Layout104.exe').write_bytes(image);r['image']=sha(image)
   for source,code in BAD:
    (w.files/'bad.cpp').write_text(source,encoding='utf8');w.build('objcompile bad',error=code)
   r['passed']=True
  finally:
   (OUT/'layout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8');w.close();b.close()
if __name__=='__main__':main()
