"""Distinct source safe early living bud interval after V1 material seat and
old leaf body collisions from f23 onward. Retain actual f1–15 original
defect-free developing tip, smoothly return only the tiny latent tip
through exact additional date keys f17/19/21/22 before actual old leaf0004
nontrivial emergence. No old source actor edits. Real source checks next."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def main(base,out):
 assert not out.exists();out.mkdir()
 prev=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';pr=D/'actual-silk-early-apical-bud-source-v1/actual-silk-early-apical-bud-source-receipt.json';neg=D/'actual-silk-early-apical-bud-all-halfdate-contacts-v1.json';a0=pr.parent/'actual-silk-early-apical-bud-arrays-v1.npz'
 assert sha(prev)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a'and sha(pr)=='3ad10825e72b14d48b8dae2d6f4da242f5aedf33830156122226aa7abfea2660'and sha(neg)=='f9b8a77113bb8a5a83b384e86250ed6ed79fafeef97a577e0cbed44c55f473e2';r=json.loads(pr.read_bytes());n=json.loads(neg.read_bytes());assert sha(a0)==r['actual_candidate_numeric_sha256']
 assert min(x['frame']for x in n['actual_held_rows'])==23.0 and not any(x['reason']=='new apex self contact'for x in n['actual_held_rows'])
 z=np.load(prev);q=np.load(a0);d=z['dates'];V=z['vertices'];W=q['vertices'];assert np.array_equal(d,q['dates'])and np.array_equal(V[:,132:],W[:,132:])
 E=orig.binding(base,'silk');dates=np.unique(np.r_[d,[17.,19.,21.,22.]]).astype('f4');rows=[];outarr=[]
 for f in dates:
  old=E['sample'](d,V,float(f)).astype('f4');new=E['sample'](d,W,float(f)).astype('f4')
  age=1.-float(smooth((float(f)-15.)/7.))
  v=old.copy()
  if age>0.:v[:132]=(old[:132].astype('f8')+(new[:132].astype('f8')-old[:132])*age).astype('f4')
  assert np.array_equal(v[132:],old[132:])and (age>0. or np.array_equal(v,old));outarr.append(v);rows.append(dict(frame=float(f),actual_old_source_geometry_sha256=hd(old),actual_candidate_sha256=hd(v),actual_early_bud_fade_weight=age,actual_changed_tip_vertex_count=int(np.count_nonzero(np.any(v!=old,axis=1)))))
 p=out/'actual-silk-early-apical-bud-seat-safe-arrays-v2.npz';np.savez_compressed(p,dates=dates,vertices=np.asarray(outarr,dtype='f4'),faces_flat=z['faces_flat'],face_offsets=z['face_offsets'])
 j=out/'actual-silk-early-apical-bud-seat-safe-source-receipt-v2.json';j.write_text(json.dumps(dict(scope='Early apical bud separate safe source candidate after real old organ/wood V1 contacts from f23. Exact first seed bud until f15, smooth microtip rejoin old source by f22 before original later juvenile leaf. All basal geometry retained and later actual source keys unchanged, new source contacts/anchor proof held.',actual_original_v1_candidate_source_sha256=sha(pr),actual_original_v1_negative_source_sha256=sha(neg),actual_candidate_numeric_sha256=sha(p),actual_candidate_numeric_bytes=p.stat().st_size,actual_source_key_count=len(dates),actual_new_source_tip_nonzero_through_date=max(x['frame']for x in rows if x['actual_changed_tip_vertex_count']),rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
