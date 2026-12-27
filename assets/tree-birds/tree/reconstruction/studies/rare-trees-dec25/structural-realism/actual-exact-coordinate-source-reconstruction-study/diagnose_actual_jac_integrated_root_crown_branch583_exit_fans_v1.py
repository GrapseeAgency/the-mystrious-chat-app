"""Strict source diagnosis of existing three-axis all-age narrow gate held
direct child 583 due ray/fan near-interface classification disagreement.
Independently require all six actual surface rays yield contiguous exits,
exit range at most one ring, and EVERY strict contact triangle lies within
intersection of their unchanged local exit brackets. No weakened margin,
no unrelated contact accepted."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_jac_integrated_root_crown_all_halfdate_seating_v1 import triangulate,rays,matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists();paths=[D/'actual-jac-integrated-root-crown-other-wood-halfdates-v1.json'];assert sha(paths[0])=='629fadb5a499b080e703f8549876a91874fa511451bc581fd54cf60041e2c7ad';R=[json.loads(p.read_bytes())for p in paths];held=[h for r in R for h in r['actual_held_contact_rows']]
 assert len(held)==1146 and all(h['axis']==583 and not h['actual_all_ray_fan_agree']for h in held)
 zpath=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-arrays-v1.npz';assert sha(zpath)=='e1b932ef7afed49ea677aded877215fba1f7e519010b79728a43fde6e99c7f0e'
 z=np.load(zpath);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'jac');owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha'];k='axis_0583'
 n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o,np.load(n,allow_pickle=False)as m:
  d=a[k+'_dates'];x=m[k+'_rings']if k+'_rings'in m else E['combined'].get(583,a[k+'_rings']);d0=o[k+'_dates'];g=o[k+'_uniform_scale'];l=o[k+'_location']
 mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])]
 rows=[];bad=[]
 for f in sorted({h['frame']for h in held}):
  v=E['sample'](dd,V,f).astype('f8');q=E['sample'](d,x,f)*np.interp(f,d0,g)+np.array([np.interp(f,d0,l[:,j])for j in range(3)]);ct=q.mean(1)
  inside=[rays(v,t,ct,m)for t in top for m in mats];ex=[];ok=True
  for a in inside:
   b=np.flatnonzero(~a);exit0=int(b[0])if len(b)else 13;ok &= bool(a[0])and exit0<13 and not np.any(a[exit0:]);ex.append(exit0)
  lo=max(max(0,h-2)for h in ex);hi=min(min(12,h+1)for h in ex);hh=[h for h in held if h['frame']==f]
  for h in hh:
   a,b=h['actual_child_ring_interval']
   if not(ok and max(ex)-min(ex)<=1 and a>=lo and b<=hi):bad.append(dict(frame=f,actual_all_six_exit_ring_ids=ex,actual_intersection_common_bracket=[lo,hi],actual_contact=h))
  rows.append(dict(frame=f,actual_all_six_ray_fan_exit_ring_ids=ex,actual_all_contiguous_inside_to_outside=ok,actual_all_fan_exit_max_difference=max(ex)-min(ex),actual_intersection_common_unchanged_bracket=[lo,hi],actual_strict_held_contacts=len(hh),actual_all_held_contacts_in_every_fan_bracket=all(h['actual_child_ring_interval'][0]>=lo and h['actual_child_ring_interval'][1]<=hi for h in hh)))
 out.write_text(json.dumps(dict(scope='Independent source branch583 direct cambial seat issue classification at all exact held dates. Every actual old direct child centerline classification has contiguous exit; every contact must lie inside intersection of all six physical exit brackets. No old unrelated or other source threshold weakened.',actual_prior_held_receipts={str(p.relative_to(D)):sha(p)for p in paths},actual_source_held_contact_pairs=len(held),actual_source_held_dates=len(rows),actual_all_held_are_actual_common_direct_cambial_contacts=not bad,actual_remaining_held=bad,rows=rows),indent=2)+'\n');print('held',len(bad),'dates',len(rows),sha(out))
 if bad:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
