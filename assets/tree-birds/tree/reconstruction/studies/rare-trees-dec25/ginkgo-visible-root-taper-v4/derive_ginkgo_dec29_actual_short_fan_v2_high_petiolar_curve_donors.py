"""Physical material bend of original welded short-fan petiole:
exact original root ring, unchanged all three source centerline segment
lengths and cross-section radii, rigid intact species blade/vein relief,
actual shared distal petiole aperture follows the material tangent. No
source clock/weight/leaf size change; local source actor clearance separate.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f8'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and not a.outdir.exists(),'fresh original donor curves')
 canonical=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Welded-Petiole-Canonical-V2-Source.json','98993badcc218bac8908558f60e1c1fb3629692c05e06b037e48b294f9bc3e29');relief=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');a.outdir.mkdir();rows=[]
 for q in relief['actual_material_donor_rows']:
  var=q['actual_source_variant'];
  if var!=2:continue
  t=next(x for x in canonical['actual_source_templates']if x['actual_source_variant']==var);v=np.asarray(q['actual_new_vertices_m']);W=np.asarray(t['actual_joined_vertices_m']);F=np.asarray(q['actual_new_triangles'],np.int32);roles=np.asarray(q['actual_new_roles']);need(np.array_equal(v[:len(W)],W)and dig(v)==q['actual_new_vertex_sha256'],'actual whole original welded and attached-vein donor')
  rings=[t['actual_original_petiolar_root_rows'],*t['actual_original_petiolar_internal_rows'],list(range(len(W)-5,len(W)))];ringidx=np.asarray(rings,np.int32);C=v[ringidx].mean(1);delta=np.diff(C,axis=0);length=np.linalg.norm(delta,axis=1);body=np.setdiff1d(np.arange(len(v)),ringidx.reshape(-1));need(set(t['actual_current_material_aperture_rows'])<=set(body.tolist()),'actual shared petiole-body aperture retained')
  for axis in ('x','z'):
   direction=np.array([1.,0.,0.])if axis=='x'else np.array([0.,0.,1.])
   for ang in (-60.,-45.,45.,60.):
    # Original first segment unchanged; next two progressively curve.
    # Segment arcs form an actual 3-section material approximation, not
    # scaling. The first ring (including true original root) is byte exact.
    R=[Rotation.from_rotvec(direction*math.radians(ang*f)).as_matrix()for f in (0.,.26,.73,1.)]
    M=[Rotation.from_rotvec(direction*math.radians(ang*f)).as_matrix()for f in (0.,.45,.89)]
    P=[C[0]]
    for d0,T in zip(delta,M):P.append(P[-1]+T@d0)
    P=np.asarray(P);out=np.empty_like(v);out[body]=(v[body]-C[-1])@R[-1].T+P[-1];out[ringidx[0]]=v[ringidx[0]]
    for i in (1,2,3):out[ringidx[i]]=(v[ringidx[i]]-C[i])@R[i].T+P[i]
    need(np.array_equal(out[ringidx[0]],v[ringidx[0]]),'actual rooted source cross-section byte exact')
    need(np.max(np.abs(np.linalg.norm(np.diff(P,axis=0),axis=1)-length))<1e-14,'actual unchanged original three source centerline segment lengths')
    radii=np.linalg.norm(v[ringidx]-C[:,None],axis=2);newrad=np.linalg.norm(out[ringidx]-P[:,None],axis=2);need(np.max(np.abs(radii-newrad))<1e-14,'actual unchanged material cross-section radii')
    inv=(out[body]-P[-1])@R[-1]+C[-1];need(np.max(np.abs(inv-v[body]))<1e-14,'actual whole rigid blade and vein relief exact within float64 roundtrip')
    T=out[F];area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);T0=v[F];area0=np.linalg.norm(np.cross(T0[:,1]-T0[:,0],T0[:,2]-T0[:,0]),axis=1);need(np.array_equal(area>1e-11,area0>1e-11) and np.all(area[roles==1]>1e-11),'actual unchanged original strict source area mask and all new physical petiole faces above predicate')
    # Only petiole triangles can change relative shape; all the blade/vein
    # triangles are a single exact rigid body. Compare every changed face
    # against whole donor, exclude truly shared topology only.
    affected=np.flatnonzero(roles==1);valid0=np.flatnonzero(area>1e-11);pair=broad(T[affected],T[valid0],idx(T[valid0]));real=np.column_stack((affected[pair[:,0]],valid0[pair[:,1]]));real=real[real[:,0]!=real[:,1]];real=real[~np.any(F[real[:,0],:,None]==F[real[:,1],None,:],axis=(1,2))];H,_=hit_pairs(T,T,real,faceA=np.arange(len(F)),faceB=np.arange(len(F)))
    name='Ginkgo-Short-Fan-V%d-Petiole-%s-%s.f64le'%(var,axis,str(int(ang)).replace('-','m'));fp=a.outdir/name;np.asarray(out,'<f8').tofile(fp)
    rows.append({'actual_source_variant':var,'actual_axis':axis,'actual_tip_bend_degrees':ang,'actual_original_source_vertex_sha256':dig(v),'actual_original_source_face_sha256':dig(F,'<i4'),'actual_curved_vertex_sha256':dig(out),'actual_curved_source_file':name,'actual_source_body_vertex_count':len(body),'actual_source_root_vertex_ids':rings[0],'actual_source_ring_vertex_ids':rings,'actual_source_segment_lengths_m':length.tolist(),'actual_curved_segment_lengths_m':np.linalg.norm(np.diff(P,axis=0),axis=1).tolist(),'actual_max_radius_change_m':float(np.max(np.abs(radii-newrad))),'actual_max_rigid_body_roundtrip_m':float(np.max(np.abs(inv-v[body]))),'actual_body_terminal_shift_m':(P[-1]-C[-1]).tolist(),'actual_min_changed_petiole_double_area_m2':float(np.min(area[roles==1])),'actual_original_and_current_small_vein_face_count':int(np.sum(area<=1e-11)),'actual_local_changed_nonincident_source_pairs':len(real),'actual_held_strict_nonincident_pairs':sorted(H)})
    print(var,axis,ang,len(H),flush=True)
 result={'schema':'anuxeve.ginkgo.dec29.actual_short_fan_v2_high_petiolar_curve_donors','actual_prior_held_all_face_area_source_sha256':sha(D/'Ginkgo-Dec29-Actual-Short-Fan-Petiolar-Curve-Donors-Held.json'),'actual_source_canonical_sha256':sha(D/'Ginkgo-Dec29-Actual-Short-Fan-Welded-Petiole-Canonical-V2-Source.json'),'actual_source_relief_sha256':sha(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json'),'actual_donor_rows':rows,'actual_held_rows':[r for r in rows if r['actual_held_strict_nonincident_pairs']],'scope':'Distinct flexible higher-angle (45/60deg) source physical welded petiole progressive three-segment material bend, only variant2 actual; original root byte exact, original centerline segment lengths and cross-section radii preserved, entire blade+attached vein relief rigid, unchanged topology, same authored source dimensions. Changed-only strict nonincident local donor contact; actual individual host/peer native/optic/lifecycle separate.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),len(result['actual_held_rows']),flush=True)
if __name__=='__main__':main()
