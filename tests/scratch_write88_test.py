from pathlib import Path
from unittest.mock import patch
import tempfile
from server import write
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'main.exe';p.write_bytes(b'previous');orig=Path.replace;attempt=[]
 def locked(src,dest):
  attempt.append(1)
  assert dest.read_bytes()==b'previous'
  if len(attempt)<3:
   err=PermissionError('in use');err.winerror=5;raise err
  return orig(src,dest)
 with patch.object(Path,'replace',locked):write(p,b'next')
 assert len(attempt)==3 and p.read_bytes()==b'next' and list(p.parent.iterdir())==[p]
 err=PermissionError('still in use');err.winerror=32
 with patch.object(Path,'replace',side_effect=err) as op:
  try:write(p,b'incomplete')
  except PermissionError:pass
  else:raise AssertionError('expected locked output')
  assert op.call_count==6
 assert p.read_bytes()==b'next' and list(p.parent.iterdir())==[p]
 print('atomic replace: transient and persistent lock passed')