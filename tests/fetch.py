from pathlib import Path
import requests,re,concurrent.futures as futures
base='https://turbowarp.org'
root=Path('turbowarp')
def download(p):
 f=root/p.lstrip('/')
 if f.is_file():return f.read_bytes()
 for host in [base,'https://staging.turbowarp.org',base]:
  try:
   r=requests.get(host+p,timeout=25)
   if r.ok and (p=='/editor' or not r.content.startswith(b'<!doctype html>')):
    f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(r.content);print(p,len(r.content),flush=True);return r.content
  except Exception as e: print(str(e)[:100])
 print('failed',p)
if __name__=='__main__':
 html=download('/editor').decode();print(html[:1050]);
 with futures.ThreadPoolExecutor(8) as pool: list(pool.map(download,re.findall(r'(?:src|href)="(/[^"?]+)"',html)))
