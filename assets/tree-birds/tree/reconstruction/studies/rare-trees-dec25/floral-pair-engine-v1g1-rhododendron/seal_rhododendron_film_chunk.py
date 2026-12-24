"""Lossless metadata-neutral archive of one actual V1g1 native timeline chunk.
Chunk33 contains five newly rendered frames and the exact accepted real f407.
No Blender, no filler, no visual editing or modified master.
"""
import argparse,hashlib,json,sys,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parent
R_SHA='a824f09602a16905cca5fb37acfab62570a46375f9e1875a0396eecbff1529ae'
G_SHA='962148bde1c98ffcb034f37c19647ec38cfe1cff73ad2e34d5ea10d77b1b1e27'
def verify_pins():
 assert hashlib.sha256((BASE/'rhododendron_film_receipts.py').read_bytes()).hexdigest()==R_SHA
 assert hashlib.sha256((BASE/'guard_rhododendron_film_v1g1.py').read_bytes()).hexdigest()==G_SHA
verify_pins();sys.path.insert(0,str(BASE));import rhododendron_film_receipts as C
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chunk',type=int,required=True);p.add_argument('--native',required=True);p.add_argument('--state',required=True);p.add_argument('--output',required=True);p.add_argument('--archive');p.add_argument('--scout-receipt');p.add_argument('--scout-guard-receipt');p.add_argument('--safe-scout-png');p.add_argument('--safe-scout-receipt');a=p.parse_args()
native=Path(a.native);state=Path(a.state);out=Path(a.output);name='chunk-%02d'%a.chunk;timeline=C.frames_for(a.chunk);fs=C.newly_rendered_for(a.chunk);reused=407 if 407 in timeline else None
C.need(native.name==state.name==out.name==name and out.parent.is_dir() and not out.exists() and native.resolve()!=state.resolve(),'exact separate native/state/safe chunk path required')
C.need(out.resolve() not in native.resolve().parents and out.resolve() not in state.resolve().parents and native.resolve() not in out.resolve().parents and state.resolve() not in out.resolve().parents,'disjoint native/state/clean output required')
fr,gr,fr_sha,gr_sha=C.native_receipts(a.chunk,native/'complete.json',state/'render-guard-receipt.json')
C.need({q.name for q in native.iterdir()}=={'complete.json',*{'frame-%04d.png'%i for i in fs}},'new native chunk inventory differs from actual guarded frames')
args=(a.scout_receipt,a.scout_guard_receipt,a.safe_scout_png,a.safe_scout_receipt)
if reused:
 C.need(all(args),'chunk33 requires accepted actual exact f407 receipts and safe original pixels');peak=C.safe_peak_row(*args)
else:C.need(not any(args),'no source reuse outside exact chunk33')
out.mkdir(mode=0o700);rows=[]
for row in fr['outputs']:
 q=native/row['file'];C.need(q.is_file() and not q.is_symlink() and q.stat().st_size==row['size_bytes'],'native PNG missing');old=q.read_bytes();C.need(C.h(old)==row['sha256'],'native PNG hash mismatch')
 clean,pixels=C.png_neutralized(old);tar=out/q.name;tar.write_bytes(clean)
 back,proof=C.png_neutralized(tar.read_bytes());C.need(back==clean and not proof['removed_metadata_chunk_types'],'safe frame metadata readback not clean')
 for k in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes'):C.need(pixels[k]==proof[k],'native vs clean filtered pixel bytes changed')
 rows.append(dict(frame=row['frame'],file=q.name,original_native_sha256=row['sha256'],original_native_bytes=len(old),clean_sha256=C.h(clean),clean_bytes=len(clean),**pixels,decoded_filtered_pixel_stream_identical=True,provenance='new_native_film_render'))
 C.need(C.fh(q)==row['sha256'],'original native PNG altered')
if reused:
 for source,target in ((a.scout_receipt,'accepted-scout-complete.json'),(a.scout_guard_receipt,'accepted-scout-guard-receipt.json'),(a.safe_scout_receipt,'accepted-scout-safe-peak-receipt.json'),(a.safe_scout_png,'frame-0407.png')):(out/target).write_bytes(Path(source).read_bytes())
 rows.append(peak)
rows.sort(key=lambda r:r['frame']);C.need([r['frame'] for r in rows]==timeline,'exact actual timeline shard missing')
(out/'native-complete.json').write_bytes((native/'complete.json').read_bytes());(out/'render-guard-receipt.json').write_bytes((state/'render-guard-receipt.json').read_bytes())
receipt=dict(species='rhododendron-arboreum',chunk=a.chunk,scene_sha256=C.SCENE_SHA,source_reopen_sha256=C.REOPEN_SHA,accepted_scout_sha256=C.SCOUT_SHA,accepted_scout_safe_receipt_sha256=C.SCOUT_SAFE_RECEIPT_SHA,film_guard_source_sha256=G_SHA,native_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha,newly_rendered_frames=fs,reused_native_scout_frame=reused,frames=rows,scope='Actual native frame PNG source hashes retained; non-pixel metadata removed only with exact filtered pixel identity. Chunk33 alone reuses the individually rendered accepted actual f407, not newly rendered or filler.')
r=out/'safe-frame-receipt.json';r.write_text(json.dumps(receipt,indent=2)+'\n');verified,shards=C.safe_chunk(a.chunk,out);C.need(sorted(verified)==timeline,'final safe chunk readback failed')
result=dict(chunk=a.chunk,newly_rendered_frame_count=len(fs),reused_native_scout_frame=reused,safe_frame_receipt_sha256=C.fh(r),safe_frame_bytes=sum(v['clean_bytes'] for v in rows),original_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha)
if a.archive:
 archive=Path(a.archive);C.need(archive.name==name+'.zip' and archive.parent.is_dir() and not archive.exists(),'fresh exact shard archive required')
 files=sorted(q.name for q in out.iterdir());C.need(set(files)==C.safe_files(a.chunk),'safe shard exact files missing')
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:
  for n in files:
   zi=zipfile.ZipInfo(n,(1980,1,1,0,0,0));zi.external_attr=0o100644<<16;z.writestr(zi,(out/n).read_bytes())
 with zipfile.ZipFile(archive,'r') as z:C.need(z.namelist()==files and z.testzip() is None and all(z.read(n)==(out/n).read_bytes() for n in files),'lossless archive readback mismatch')
 result.update(archive_file=archive.name,archive_sha256=C.fh(archive),archive_bytes=archive.stat().st_size)
verify_pins();print('SEALED_SAFE_RHODODENDRON_FRAME_CHUNK',json.dumps(result))
