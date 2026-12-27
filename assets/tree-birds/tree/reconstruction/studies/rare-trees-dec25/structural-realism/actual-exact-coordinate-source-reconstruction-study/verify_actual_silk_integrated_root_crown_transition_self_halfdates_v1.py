"""Actual full-life source added trunk transition self contacts only. Roof
graph XY embedding certified continuously by previous exact quadratic
annulus proof; buried underside planar cap and vertical perimeter side
follow same simple outer star. Verify continuous key endpoint vertical
separations and strict all nonadjacent triangle contacts involving changed
trunk coarse/fine bridge and ring1 old-band triangles at selected halfdates.
Original upper unchanged geometry not reauthored; native/optic held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,plan,expected,cont,cs,out,start,end):
 assert not out.exists()and sha(plan)==expected and sha(cont)==cs
 p=json.loads(plan.read_bytes());c=json.loads(cont.read_bytes());assert p['actual_new_topology_all_source_dates_pass']and c['actual_source_plan_sha256']==expected and c['actual_all_source_continuous_xy_annulus_gate_pass']
 zpath=next(plan.parent.glob('*.npz'));assert sha(zpath)==p['actual_source_numeric_archive_sha256'];z=np.load(zpath);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'silk');K=E['K']
 roof=V[:,132:132+132*30,2].astype('f8');under=V[:,132+132*30:,2].astype('f8');upper=V[:,11:132,2].astype('f8')
 gap_under=float(np.min(roof.min(1)-under.max(1)));gap_upper=float(np.min(upper.min(1)-roof.max(1)));assert gap_under>0. and gap_upper>0.
 assert np.array_equal(under,under[:,0:1]+np.zeros_like(under))
 rows=[];held=[]
 for k in range(start,end+1):
  f=1.+.5*k;v=E['sample'](dd,V,f).astype('f8');checks=0;fails=[]
  for fan,ind in enumerate(top):
   A=v[ind];al=A.min(1);ah=A.max(1);ti=np.flatnonzero(np.any(ind<11,axis=1));il=al[ti].min(0);ih=ah[ti].max(0)
   oi=np.flatnonzero(np.all((al<=ih+K['TOL'])&(ah>=il-K['TOL']),axis=1))
   if not len(oi):continue
   ii,jj=np.nonzero(np.all((al[ti,None,:]<=ah[oi][None,:,:]+K['TOL'])&(al[oi][None,:,:]<=ah[ti,None,:]+K['TOL']),axis=2));ix=ti[ii];jx=oi[jj]
   # Exclude only common welded topological vertex and duplicate unordered
   # comparisons when both source triangles are transition triangles.
   shared=np.any(ind[ix,:,None]==ind[jx,None,:],axis=(1,2));duplicate=(np.any(ind[jx]<11,axis=1))&(jx<ix);m=~(shared|duplicate);ix=ix[m];jx=jx[m];checks+=len(ix)
   if not len(ix):continue
   s=K['sat'](A[ix],A[jx])
   for i,j in zip(ix[s],jx[s]):
    d,_,_=closest(A[i],A[j])
    if d<=K['TOL']+1.e-10:fails.append(dict(fan=fan,actual_transition_triangle=int(i),actual_other_triangle=int(j),actual_closest_distance_m=float(d)))
  rows.append(dict(frame=f,actual_transition_nonadjacent_narrow_checks=checks,actual_held=fails));held.extend(dict(frame=f,**x)for x in fails)
 r=dict(scope='Actual integrated root crown transition nonadjacent strict source halfdate self contacts, both source fans. Continuous root roof XY embedding and positive linear vertical separations from old upper and buried underside independently bound. No final native/optic acceptance.',actual_age_source_sha256=expected,actual_source_continuous_xy_receipt_sha256=cs,actual_continuous_linear_old_upper_above_roof_lower_m=gap_upper,actual_continuous_linear_roof_above_buried_under_lower_m=gap_under,actual_halfdate_index_range=[start,end],actual_halfdate_count=len(rows),actual_transition_nonadjacent_narrow_checks=sum(r['actual_transition_nonadjacent_narrow_checks']for r in rows),actual_all_source_transition_halfdate_self_pass=not held,actual_held_contact_rows=held,rows=rows)
 out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ('rows','actual_held_contact_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve(),sys.argv[5],Path(sys.argv[6]).resolve(),int(sys.argv[7]),int(sys.argv[8]))
