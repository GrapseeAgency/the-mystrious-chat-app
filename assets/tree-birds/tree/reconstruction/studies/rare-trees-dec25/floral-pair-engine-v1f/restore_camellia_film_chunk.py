"""Restore a single explicitly pinned GitHub-safe Camellia frame archive.
No native execution. Refuses any extra filenames, symlinks or oversize content.
"""
import argparse,hashlib,sys,zipfile,stat
from pathlib import Path
BASE=Path(__file__).resolve().parent;assert hashlib.sha256((BASE/'camellia_film_receipts.py').read_bytes()).hexdigest()=='91dde71e4038cfdc56f1cc96fe49ea6481578cc234a7ef648c681da57877111d';sys.path.insert(0,str(BASE));import camellia_film_receipts as C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chunk',type=int,required=True);p.add_argument('--archive',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args();fs=C.frames_for(a.chunk);n='chunk-%02d'%a.chunk;z=Path(a.archive);out=Path(a.output)
C.need(z.name==n+'.zip' and z.is_file() and not z.is_symlink() and C.fh(z)==a.sha256 and z.stat().st_size<120*1024**2 and out.name==n and out.parent.is_dir() and not out.exists(),'exact archive and fresh restoration path required')
expected={'native-complete.json','render-guard-receipt.json','safe-frame-receipt.json',*{'frame-%04d.png'%f for f in fs}}
with zipfile.ZipFile(z,'r') as ar:
 rows=ar.infolist();C.need(len(rows)==9 and {q.filename for q in rows}==expected and sum(q.file_size for q in rows)<120*1024**2,'unexpected archive file inventory/size')
 C.need(all(q.compress_type==zipfile.ZIP_STORED and stat.S_ISREG(q.external_attr>>16) and 0<q.file_size<96*1024**2 and not q.is_dir() for q in rows) and ar.testzip() is None,'unsafe/invalid archive entry')
 out.mkdir(mode=0o700)
 for q in rows:(out/q.filename).write_bytes(ar.read(q))
fr,gr,fr_sha,gr_sha=C.native_receipts(a.chunk,out/'native-complete.json',out/'render-guard-receipt.json');sr,sr_sha=C.safe_json(out/'safe-frame-receipt.json')
C.need(sr.get('chunk')==a.chunk and sr.get('species')=='camellia-japonica' and sr.get('scene_sha256')==C.SCENE_SHA and sr.get('native_frame_receipt_sha256')==fr_sha and sr.get('native_guard_receipt_sha256')==gr_sha and [f['frame'] for f in sr['frames']]==fs,'restored native frame receipt identity mismatch')
for arow,srow in zip(fr['outputs'],sr['frames']):
 b=(out/arow['file']).read_bytes();C.need(arow['sha256']==srow['original_native_sha256'] and C.h(b)==srow['clean_sha256'] and len(b)==srow['clean_bytes'] and srow.get('decoded_filtered_pixel_stream_identical') is True,'restored safe frame mismatch')
 clean,q=C.png_neutralized(b);C.need(clean==b and q['idat_sha256']==srow['idat_sha256'] and q['filtered_pixel_sha256']==srow['filtered_pixel_sha256'] and q['png_ihdr_sha256']==srow['png_ihdr_sha256'],'restored pixel stream mismatch')
C.need(C.fh(z)==a.sha256,'archive changed during restore');print('VERIFIED_RESTORED_SAFE_FRAME_CHUNK',a.chunk,sr_sha)
