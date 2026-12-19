from tests.workflow import ROOT,Server,Thread,sync_playwright,open_editor,run
from PIL import Image,ImageDraw
from pathlib import Path
import base64,tempfile,os,io,json,hashlib,subprocess,shutil,struct
OUT=ROOT/'out/bmp44'
SOURCE=ROOT/'examples/bmp44'

def source_image(w,h):
    im=Image.new('RGB',(w,h))
    im.putdata([((x*11+y*7)%256,(x*3+y*17)%256,(x*23+y*19)%256) for y in range(h) for x in range(w)])
    if w==127:
        d=ImageDraw.Draw(im)
        for y in range(h):d.line((0,y,w,y),fill=(50+y,120+y,205+y//2))
        d.ellipse((77,9,106,38),fill='#ffdb75')
        d.polygon([(0,70),(35,18),(77,70)],fill='#355283');d.polygon([(18,43),(35,18),(50,37),(36,34),(30,39)],fill='#f3fdff')
        d.polygon([(28,71),(75,37),(91,46),(127,28),(127,84),(0,84)],fill='#278785')
        d.polygon([(0,55),(35,64),(70,61),(127,47),(127,84),(0,84)],fill='#99d590')
        d.polygon([(0,83),(38,68),(87,58),(56,71),(43,83)],fill='#ffedbb')
    return im

def bmp(im,top=False):
    stream=io.BytesIO();im.save(stream,format='BMP');buf=bytearray(stream.getvalue())
    if top:
        struct.pack_into('<i',buf,22,-im.height);stride=(im.width*3+3)//4*4
        buf[54:]=b''.join(buf[p:p+stride] for p in range(len(buf)-stride,53,-stride))
    return bytes(buf)

def verify(page,exe,report):
    cases=[]
    for w,h in [(1,1),(2,7),(3,2),(4,5),(127,83),(256,256)]:
        im=source_image(w,h);cases.append((f'{w}x{h}',bmp(im),0,im))
        if w==127:cases.append(('top_down',bmp(im,True),0,im))
    valid=bmp(source_image(5,3))
    cases.extend([('missing',None,1,None),('short',valid[:25],2,None),('wrong_magic',b'ZZ'+valid[2:],2,None),('truncated',valid[:-1],4,None),('oversize',bmp(source_image(257,1)),3,None),('compressed',valid[:30]+b'\1'+valid[31:],2,None),('wrong_depth',valid[:28]+b' '+valid[29:],2,None)])
    script='''([hex,data])=>{
        const cpu=new BlockCPU(hex);
        if(data!==null)cpu.assets.set('input.bmp',Uint8Array.from(atob(data),c=>c.charCodeAt(0)));
        do{cpu.run(100000)}while(cpu.status==='running'&&cpu.steps<250000000);
        if(cpu.status!=='exited'||cpu.handles.size||cpu.allocs.size)throw Error(cpu.status+': '+cpu.error+' steps='+cpu.steps+' live='+cpu.allocs.size);
        const images={};for(const [name,b] of cpu.bmpOutputs){let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));images[name]=btoa(s)}
        return [cpu.exit,cpu.output,images,cpu.steps];
    }'''
    report['cases']={};pixels=0
    for key,data,rc,im in cases:
        folder=exe.parent/key;folder.mkdir()
        if data is not None:(folder/'input.bmp').write_bytes(data)
        p=subprocess.run([str(exe)],cwd=folder,capture_output=True,timeout=8)
        assert p.returncode==rc,(key,p.returncode,p.stdout)
        exitcode,output,images,steps=page.evaluate(script,[exe.read_bytes().hex(),base64.b64encode(data).decode() if data is not None else None])
        assert exitcode==rc and output==p.stdout.decode().replace('\r\n','\n'),(key,exitcode,output)
        expected={} if rc else {'gray.bmp':im.convert('L').convert('RGB'),'rotate.bmp':im.transpose(Image.Transpose.ROTATE_270),'zoom.bmp':im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)}
        assert set(images)==set(expected)=={f.name for f in folder.glob('*.bmp') if f.name!='input.bmp'}
        hashes={}
        for name,ref in expected.items():
            raw=(folder/name).read_bytes();assert raw==base64.b64decode(images[name]),(key,name,'VM bytes')
            with Image.open(io.BytesIO(raw)) as got:
                assert got.size==ref.size and got.convert('RGB').tobytes()==ref.tobytes(),(key,name,'pixels')
                pixels+=got.width*got.height
            hashes[name]=hashlib.sha256(raw).hexdigest()
        if key=='127x83':
            demo=OUT/'sample';demo.mkdir(exist_ok=True)
            sheet=Image.new('RGB',(642,188),'#eef3fa');draw=ImageDraw.Draw(sheet)
            for i,name in enumerate(['input.bmp','gray.bmp','rotate.bmp','zoom.bmp']):
                shutil.copyfile(folder/name,demo/name)
                with Image.open(folder/name) as pic:
                    x=[10,147,284,377][i];draw.text((x,3),name,fill='#183654');sheet.paste(pic,(x,20+(166-pic.height)//2))
            sheet.save(OUT/'preview.png')
        report['cases'][key]=dict(exit=rc,vm_steps=steps,images=hashes);print('PASS',key,rc,steps,flush=True)
    report.update(pixels=pixels,vm_live_after_exit=0);print('pixels',pixels)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    report={}
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        base=Path(tmp);(base/'files').mkdir();(base/'out').mkdir()
        server=Server(base,0);Thread(target=server.serve_forever,daemon=True).start()
        edge=Path(os.getenv('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe'
        browser=pw.chromium.launch(executable_path=str(edge)) if edge.is_file() else pw.chromium.launch()
        try:
            page=open_editor(browser,server);page.evaluate('vm.setCompilerOptions({enabled:true})')
            exe=base/'out/main.exe';src=base/'files/main.cpp'
            shutil.copyfile(SOURCE/'main.cpp',src)
            try:report=run(page,base,'bmp44',None,None,None)
            finally:
                state=json.loads((base/'out/trace.json').read_text(encoding='utf8'));j=state['游标'];print(state['状态'],state['Token'][max(0,j-6):j+6],flush=True)
            verify(page,exe,report)
            for path,name in [(exe,'PixelMill.exe'),(base/'out/trace.json','trace.json'),(base/'files/main.s','bmp.s')]:shutil.copyfile(path,OUT/name)
            assert hashlib.sha256((OUT/'PixelMill.exe').read_bytes()).hexdigest()==report['sha256']
            (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print(report['bytes'],report['code'])
        finally:browser.close();server.shutdown()
if __name__=='__main__':main()
