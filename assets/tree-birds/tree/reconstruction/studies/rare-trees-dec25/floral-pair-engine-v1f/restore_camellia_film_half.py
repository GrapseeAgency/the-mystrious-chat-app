"""Restore a byte-pinned, actually sealed Camellia half; no native run."""
import argparse,hashlib,sys,zipfile,stat
from pathlib import Path
BASE=Path(__file__).resolve().parent
if hashlib.sha256((BASE/'camellia_film_split_receipts.py').read_bytes()).hexdigest()!='121cb851db1fa6c5a9e91ef1f32cc7008a7f52bfb3ab7796ea4c03509ceeb5f0':raise RuntimeError('split verifier source changed')
sys.path.insert(0,str(BASE));import camellia_film_split_receipts as S
C=S.C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chunk',type=int,required=True);p.add_argument('--half',type=int,choices=[0,1],required=True);p.add_argument('--archive',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args()
fs=S.half_frames(a.chunk,a.half);n=S.half_name(a.chunk,a.half);z=Path(a.archive);out=Path(a.output)
C.need(z.name==n+'.zip' and z.is_file() and not z.is_symlink() and z.stat().st_size<61*1024**2 and C.fh(z)==a.sha256 and out.name==n and out.parent.is_dir() and not out.exists(),'exact SHA-pin and fresh restoration path required')
with zipfile.ZipFile(z,'r') as ar:
 rows=ar.infolist();C.need(len(rows)==6 and {q.filename for q in rows}==S.safe_inventory(fs) and sum(q.file_size for q in rows)<61*1024**2,'unexpected archive inventory or size')
 C.need(all(q.compress_type==zipfile.ZIP_STORED and stat.S_ISREG(q.external_attr>>16) and 0<q.file_size<96*1024**2 and not q.is_dir() for q in rows) and ar.testzip() is None,'unsafe/invalid half archive entry')
 out.mkdir(mode=0o700)
 for q in rows:(out/q.filename).write_bytes(ar.read(q))
_,r=S.verify_safe_unit(out,a.chunk,a.half)
C.need(C.fh(z)==a.sha256,'half archive changed during restore');print('VERIFIED_RESTORED_SAFE_FRAME_HALF',a.chunk,a.half,r['safe_frame_receipt_sha256'])
