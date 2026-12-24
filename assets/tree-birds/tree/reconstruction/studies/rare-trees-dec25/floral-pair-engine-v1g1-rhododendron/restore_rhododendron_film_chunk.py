"""Restore exact saved metadata-safe actual V1g1 timeline shard; no native run."""
import argparse,hashlib,sys,zipfile,stat
from pathlib import Path
BASE=Path(__file__).resolve().parent;assert hashlib.sha256((BASE/'rhododendron_film_receipts.py').read_bytes()).hexdigest()=='a824f09602a16905cca5fb37acfab62570a46375f9e1875a0396eecbff1529ae';sys.path.insert(0,str(BASE));import rhododendron_film_receipts as C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chunk',type=int,required=True);p.add_argument('--archive',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args();timeline=C.frames_for(a.chunk);name='chunk-%02d'%a.chunk;z=Path(a.archive);out=Path(a.output)
C.need(z.name==name+'.zip' and z.is_file() and not z.is_symlink() and C.fh(z)==a.sha256 and z.stat().st_size<120*1024**2 and out.name==name and out.parent.is_dir() and not out.exists(),'exact pinned archive and fresh restoration path required')
expected=C.safe_files(a.chunk)
with zipfile.ZipFile(z,'r') as ar:
 rows=ar.infolist();C.need(len(rows)==len(expected) and {q.filename for q in rows}==expected and sum(q.file_size for q in rows)<120*1024**2,'unexpected archive member inventory/size')
 C.need(all(q.compress_type==zipfile.ZIP_STORED and stat.S_ISREG(q.external_attr>>16) and 0<q.file_size<96*1024**2 and not q.is_dir() for q in rows) and ar.testzip() is None,'unsafe or invalid archive entry')
 out.mkdir(mode=0o700)
 for q in rows:(out/q.filename).write_bytes(ar.read(q))
frames,receipt=C.safe_chunk(a.chunk,out);C.need(sorted(frames)==timeline and C.fh(z)==a.sha256,'restored actual timeline or archive identity mismatch');print('VERIFIED_RESTORED_SAFE_RHODODENDRON_FRAME_CHUNK',a.chunk,receipt['safe_frame_receipt_sha256'])
