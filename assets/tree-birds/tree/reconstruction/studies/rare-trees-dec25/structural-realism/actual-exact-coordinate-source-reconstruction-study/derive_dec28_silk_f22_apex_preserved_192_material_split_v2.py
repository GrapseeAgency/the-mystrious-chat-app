"""Distinct f22 terminal apex source correction. Preserve exact .192 local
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
from derive_dec28_silk_fifth_juvenile_from_original_petiole_v1 import build_fifth
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def contour_coords(v,t,fan):
 C=[]
 for i in range(11):
  j=(i+1)%11;C.append((1-t)*v[11+i]+t*v[22+i]);a,b=(i,j)if fan==0 else(j,i);C.append((1-t)*v[11+a]+t*v[22+b])
 return np.asarray(C)
def build(v,F,fan,cut,priorR):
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
 bud=min(rr,priorR);bl=3*bud;assert 0<bl<.45*L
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
 lo=faces2tris(F[:11],fan);rest=faces2tris(F[122:],fan)
 t=np.concatenate([lo,np.asarray(split,dtype='i4'),np.asarray(upper,dtype='i4'),rest]);changed=np.arange(len(lo),len(lo)+len(split)+len(upper))
 n=np.asarray(pts,dtype='f8');assert np.array_equal(n[:len(v)],v)
 E=np.sort(np.concatenate((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2),np.unique(cnt,return_counts=True)
 return n,t,changed,dict(fan=fan,actual_cut_cross_section_mean_radial_radius_m=rr,actual_original_apex_center_m=c2.tolist(),actual_cut_center_m=cc.tolist(),actual_distal_length_m=L,actual_historical_bud_radius_bound_m=priorR,actual_terminal_bud_radius_m=bud,actual_terminal_bud_length_m=bl,actual_source_old_lower_triangles_retained=int(len(lo)),actual_source_clipped_triangles=len(split),actual_new_upper_triangles=len(upper),actual_original_other_triangles_retained=len(rest),actual_new_vertex_count=len(n)-len(v),actual_source_cut_min_angular_step_rad=minstep,actual_regular_distal_step_rad=float(2*np.pi/22),actual_terminal_cap_center_vertex_exact=True,actual_all_original_vertex_rows_exact=True,actual_distal_original_unused_vertices=int(110))
def main(out):
 p=need(D/'dec28-silk-joint-all13-native-input-v1/joint-all13-native-source-input.npz','aedfb6702b7539fee6c2d83dc662d2946224ca56c1f2f09ac92b70cffcf46be8')
 j=need(D/'dec28-silk-early-green-one-pair-source-input-v1/early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 prior=need(D/'actual-silk-early-apical-bud-source-v1/actual-silk-early-apical-bud-source-receipt.json','3ad10825e72b14d48b8dae2d6f4da242f5aedf33830156122226aa7abfea2660')
 oldneg=need(D/'actual-silk-early-apical-bud-all-halfdate-contacts-v1.json','f9b8a77113bb8a5a83b384e86250ed6ed79fafeef97a577e0cbed44c55f473e2')
 ph=need(D/'DEC28-SILK-FIFTH-ORIGINAL-MATERIAL-PARENT-MOTION-PATH-v2.json','b24b1fbae74cd7dc523239ef92426ec948b10d24579186ea61bf396b63d1fdd9')
 fh=need(D/'DEC28-SILK-FIFTH-JUVENILE-HETEROBLASTY-f22-v1.json','e342618b8f2557f3f462e2aabde10b185920c06ac5f0d6bec2372a5ffcd17020')
 audit=need(D/'DEC28-SILK-JOINT-SEEDLING-ACTUAL-EXPANSION-AND-APEX-v1.json','c5ac0807aec17cd1ad50936706e70f1b9333f955f5e91797cacc47a32f4e70ae')
 Z=np.load(p,allow_pickle=False);J=json.loads(j.read_bytes());S=Z['sample_frames'];f=22.;i=int(np.flatnonzero(S==f)[0]);C=Z['action_frames'];g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m'];v=Z['root_world_positions'][i].astype('f8');F=faces(Z['root_faces_flat'],Z['root_face_offsets']);assert len(F)==4500 and len(v)==4368
 prior_split=need(D/'DEC28-SILK-f22-APEX-PRESERVED-192-MATERIAL-SPLIT-v1.json','96d9b3f0b6414518abdc06f9f2c5bcafa75013407a04b8a904678e78575efd56')
 assert not json.loads(prior_split.read_bytes())['actual_new_source_pass']
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);actors={}
 for k,tag in enumerate(('first','second','third','fourth','fifth')):
  sc=at(C,Z[f'actor_{k:04d}_scale'],f);rot=at(C,Z[f'actor_{k:04d}_rotation'],f);q=float(sc[1]/Z[f'actor_{k:04d}_scale'][:,1].max())
  if k<4:
   # Exact already-qualified world arrays, no recalculation/retiming.
   P=Z[tag+'_world_positions'][i].astype('f8');t=Z[tag+'_triangles'];M=build_epigeal_candidate('first_pinnate',q)if k==0 else build_early_one_pair(q)if k==1 else build_juvenile_later(q,k);assert np.array_equal(np.asarray(M.triangles),t)
  else:
   oldv=Z['legacy_donor_0_positions'];oldf=faces(Z['legacy_donor_0_faces_flat'],Z['legacy_donor_0_face_offsets']);M=build_fifth(q,oldv,oldf,0);local=np.asarray(M.vertices,dtype='f4');assert hd(local)==json.loads(fh.read_bytes())['actual_fifth_source_rigid_seat']['source_candidate_local_pose_sha256'];t=np.asarray(M.triangles,dtype='i4');P=(local.astype('f8')*sc)@Rotation.from_euler('xyz',rot).as_matrix().T+at(C,Z[f'actor_{k:04d}_location'],f);P[:,2]=plane+(P[:,2]-plane)*g
   pp=next(x for x in json.loads(ph.read_bytes())['proposed_keys']if x['frame']==f);delta=np.asarray(pp['pre_growth_parent_translation_xyz_m']);delta[2]*=g;P+=delta
  actors[k]=(P,t,M.groups[0])
 c1=v[11:22].mean(0);c2=v[22:33].mean(0);axis=unit(c2-c1);L=float((c2-c1)@axis);envelope=max(float(np.max((x[0]-c1)@axis))for x in actors.values());sectionR=float(np.max(np.linalg.norm(v[11:22]-c1,axis=1)));margin=sectionR
 # Choose actual earliest safe surface cutoff above the whole existing
 # five-leaf envelope (plus measured proximal stem radius), never below
 # exact .192 source material parameter .304.
 candidates=[]
 for tc in np.arange(.35,.76,.01):
  mingap=min(float(np.min((contour_coords(v,tc,k)-c1)@axis))-envelope for k in (0,1))
  if mingap>margin:candidates.append((float(tc),mingap));break
 assert candidates,(L,envelope,margin);cut,gap=candidates[0]
 # Prior open actual V1 buds f15/30 source measurements; use radius
 # bound only, not replaying forbidden old leaf-contact geometry.
 pr=json.loads(prior.read_bytes());R=float(np.interp(f,[x['frame']for x in pr['rows']],[x['actual_new_bud_base_radius_m']for x in pr['rows']]))
 assert min(x['frame']for x in json.loads(oldneg.read_bytes())['actual_held_rows'])==23.
 rows=[];held=[]
 for fan in (0,1):
  oldt=faces2tris(F,fan);n,t,new,proof=build(v,F,fan,cut,R);tt=n[t]
  # True new host self intersections, remove shared-topology adjacency
  # and duplicate ordered pairs only; unchanged original root never edited.
  count,h=pairs(tt[new],tt,Q);ii=new[h[:,0]];jj=h[:,1];ok=(ii!=jj)&~np.any(t[ii,:,None]==t[jj,None,:],axis=(1,2));a=np.column_stack((ii[ok],jj[ok]));a=np.unique(np.sort(a,axis=1),axis=0);proof.update(actual_changed_self_narrow_pairs=count,actual_changed_nonadjacent_self_intersection_pairs=len(a),actual_self_witness=a[:8].tolist())
  if len(a):held.append([fan,'new host self'])
  # Exact old .192 ray starts from unchanged original material section rings,
  # and goes toward existing exact old proximal petiole segment.
  P,_,_=actors[4];station=.192*12;m=int(station);u=station-m;c=(1-u)*v[(m-1)*11:m*11].mean(0)+u*v[m*11:(m+1)*11].mean(0);dr=unit(P[5:10].mean(0)-P[:5].mean(0));old=hits(v[oldt],c,dr);now=hits(tt,c,dr)
  assert len(old)==len(now) and len(old)%2 and np.max(abs(old-now))<1e-10,(old,now)
  proof.update(actual_old_fifth_source_ray_exits_m=old.tolist(),actual_new_same_fifth_source_ray_exits_m=now.tolist(),actual_max_old_fifth_ray_exit_difference_m=float(np.max(abs(old-now))))
  leaves=[]
  for k,(P,T,pet) in actors.items():
   count,h=pairs(P[T],tt,Q)
   seat=np.all(T[h[:,0]]<10,axis=1)if k==4 else (h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seat];ok=bool(seat.any())and not len(bad)
   leaves.append(dict(actor=k,narrow_pairs=count,actual_finite_petiole_contacts=int(seat.sum()),actual_distal_contacts=len(bad),held=not ok))
   if not ok:held.append([fan,k,'leaf'])
  proof['actual_all_five_source_contacts']=leaves;proof['actual_candidate_vertex_sha256']=hd(n);proof['actual_candidate_triangle_sha256']=hd(t);rows.append(proof)
 data=dict(scope='Distinct f22 actual material apex split V2 regular rounded distal sections and center cap; both source host fan surfaces individually conserved below true envelope cutoff with old .192 ray unchanged. Old root original rows preserved, old obsolete upper faces replaced above actual leaf clearance. Fifth juvenile new source and existing first four exact poses; original source clocks unchanged. Old V1 microbud dimensional bound only, not historical recovery/native or continuous lifecycle.',source_hashes={x.name:sha(x)for x in(p,j,prior,oldneg,ph,fh,audit,prior_split)},actual_frame=f,actual_nominal_highest_station_material_fraction=float(.192*12%1),actual_derived_cut_material_fraction=cut,actual_existing_leaf_envelope_axial_m=envelope,actual_cut_min_above_leaf_envelope_m=gap,actual_measured_margin_root_radius_m=margin,actual_original_active_upper_segment_length_m=L,actual_new_source_pass=not held,actual_held=held,actual_fan_rows=rows)
 assert not out.exists();out.write_text(json.dumps(data,indent=2)+'\n');print(sha(out),held,cut,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
