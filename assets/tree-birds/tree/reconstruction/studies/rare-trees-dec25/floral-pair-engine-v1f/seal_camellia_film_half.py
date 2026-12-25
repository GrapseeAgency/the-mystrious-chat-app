"""Lossless metadata-neutral persistence of one actual native three-frame half.
Only unattempted logical chunks38–59. No synthesized six-frame receipt.
No Blender/no rendering/no generated imagery. Originals are never modified.
"""
import argparse,hashlib,json,sys,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parent
R_SHA='91dde71e4038cfdc56f1cc96fe49ea6481578cc234a7ef648c681da57877111d'
G_SHA='2dc04c9f1ecd085089d8dd6709c414d9a41713f0e9556363d5aedfed1153d548'
S_SHA='121cb851db1fa6c5a9e91ef1f32cc7008a7f52bfb3ab7796ea4c03509ceeb5f0'
def verify_pins():
 assert hashlib.sha256((BASE/'camellia_film_receipts.py').read_bytes()).hexdigest()==R_SHA
 assert hashlib.sha256((BASE/'guard_camellia_film_v1f_split.py').read_bytes()).hexdigest()==G_SHA
 assert hashlib.sha256((BASE/'camellia_film_split_receipts.py').read_bytes()).hexdigest()==S_SHA
verify_pins();sys.path.insert(0,str(BASE));import camellia_film_split_receipts as S
C=S.C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chunk',type=int,required=True);p.add_argument('--half',type=int,choices=[0,1],required=True);p.add_argument('--native',required=True);p.add_argument('--state',required=True);p.add_argument('--output',required=True);p.add_argument('--archive');a=p.parse_args()
native=Path(a.native);state=Path(a.state);out=Path(a.output);name=S.half_name(a.chunk,a.half);fs=S.half_frames(a.chunk,a.half)
C.need(native.name==state.name==out.name==name and out.parent.is_dir() and not out.exists() and native.resolve()!=state.resolve(),'exact separate native/state/safe chunk path required')
C.need(out.resolve() not in native.resolve().parents and out.resolve() not in state.resolve().parents and native.resolve() not in out.resolve().parents and state.resolve() not in out.resolve().parents,'disjoint native/state/clean output required')
fr,gr,fr_sha,gr_sha=S.half_native_receipts(a.chunk,a.half,native/'complete.json',state/'render-guard-receipt.json')
C.need({q.name for q in native.iterdir()}=={'complete.json',*{'frame-%04d.png'%i for i in fs}},'native chunk output inventory mismatch')
out.mkdir(mode=0o700);rows=[]
for row in fr['outputs']:
 q=native/row['file'];C.need(q.is_file() and not q.is_symlink() and q.stat().st_size==row['size_bytes'],'native PNG missing');old=q.read_bytes();C.need(C.h(old)==row['sha256'],'native PNG hash mismatch')
 clean,pixels=C.png_neutralized(old);tar=out/q.name;tar.write_bytes(clean)
 back,proof=C.png_neutralized(tar.read_bytes());C.need(back==clean and not proof['removed_metadata_chunk_types'],'safe PNG readback metadata not clean')
 for k in ['png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes']:C.need(pixels[k]==proof[k],'native and neutralized filtered pixel bytes changed')
 rows.append(dict(frame=row['frame'],file=q.name,original_native_sha256=row['sha256'],original_native_bytes=len(old),clean_sha256=C.h(clean),clean_bytes=len(clean),**pixels,decoded_filtered_pixel_stream_identical=True))
 C.need(C.fh(q)==row['sha256'],'original native PNG altered')
(out/'native-complete.json').write_bytes((native/'complete.json').read_bytes());(out/'render-guard-receipt.json').write_bytes((state/'render-guard-receipt.json').read_bytes())
C.need(C.fh(out/'native-complete.json')==fr_sha and C.fh(out/'render-guard-receipt.json')==gr_sha,'receipt byte copy mismatch')
receipt=dict(species='camellia-japonica',chunk=a.chunk,half=a.half,timeline_frames=C.frames_for(a.chunk),original_film_guard_sha256=S.LEGACY_GUARD_SHA,scene_sha256=C.SCENE_SHA,source_reopen_sha256=C.REOPEN_SHA,accepted_scout_sha256=C.SCOUT_SHA,film_guard_source_sha256=G_SHA,native_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha,frames=rows,scope='Actual original native frame PNG source hashes retained; lossless removal of non-pixel text/EXIF metadata only; every IDAT and decompressed filtered pixel byte unchanged')
r=out/'safe-frame-receipt.json';r.write_text(json.dumps(receipt,indent=2)+'\n');C.safe_json(r)
S.verify_safe_unit(out,a.chunk,a.half)
result=dict(chunk=a.chunk,half=a.half,safe_frame_receipt_sha256=C.fh(r),safe_frame_bytes=sum(v['clean_bytes'] for v in rows),original_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha)
if a.archive:
 archive=Path(a.archive);C.need(archive.name==name+'.zip' and archive.parent.is_dir() and not archive.exists(),'fresh exact shard archive required')
 files=sorted(q.name for q in out.iterdir());C.need(len(files)==6,'safe three-frame half exact files required')
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:
  for n in files:
   zi=zipfile.ZipInfo(n,(1980,1,1,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(out/n).read_bytes())
 with zipfile.ZipFile(archive,'r') as z:
  C.need(z.namelist()==files and z.testzip() is None and all(z.read(n)==(out/n).read_bytes() for n in files),'lossless archive readback mismatch')
 result.update(archive_file=archive.name,archive_sha256=C.fh(archive),archive_bytes=archive.stat().st_size)
verify_pins();print('SEALED_SAFE_NATIVE_FRAME_HALF',json.dumps(result))
