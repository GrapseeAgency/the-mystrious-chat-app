"""Current source-only numerical chain gates, independent exact archive readbacks.
No native, historical master, leaf donor integration or optical claim.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import reconstruct_archived_owner_curves_from_exact_ring_archive_v1 as owner
from preflight_dec28_system_mathutils_full_after_probe_v1 import actual_probe_gate,FULL,sha
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
SEAL=D/'ACTUAL-JAC-SILK-EXACT-NUMERICAL-RECOVERY-AND-MERGE-SEAL-v1.json'
def raw_gate(sp,h):
 assert sp in FULL and len(h)==64
 p=D/f'dec28-system-mathutils-coordinate-full-{sp}-v1';state=D/(p.name+'-state')
 arc=p/'reconstructed-original-coordinate-arrays.npz';rec=p/'coordinate-reconstruction-receipt.json'
 proof=state/'current-system-full-raw-coordinate-compatibility-receipt.json'
 assert sha(proof)==h
 R=json.loads(proof.read_bytes());r=json.loads(rec.read_bytes());a=FULL[sp]
 assert R['actual_all_original_raw_coordinate_archive_exact'] and R['actual_corrected_and_owner_archives_held'] and R['actual_native_or_visual_held'] and R['species']==sp
 assert R['actual_raw_archive_sha256']==a[1] and sha(arc)==a[1] and arc.stat().st_size==R['actual_raw_archive_bytes']==a[2]
 assert R['actual_independent_exact_axis_count']==a[3] and R['actual_independent_exact_source_key_count']==a[4]
 assert R['actual_current_full_receipt_sha256']==sha(rec) and R['actual_current_runtime_observation_sha256']==sha(state/'current-runtime-observation.json') and R['actual_current_guard_log_sha256']==sha(state/'native.log') and int((state/'exit-code.txt').read_text())==0
 _,historical=actual_probe_gate(sp,R['actual_current_probe_compatibility_sha256'])
 assert r['raw_original_coordinate_axis_results']==historical['raw_original_coordinate_axis_results']
 return arc,rec
def corrected_post(sp,h):
 raw_gate(sp,h)
 t=D/f'dec28-system-corrected-ring-source-{sp}-v1';p=t/'corrected-coordinate-reconstruction-candidate.npz';r=t/'corrected-coordinate-reconstruction-receipt.json'
 _,old=source.preflight(ROOT,sp);o=json.loads(r.read_bytes());n=source.PINS[sp]['total_axes']
 assert o['species']==sp and o['all_corrected_axis_bytes_exact'] and o['exact_original_npz_archive_reconstructed'] and not o['original_native_scene_recovered']
 assert o['each_corrected_axis_byte_match_count']==n and o['actual_key_count']==source.PINS[sp]['total_keys']
 assert sha(p)==o['reconstructed_archive_sha256']==source.PINS[sp]['expected_ring_archive']==old['array_archive_sha256'] and p.stat().st_size==old['array_archive_bytes']==o['reconstructed_archive_bytes']
 count=0
 with np.load(p,allow_pickle=False)as z:
  assert len(z.files)==2*n
  for i,x in enumerate(old['axes']):
   a=z[f'axis_{i:04d}_dates'];b=z[f'axis_{i:04d}_rings']
   assert a.dtype==np.dtype('<i4') and b.dtype==np.dtype('<f4') and list(b.shape)==x['shape'] and a.tolist()==x['frames']
   assert source.hd(a)==x['date_bytes_sha256'] and source.hd(b)==x['corrected_coordinate_bytes_sha256']
   count+=len(a)
 assert count==source.PINS[sp]['total_keys']
 dest=t/'dec28-corrected-archive-compatibility-receipt.json';assert not dest.exists()
 result=dict(scope='Actual exact reconstructed corrected numeric archive, independent current full raw source gate. Not native master, owner curves or optical.',species=sp,actual_current_raw_compatibility_sha256=h,actual_new_corrected_receipt_sha256=sha(r),actual_all_corrected_archive_bytes_exact=True,actual_corrected_archive_sha256=sha(p),actual_corrected_archive_bytes=p.stat().st_size,actual_independent_axes=n,actual_independent_keys=count,actual_owner_and_native_held=True)
 dest.write_text(json.dumps(result,indent=2)+'\n');print(sha(dest),dest.stat().st_size)
def corrected_gate(sp,h):
 t=D/f'dec28-system-corrected-ring-source-{sp}-v1';p=t/'corrected-coordinate-reconstruction-candidate.npz';r=t/'corrected-coordinate-reconstruction-receipt.json'
 c=t/'dec28-corrected-archive-compatibility-receipt.json';assert sha(c)==h
 o=json.loads(c.read_bytes());R=json.loads(r.read_bytes())
 assert o['species']==sp and o['actual_all_corrected_archive_bytes_exact'] and o['actual_owner_and_native_held']
 raw_gate(sp,o['actual_current_raw_compatibility_sha256'])
 assert sha(r)==o['actual_new_corrected_receipt_sha256'] and R['exact_original_npz_archive_reconstructed'] and not R['original_native_scene_recovered']
 assert sha(p)==o['actual_corrected_archive_sha256']==source.PINS[sp]['expected_ring_archive']==R['reconstructed_archive_sha256'] and p.stat().st_size==o['actual_corrected_archive_bytes']==R['reconstructed_archive_bytes']
 assert o['actual_independent_axes']==source.PINS[sp]['total_axes'] and o['actual_independent_keys']==source.PINS[sp]['total_keys']
 return p,r
def owner_post(sp,h):
 corrected_gate(sp,h)
 t=D/f'dec28-system-owner-curve-source-{sp}-v1';p=t/'owner-curve-archive-reconstruction-candidate.npz';rec=t/'owner-curve-archive-reconstruction-receipt.json'
 o=json.loads(rec.read_bytes());P=owner.PINS[sp]
 assert o['species']==sp and o['original_owner_transform_archive_exactly_reconstructed'] and not o['original_native_scene_recovered']
 assert sha(p)==o['reconstructed_archive_sha256']==P['owner_archive_sha'] and p.stat().st_size==o['reconstructed_archive_bytes']==P['owner_archive_bytes']
 assert sha(SEAL)=='cbb96a6be61b6d0d9c13615211a841d519d9efcf00b5ea012e01f102918b37c8'
 previous=json.loads(SEAL.read_bytes())['species'][sp]
 assert o['source_integer_seat_proof']==previous['actual_source_integer_seat_proof'] and o['source_halfdate_seat_proof']==previous['actual_source_halfdate_seat_proof']
 assert len(o['reconstructed_owner_rows'])==P['owner_count']
 with np.load(p,allow_pickle=False)as z:
  assert len(z.files)==3*P['owner_count']
  for i in range(7,source.PINS[sp]['total_axes']):
   tag=f'axis_{i:04d}';d=z[tag+'_dates'];g=z[tag+'_uniform_scale'];v=z[tag+'_location']
   assert len(d)==len(g)==len(v) and np.all(np.diff(d)>0)and np.isfinite(g).all() and np.isfinite(v).all()and np.min(g)>=0
 dest=t/'dec28-owner-archive-compatibility-receipt.json';assert not dest.exists()
 result=dict(scope='Actual exact reconstructed source owner transform numeric archive, historical whole archive SHA and same old integer/half-date proof. Not native scene, original leaf actor action or optical acceptance.',species=sp,actual_current_corrected_compatibility_sha256=h,actual_new_owner_receipt_sha256=sha(rec),actual_owner_archive_exact=True,actual_owner_archive_sha256=sha(p),actual_owner_archive_bytes=p.stat().st_size,actual_owner_transform_axes=P['owner_count'],actual_native_and_optical_held=True)
 dest.write_text(json.dumps(result,indent=2)+'\n');print(sha(dest),dest.stat().st_size)
if __name__=='__main__':
 mode,sp,h=sys.argv[1:]
 if mode=='raw_gate':raw_gate(sp,h);print('Actual full original raw compatibility passed.')
 elif mode=='corrected_gate':corrected_gate(sp,h);print('Actual exact corrected numeric compatibility passed.')
 elif mode=='corrected_post':corrected_post(sp,h)
 elif mode=='owner_post':owner_post(sp,h)
 else:raise SystemExit('invalid exact numeric mode')
