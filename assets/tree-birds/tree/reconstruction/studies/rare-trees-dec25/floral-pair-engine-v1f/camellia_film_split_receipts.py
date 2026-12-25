"""Independent receipts for exact *unattempted* Camellia V1f film halves.
Legacy guarded chunks remain unchanged. Never promote failed chunk37 to success.
"""
import hashlib,re,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
SOURCE_SHA='91dde71e4038cfdc56f1cc96fe49ea6481578cc234a7ef648c681da57877111d'
LEGACY_GUARD_SHA='e1c83d7a96108cd32ae4441211a6b71ca85ff0d6d6a527c3c6c11c28a2414626'
SPLIT_GUARD_SHA='2dc04c9f1ecd085089d8dd6709c414d9a41713f0e9556363d5aedfed1153d548'
def pin(p,h):
 if hashlib.sha256((BASE/p).read_bytes()).hexdigest()!=h:raise RuntimeError('split source closure changed: '+p)
def pins():
 pin('camellia_film_receipts.py',SOURCE_SHA);pin('guard_camellia_film_v1f.py',LEGACY_GUARD_SHA);pin('guard_camellia_film_v1f_split.py',SPLIT_GUARD_SHA)
pins();sys.path.insert(0,str(BASE));import camellia_film_receipts as C

def half_frames(chunk,half):
 C.need(type(chunk) is int and 38<=chunk<60 and type(half) is int and half in (0,1),'unattempted chunks38–59 only; no chunk37 retry')
 return C.frames_for(chunk)[3*half:3*half+3]
def half_name(chunk,half):
 half_frames(chunk,half);return 'chunk-%02d-%s'%(chunk,'ab'[half])
def half_native_receipts(chunk,half,fr_path,gr_path):
 pins();fs=half_frames(chunk,half);fr,fr_sha=C.safe_json(fr_path);g,g_sha=C.safe_json(gr_path)
 C.need(fr.get('scene_sha256')==C.SCENE_SHA and fr.get('species')=='Camellia japonica L.' and fr.get('camera')=='Main fixed root portrait' and fr.get('width')==360 and fr.get('height')==640 and fr.get('samples')==24,'wrong actual native half source')
 rows=fr.get('outputs');C.need(isinstance(rows,list) and [v['frame'] for v in rows]==fs and all(v['file']=='frame-%04d.png'%v['frame'] and type(v['size_bytes']) is int and 1000<v['size_bytes']<96*1024**2 and re.fullmatch('[0-9a-f]{64}',v['sha256']) for v in rows),'wrong exact half rows')
 proof=g.get('guard_proof',{});r=proof.get('guard',{})
 C.need(g.get('species')=='camellia-japonica' and g.get('mode')=='film_split' and g.get('chunk')==chunk and g.get('half')==half and g.get('timeline_frames')==C.frames_for(chunk) and g.get('original_film_guard_sha256')==LEGACY_GUARD_SHA and g.get('split_guard_source_sha256')==SPLIT_GUARD_SHA and g.get('source_sha256')==C.SCENE_SHA and g.get('reopen_receipt_sha256')==C.REOPEN_SHA and g.get('reopen_guard_receipt_sha256')==C.REOPEN_GUARD_SHA and g.get('accepted_scout_receipt_sha256')==C.SCOUT_SHA and g.get('accepted_scout_guard_sha256')==C.SCOUT_GUARD_SHA and g.get('native_binary_sha256')==C.NATIVE_SHA and g.get('samples')==24 and g.get('frame_receipt_sha256')==fr_sha and g.get('frames')==fs and g.get('bytes')==sum(v['size_bytes'] for v in rows) and g['bytes']<=60*1024**2,'wrong actual native half guard binding')
 C.need(proof.get('rc')==0 and 0<proof.get('seconds',999)<420 and proof.get('peak_rss_kib',9999999)<2800*1024 and proof.get('min_host_kib',0)>=4608*1024 and len(set(r.get('cpus',[])))==2 and r.get('as_bytes')==6*1024**3 and r.get('file_bytes')==96*1024**2 and r.get('blocked_syscalls')==21 and r.get('socket_eperm_proofs')==3,'native half guard out of original approved bounds')
 return fr,g,fr_sha,g_sha

def safe_inventory(fs):return {'native-complete.json','render-guard-receipt.json','safe-frame-receipt.json',*{'frame-%04d.png'%f for f in fs}}
def verify_safe_unit(d,chunk,half=None):
 """Return exact frame evidence from a previously sealed full or half unit."""
 pins();d=Path(d);fs=C.frames_for(chunk) if half is None else half_frames(chunk,half)
 name='chunk-%02d'%chunk if half is None else half_name(chunk,half)
 C.need(d.name==name and d.is_dir() and not d.is_symlink() and {q.name for q in d.iterdir()}==safe_inventory(fs),'wrong safe unit inventory')
 if half is None:
  C.need(0<=chunk<=36,'original successful legacy chunks0–36 only; failed37 excluded')
  fr,g,fr_sha,g_sha=C.native_receipts(chunk,d/'native-complete.json',d/'render-guard-receipt.json');guard_sha=LEGACY_GUARD_SHA
 else:
  fr,g,fr_sha,g_sha=half_native_receipts(chunk,half,d/'native-complete.json',d/'render-guard-receipt.json');guard_sha=SPLIT_GUARD_SHA
 sr,sr_sha=C.safe_json(d/'safe-frame-receipt.json');C.need(sr.get('species')=='camellia-japonica' and sr.get('chunk')==chunk and sr.get('scene_sha256')==C.SCENE_SHA and sr.get('source_reopen_sha256')==C.REOPEN_SHA and sr.get('accepted_scout_sha256')==C.SCOUT_SHA and sr.get('film_guard_source_sha256')==guard_sha and sr.get('native_frame_receipt_sha256')==fr_sha and sr.get('native_guard_receipt_sha256')==g_sha and [v['frame'] for v in sr.get('frames',[])]==fs,'safe frame receipt provenance mismatch')
 if half is not None:C.need(sr.get('half')==half and sr.get('timeline_frames')==C.frames_for(chunk) and sr.get('original_film_guard_sha256')==LEGACY_GUARD_SHA,'safe half identity mismatch')
 frames={}
 for orig,row in zip(fr['outputs'],sr['frames']):
  f=row['frame'];q=d/orig['file'];C.need(f not in frames and row['file']==orig['file'] and row['original_native_sha256']==orig['sha256'] and row['original_native_bytes']==orig['size_bytes'] and row.get('decoded_filtered_pixel_stream_identical') is True,'native/safe frame binding mismatch')
  C.need(q.is_file() and not q.is_symlink() and q.stat().st_size==row['clean_bytes'],'wrong safe PNG size');b=q.read_bytes();C.need(C.h(b)==row['clean_sha256'],'safe PNG SHA mismatch')
  back,proof=C.png_neutralized(b);C.need(back==b and not proof['removed_metadata_chunk_types'],'safe PNG still contains metadata')
  for t in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes'):C.need(proof[t]==row[t],'stored filtered pixel identity mismatch')
  frames[f]=dict(frame=f,native_sha256=orig['sha256'],clean_sha256=row['clean_sha256'],filtered_pixel_sha256=row['filtered_pixel_sha256'],native_bytes=orig['size_bytes'])
 return frames,dict(chunk=chunk,half=half,native_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=g_sha,safe_frame_receipt_sha256=sr_sha,native_bytes=g['bytes'])
