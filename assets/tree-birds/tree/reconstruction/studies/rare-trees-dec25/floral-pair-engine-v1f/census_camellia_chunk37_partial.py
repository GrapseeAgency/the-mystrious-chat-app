"""Read-only failed native job census. No complete receipt and no native launch.
Compute metadata-safe pixel checksums in memory; preserve original PNGs and log.
"""
import argparse,hashlib,json,re,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
if hashlib.sha256((BASE/'camellia_film_receipts.py').read_bytes()).hexdigest()!='91dde71e4038cfdc56f1cc96fe49ea6481578cc234a7ef648c681da57877111d':raise RuntimeError('pixel audit source changed')
sys.path.insert(0,str(BASE));import camellia_film_receipts as C
RAW={445:(442513,'9c54b3e780916a3da7a58bfb47e5b8448f2ec5b39ce475c44207808135314806'),447:(442184,'b554aa0e1ba9ac2fdd592ae7455db2df63734d1afb9a23fbf5de060d57aee900'),449:(442446,'c491326de9d52f4689b6fa2e3bab0db0e96caa1e69026983e67068849120a45f'),451:(442375,'b54c4e8de9acdd40bc9fba977883332047ea8f7e77e10ac4365cfe23af8069f7'),453:(441974,'dc0d8301cfa3ea5ee039674dabee8fbc14c9fcbfa50f8c4f5fd78b3f188bfa1b')}
LOG_SHA='af686492638ece1c08fd9e0a018f8d1cf371d4b55d13eecdc6fb4b68b82395f2'
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--native',required=True);p.add_argument('--state',required=True);p.add_argument('--output',required=True);a=p.parse_args()
native=Path(a.native);state=Path(a.state);out=Path(a.output)
C.need(native.name==state.name=='chunk-37' and native.is_dir() and state.is_dir() and not native.is_symlink() and not state.is_symlink() and native.resolve()!=state.resolve() and out.parent.is_dir() and not out.exists(),'exact failed chunk37 and fresh census path required')
C.need(out.resolve() not in native.resolve().parents and native.resolve() not in out.resolve().parents and out.resolve() not in state.resolve().parents and state.resolve() not in out.resolve().parents,'census must be disjoint from original evidence')
expected={'frame-%04d.png'%f for f in RAW};C.need({q.name for q in native.iterdir()}==expected,'original stopped job partial inventory changed')
log=state/'native-render-private.log';C.need(log.is_file() and not log.is_symlink() and log.stat().st_size==131098 and C.fh(log)==LOG_SHA and not (state/'render-guard-receipt.json').exists(),'failed job private log/absence of guard success changed')
b=log.read_bytes();markers=[json.loads(l.split(b'GUARD_NATIVE_AUTHOR ',1)[1]) for l in b.splitlines() if l.startswith(b'GUARD_NATIVE_AUTHOR ')]
C.need(len(markers)==1 and b.count(b'[bounded middle omitted]')==1 and b'SEALED_NATIVE_FRAMES ' not in b,'failed output markers changed')
prefix=markers[0];C.need(len(set(prefix.get('cpus',[])))==2 and prefix.get('as_bytes')==6*1024**3 and prefix.get('file_bytes')==96*1024**2 and prefix.get('blocked_syscalls')==21 and prefix.get('socket_eperm_proofs')==3,'original effective guard start mismatch')
seen=sorted({int(x) for x in re.findall(rb'Fra:(\d+)',b)});C.need(seen==[445,455],'unexpected retained log frame markers')
rows=[]
for f,(size,sha) in RAW.items():
 q=native/('frame-%04d.png'%f);C.need(q.is_file() and not q.is_symlink() and q.stat().st_size==size and C.fh(q)==sha,'raw partial PNG changed')
 raw=q.read_bytes();clean,pix=C.png_neutralized(raw);back,pix2=C.png_neutralized(clean)
 C.need(back==clean and not pix2['removed_metadata_chunk_types'] and all(pix[k]==pix2[k] for k in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes')),'non-pixel removal changed raster stream')
 rows.append(dict(frame=f,file=q.name,raw_file_sha256=sha,raw_file_bytes=size,metadata_neutral_derivative_sha256=C.h(clean),metadata_neutral_derivative_bytes=len(clean),**pix,crc_and_filtered_pixels_valid=True,eligible_as_guarded_complete_frame=False))
 C.need(C.fh(q)==sha,'original raw partial PNG changed')
C.need(C.fh(log)==LOG_SHA,'original log changed')
rec=dict(species='camellia-japonica',logical_chunk=37,planned_native_source_frames=C.frames_for(37),observed_raw_png_frames=list(RAW),missing_source_frames=[455],verified_guarded_frames=0,prior_scene_sha256=C.SCENE_SHA,prior_guard_source_sha256='e1c83d7a96108cd32ae4441211a6b71ca85ff0d6d6a527c3c6c11c28a2414626',native_binary_sha256=C.NATIVE_SHA,observed_guard_stop='original 420 second render wall cap',private_log_sha256=LOG_SHA,private_log_bytes=len(b),effective_guard_start=prefix,retained_log_frame_markers=seen,private_log_has_bounded_middle_omission=True,completion_marker_present=False,native_complete_receipt_present=False,native_success_guard_receipt_present=False,safe_derivative_bytes_computed_only=True,rows=rows,scope='Five structurally valid actual saved raw PNG files remain as partial evidence from a stopped native process. No certified completed frame receipt, no six-frame chunk, no film eligibility. Original raw files and private log are unchanged; no retry or replacement performed.')
with out.open('x',encoding='utf-8') as fp:fp.write(json.dumps(rec,indent=2)+'\n')
C.safe_json(out);print('PARTIAL_CENSUS_ONLY',out.name,out.stat().st_size,C.fh(out))
