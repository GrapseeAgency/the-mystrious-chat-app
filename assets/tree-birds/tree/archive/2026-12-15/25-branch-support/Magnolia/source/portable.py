"""Remove the optional PNG File stamp; leave every encoded pixel unchanged."""
from pathlib import Path
import struct,hashlib,zlib
def strip(p):
 q=p.read_bytes()
 assert q[:8]==b'\x89PNG\r\n\x1a\n'
 pos=8;out=bytearray(q[:8]);removed=0
 while pos<len(q):
  n=struct.unpack_from('>I',q,pos)[0]
  rec=q[pos:pos+12+n];kind=rec[4:8];buf=rec[8:-4]
  assert len(rec)==12+n and zlib.crc32(rec[4:-4])==struct.unpack('>I',rec[-4:])[0]
  if kind in (b'tEXt',b'iTXt',b'zTXt')and buf.split(b'\0',1)[0]==b'File':
   removed+=1
  else:out.extend(rec)
  pos+=len(rec)
 if removed:p.write_bytes(out)
 return removed
if __name__=='__main__':
 r=Path(__file__).resolve().parents[1]/'renders'
 print('Removed filename stamps:',sum(strip(p)for p in sorted(r.glob('*.png'))))
