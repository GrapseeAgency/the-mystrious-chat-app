"""Distinct provisional Jac f15 terminal apex source correction. Preserve exact .151 local
material seat and all five carrier poses by clipping old upper surface above
actual leaf envelope along its own longitudinal material coordinate. Each
original host-fan topology is treated independently, maintaining its exact
triangular surface below cut; no original historical/native claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import D,need,sha,faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import faces2tris,hits,unit,pairs
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import K
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
from derive_dec28_silk_early_one_pair_bipinnate_donor_v4 import build_early_one_pair
from derive_dec28_silk_juvenile_third_fourth_leaf_donor_v3 import build_juvenile_later
from derive_dec28_jac_first_imparipinnate_juvenile_v2 import build_first_jac
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def contour_coords(v,t,fan):
 C=[]
 for i in range(11):
  j=(i+1)%11;C.append((1-t)*v[11+i]+t*v[22+i]);a,b=(i,j)if fan==0 else(j,i);C.append((1-t)*v[11+a]+t*v[22+b])
 return np.asarray(C)
def build(v,F,fan,cut,priorR,prior_aspect):
 # Preserve all original source vertex rows as exact provenance. Old distal
 # rows are orphaned in this candidate and excluded from output face use.
 pts=v.tolist();edges={};split=[]
 def edge(a,b):
  key=tuple(sorted((a,b)))
  if key not in edges:
   lo,hi=key;assert 11<=lo<22 and 22<=hi<33
   edges[key]=len(pts);pts.append(((1-cut)*v[lo]+cut*v[hi]).tolist())
  return edges[key]
 original=faces2tris(F[11:22],fan)
 for tri in original:
  clip=[]
  for a,b in zip(tri,np.roll(tri,-1)):
   ina=a<22;inb=b<22
   if ina:clip.append(int(a))
   if ina!=inb:clip.append(edge(int(a),int(b)))
  assert len(clip)>=3;split.extend((clip[0],clip[i],clip[i+1])for i in range(1,len(clip)-1))
 ring=[]
 for i in range(11):
  j=(i+1)%11;ring.append(edge(11+i,22+i));a,b=(i,j)if fan==0 else(j,i);ring.append(edge(11+a,22+b))
 assert len(set(ring))==len(edges)==22
 C=np.asarray(pts)[ring];assert np.array_equal(C,contour_coords(v,cut,fan))
 c1=v[11:22].mean(0);c2=v[22:33].mean(0);cc=C.mean(0);axis=unit(c2-c1);L=float((c2-cc)@axis);off=C-cc;ax=off@axis;radial=off-ax[:,None]*axis;ri=np.linalg.norm(radial,axis=1);rr=float(np.mean(ri))
 # Clipped old diagonals create near-coincident angular vertices. The
 # V1 tiny distal cap inherited 0.0084rad steps, comparable to strict
 # tolerance at 26um cap. Preserve seam exactly, smoothly redistribute
 # only above it onto measured mean-radius, equal angular sections.
 u=unit(radial[0]);w=unit(np.cross(axis,u));theta=np.unwrap(np.arctan2(radial@w,radial@u));assert np.min(np.diff(theta))>0 and theta[-1]-theta[0]<2*np.pi
 target=np.arange(len(theta))*2*np.pi/len(theta);target+=float(np.mean(theta-target));minstep=float(np.min(np.diff(theta)))
 # Terminal biologically plausible radius bounded by actual cut cambium and
 # historical actual latent-bud source radius. Prior bud aspect length=3r.
 bud=min(rr,priorR);bl=prior_aspect*bud;assert 0<bl<.45*L
 # Preserve original apex center. The taper follows actual longitudinal
 # tangent and transitions into a modest terminal living bud (no extra crown).
 base=1-bl/L;seams=[(base*.25,1.-.07),(base*.55,.86),(base,.72*bud/rr),(base+(1-base)*.24,.94*bud/rr),(base+(1-base)*.46,1.*bud/rr),(base+(1-base)*.70,.82*bud/rr),(base+(1-base)*.88,.48*bud/rr),(1.,.10*bud/rr)]
 upper=[];prev=ring
 for k,(s,rf)in enumerate(seams):
  center=(1-s)*cc+s*c2;aa=max(0.,1-s/(base*.50));blend=min(1.,s/(base*.5));blend=blend*blend*(3-2*blend)
  ang=(1-blend)*theta+blend*target;radii=(1-blend)*ri+blend*rr
  section=(np.cos(ang)[:,None]*u+np.sin(ang)[:,None]*w)*radii[:,None]
  P=center+section*rf+ax[:,None]*axis*aa
  nxt=list(range(len(pts),len(pts)+22));pts.extend(P.tolist())
  for i in range(22):
   j=(i+1)%22;upper.extend(faces2tris([[prev[i],prev[j],nxt[j],nxt[i]]],fan).tolist())
  prev=nxt
 # Explicit rounded terminal cap center at actual original apex center.
 # Avoid long skinny n-gon fan triangles on a tiny living bud.
 tip=len(pts);pts.append(c2.tolist())
 upper.extend((prev[i],prev[(i+1)%22],tip)for i in range(22))
 lo=faces2tris(F[:11],fan);rest=faces2tris(F[133:],fan)
 t=np.concatenate([lo,np.asarray(split,dtype='i4'),np.asarray(upper,dtype='i4'),rest]);changed=np.arange(len(lo),len(lo)+len(split)+len(upper))
 n=np.asarray(pts,dtype='f8');assert np.array_equal(n[:len(v)],v)
 E=np.sort(np.concatenate((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2),np.unique(cnt,return_counts=True)
 return n,t,changed,dict(fan=fan,actual_cut_cross_section_mean_radial_radius_m=rr,actual_original_apex_center_m=c2.tolist(),actual_cut_center_m=cc.tolist(),actual_distal_length_m=L,actual_historical_bud_radius_bound_m=priorR,actual_terminal_bud_radius_m=bud,actual_terminal_bud_length_m=bl,actual_source_old_lower_triangles_retained=int(len(lo)),actual_source_clipped_triangles=len(split),actual_new_upper_triangles=len(upper),actual_original_other_triangles_retained=len(rest),actual_new_vertex_count=len(n)-len(v),actual_source_cut_min_angular_step_rad=minstep,actual_regular_distal_step_rad=float(2*np.pi/22),actual_terminal_cap_center_vertex_exact=True,actual_all_original_vertex_rows_exact=True,actual_distal_original_unused_vertices=int(121))

def main(out):
 sp=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source.npz','f17be1ac18a3af19eb3b663999b3897597ec5738955c068522e739e8797c5d23')
 sr=need(sp.parent/'fresh-jac-four-juvenile-rooted-f15-source-receipt.json','1128245ca83e8b026d61c65195291aad0ff7f41c41f35cf1db13d65fe1b3249e')
 rp=need(D/'DEC28-JAC-f15-FRESH-GROUNDED-ACTUAL-ROOT-AXES-v3.json','996d397c6a543fc00f4c3363b095782355d551c969b0a5d3c05f33a24826bac1')
 p=need(D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849')
 oldbud=need(D/'actual-jac-early-apical-bud-local-delta-source-v1/actual-jac-early-apical-bud-local-delta-source-v1.json','9024037ee7625d062ffd20c78df608b8d45f3ea8c009a4d195cf90d8c9f7e251')
 bio=need(D/'DEC28-JAC-PROVISIONAL-SEEDLING-REFERENCE-AND-CLOCK-CONSTRAINT-v1.json','2e23f9bf0e1838c99f4aeb8e6d559f5c87dc789b2b31b0c3446d197d51539bea')
 S=json.loads(sr.read_bytes());R=json.loads(rp.read_bytes());assert S['actual_all_four_joint_source_pass']and R['actual_new_grounded_source_pass'];Z=np.load(sp,allow_pickle=False);v=Z['root_host_world'].astype('f8');F=faces(Z['root_host_faces_flat'],Z['root_host_face_offsets']);assert len(v)==165 and len(F)==156
 f=15.;g=S['actual_source_f15_growth'];raw=np.load(p,allow_pickle=False);a0=raw['axis_0000_dates'];bb=raw['axis_0000_rings'];idx=int(np.flatnonzero(a0==f)[0]);srcstem=bb[idx].astype('f8');d0=unit(srcstem[2].mean(0)-srcstem[1].mean(0));d0[2]*=g;oldphys=float(np.linalg.norm(d0))
 prior=next(x for x in json.loads(oldbud.read_bytes())['rows']if x['frame']==f);assert prior['actual_active_original_root_tip_ring']==2
 priorR=prior['actual_bud_base_radius_m'];aspect=prior['actual_bud_source_length_m']*oldphys/priorR
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q)
 actors=[];receipts=[x for x in S['actual_source_checks']if 'actual_original_source_actor'in x];assert len(receipts)==4
 for k,row in enumerate(receipts):
  P=Z[f'leaf_{k}_world'].astype('f8');T=Z[f'leaf_{k}_triangles'];pet=(0,0,20,0,36);assert np.all(T[:36]<20);actors.append((P,T,pet,row))
 c1=v[11:22].mean(0);c2=v[22:33].mean(0);axis=unit(c2-c1);L=float((c2-c1)@axis);envelope=max(float(np.max((x[0]-c1)@axis))for x in actors)
 highest=receipts[-1]['actual_original_source_actor']['station']*12;assert int(highest)==1;u0=highest-1
 margin=float((1-u0)*np.max(np.linalg.norm(v[11:22]-c1,axis=1))+u0*np.max(np.linalg.norm(v[22:33]-c2,axis=1)))
 candidates=[]
 for tc in np.arange(.83,.981,.005):
  gap=min(float(np.min((contour_coords(v,tc,k)-c1)@axis))-envelope for k in (0,1))
  if tc>u0 and gap>margin:candidates.append((float(tc),gap));break
 assert candidates,(L,envelope,margin);cut,gap=candidates[0]
 rows=[];held=[];canonical=None
 for fan in (0,1):
  oldt=faces2tris(F,fan);n,t,new,proof=build(v,F,fan,cut,priorR,aspect);idealt=n[t]
  n32=n.astype('f4').astype('f8');tt=n32[t]
  count,h=pairs(tt[new],tt,Q);ii=new[h[:,0]];jj=h[:,1];ok=(ii!=jj)&~np.any(t[ii,:,None]==t[jj,None,:],axis=(1,2));a=np.unique(np.sort(np.column_stack((ii[ok],jj[ok])),axis=1),axis=0);proof.update(actual_changed_self_narrow_pairs=count,actual_changed_nonadjacent_self_intersection_pairs=len(a),actual_self_witness=a[:8].tolist())
  if len(a):held.append([fan,'new host self'])
  leaves=[]
  for k,(P,T,pet,row) in enumerate(actors):
   station=row['actual_original_source_actor']['station']*12;m=int(station);u=station-m;lo=v[m*11:(m+1)*11].mean(0);hi=v[(m+1)*11:(m+2)*11].mean(0);center=(1-u)*lo+u*hi;ax=unit(hi-lo);dr=unit(P[19]-P[18])
   if k==1:dr=unit(dr-ax*(dr@ax))
   old=hits(v[oldt],center,dr);ideal=hits(idealt,center,dr);now=hits(tt,center,dr)
   assert len(old)==len(ideal)==len(now)and len(old)%2
   error0=float(np.max(abs(old-ideal)));error32=float(np.max(abs(old-now)));assert error0<1e-10 and error32<3e-6,(k,error0,error32)
   count,h=pairs(P[T],tt,Q);seat=(h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seat];ok=bool(seat.any())and not len(bad)
   leaves.append(dict(actor=k,narrow_pairs=count,actual_finite_petiole_contacts=int(seat.sum()),actual_distal_contacts=len(bad),actual_source_original_ray_exits_m=old.tolist(),actual_ideal_split_ray_exits_m=ideal.tolist(),actual_float32_split_ray_exits_m=now.tolist(),actual_ideal_exit_error_m=error0,actual_float32_exit_error_m=error32,held=not ok))
   if not ok:held.append([fan,k,'leaf'])
  # New upper geometry must not approach the wholly buried roots or ground.
  gw=Z['ground_basis'].astype('f8')+S['actual_source_ground_pressure']*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),k)for k in (0,1)];rootfan=Q['indices'](3,11,fan)
  for k,gf in enumerate(gt):
   count,h=pairs(tt[new],gw[gf],Q)
   if len(h):held.append([fan,k,'new apex ground'])
  roots=[]
  for k,r in enumerate(Z['six_active_roots_world'],1):
   count,h=pairs(tt[new],r.astype('f8')[rootfan],Q);roots.append(dict(axis=k,actual_new_upper_root_contacts=len(h)))
   if len(h):held.append([fan,k,'new apex root'])
  # Compact only the orphaned old latent vertex rows after verified geometry.
  used=np.unique(t);mapping=np.full(len(n32),-1,dtype='i4');mapping[used]=np.arange(len(used),dtype='i4');compact_v=n32[used].astype('f4');compact_t=mapping[t];assert np.array_equal(compact_v[compact_t],tt.astype('f4'))
  proof.update(actual_all_four_source_contacts=leaves,actual_new_upper_root_contacts=roots,actual_float32_candidate_geometry_sha256=hd(n32.astype('f4')),actual_compacted_vertices=len(compact_v),actual_compacted_triangles=len(compact_t),actual_compacted_vertex_sha256=hd(compact_v),actual_compacted_triangle_sha256=hd(compact_t),actual_original_unused_rows_removed=len(n32)-len(compact_v));rows.append(proof)
  if fan==0:canonical=(compact_v,compact_t,used)
 result=dict(scope='Distinct provisional Jac f15 apex on exact fresh rooted four juvenile source. Both prior host fan surfaces clipped only above actual highest .151 leaf envelope, source material exits exact, float32 candidate strict actual root and all four foliage tested. Actual old Jac f15 prior bud radial bound and physical axis aspect interpreted from original true height map, no Albizia biology substitution. Original active source apex center retained; old latent rows preserved in prior source and excluded from new static closed mesh. No original missing historical scene or native/continuous/lifecycle claim.',source_hashes={x.name:sha(x)for x in(sp,sr,rp,p,oldbud,bio)},actual_frame=f,actual_original_highest_material_fraction=u0,actual_derived_cut_material_fraction=cut,actual_existing_leaf_envelope_axial_m=envelope,actual_cut_min_above_leaf_envelope_m=gap,actual_measured_station_radius_margin_m=margin,actual_prior_jac_bud_physical_axis_aspect=aspect,actual_new_apex_source_pass=not held,actual_held=held,actual_fan_rows=rows)
 assert not out.exists();out.mkdir()
 if not held:
  arr={k:Z[k]for k in Z.files};arr.update(apex_corrected_compact_host_world=canonical[0],apex_corrected_compact_host_triangles=canonical[1],apex_corrected_compact_source_row_map=canonical[2]);arc=out/'fresh-jac-f15-four-juvenile-apex-source.npz';np.savez_compressed(arc,**arr);result.update(actual_source_array_sha256=sha(arc),actual_source_array_bytes=arc.stat().st_size,actual_source_array_members={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arr.items()})
 rec=out/'fresh-jac-f15-four-juvenile-apex-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,cut,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
