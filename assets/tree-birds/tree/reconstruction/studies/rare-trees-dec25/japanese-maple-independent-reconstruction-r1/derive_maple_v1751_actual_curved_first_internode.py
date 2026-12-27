"""Physically refine the actual long first exposed Acer internode, preserving
literal original endpoint ring IDs and exact first opposed leaf attachment.
A small lateral bend from real lower source tangent, not a camera direction.
Temporary early physical ring subdivisions replace 16 ruled original quads
in the visible welded wood; shared endpoints and mature original exact."""
import argparse,json,hashlib,collections,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v175 import pose,smooth
from maple_source_live_closed_growth_front_v14 import lookup,visible
from maple_v173_actual_first_opposite_node_attachment import make,fraction,seat
from screen_actual_r7_dynamic_wood_source_v14_combined import screen
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
def parameters(D,V,age,leaf):
 ring=D['axis_records'][0]['mesh_rings'];c2=V[ring[2]].mean(0);c3=V[ring[3]].mean(0);c4=V[ring[4]].mean(0);axis=unit(c4-c3);lower=unit(c3-c2);bend=lower-axis*float(lower@axis)
 if np.linalg.norm(bend)<1e-9:bend=np.asarray(D['axis_records'][0]['source_V'][3]);bend-=axis*float(bend@axis)
 bend=unit(bend);t,_=fraction(leaf,age);t=float(np.clip(t,.025,.93));span=float(np.linalg.norm(c4-c3));envelope=float(smooth((age-leaf['actual_original_birth_age'])/.025)*(1-smooth((age-1.15)/1.45)));amp=min(.0032,.055*span)*envelope
 ts=np.r_[0.,.5*t,t,t+(1.-t)*np.arange(1,7)/6.];return ts,bend,amp,span
def main(cache,juvenile,rootproof,schedule,out):
 assert not out.exists();r=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(r);p=json.loads(rootproof.read_bytes());assert p['actual_candidate_ready'];raw=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();L=lookup(D);rows=make(D,json.loads(raw));leaf=rows[1920];ring=D['axis_records'][0]['mesh_rings'];A=ring[3];B=ring[4];N=len(D['wood_vertices']);assert len(A)==len(B)==16
 fs=json.loads((schedule/'temporal-face-schedule.json').read_bytes());replace=[i for i,x in enumerate(fs)if x['owner']==0 and set(x['face'])<=set(A+B) and set(x['face'])&set(A) and set(x['face'])&set(B)];assert len(replace)==16;observed=[];held=[];faces=[];ids=[A]+[[N+j*16+k for k in range(16)]for j in range(7)]+[B]
 for i in range(len(ids)-1):
  for k in range(16):faces.append((ids[i][k],ids[i][(k+1)%16],ids[i+1][(k+1)%16],ids[i+1][k]))
 assert len(faces)==128
 dates=[.8188214853744183,.825,.835,.85,.9,1.,1.07926,1.2,1.4,1.7,1.84,2.,2.2,2.4,2.5999,2.6,2.8,4.7,27.5]
 for age in dates:
  V,_,_=pose(D,age);w=visible(D,L,age);on=leaf['actual_original_birth_age']<age<2.6
  if not on:observed.append(dict(age=age,actual_original_wood_unchanged=True,actual_candidate_ready=True));continue
  ts,bend,amp,span=parameters(D,V,age,leaf);assert len(ts)==9 and np.all(np.diff(ts)>0);lo=V[A];hi=V[B];node=ts[2];new=[]
  for t in ts[1:-1]:
   gain=0. if t<=node else math.sin(math.pi*(t-node)/(1-node))**2;new.extend((lo*(1-t)+hi*t+bend*amp*gain).tolist())
  N0=np.vstack((V,np.asarray(new)));remove=[];F=[];O=[]
  for f,o in zip(w['source_faces'],w['source_face_owners']):
   if o==0 and set(f)<=set(A+B)and set(f)&set(A)and set(f)&set(B):remove.append(f);continue
   F.append(f);O.append(o)
  assert len(remove)==16;F.extend(faces);O.extend([0]*len(faces));count=collections.Counter(tuple(sorted((i,j)))for f in F for i,j in zip(f,f[1:]+f[:1]));closed=all(x==2 for x in count.values());tri=np.asarray([(f[0],f[j],f[j+1])for f in faces for j in range(1,len(f)-1)]);T=N0[tri];area=float(np.min(np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1))*.5);err=0.
  for q in rows.values():
   i=A.index(q['actual_old_original_host_index']);t0,_=fraction(q,age)
   if .025<t0<.93:err=max(err,float(np.linalg.norm(N0[ids[2][i]]-seat(q,V,age))))
  C=V[B].mean(0)-V[A].mean(0);u=unit(C);progress=[float(N0[x].mean(0)@u)for x in ids];strict=screen(N0,F,O);ok=closed and area>1e-11 and err<1e-12 and all(b>a for a,b in zip(progress,progress[1:])) and strict["actual_strict_nonshared_crossings"]==0
  row=dict(age=age,actual_candidate_ready=ok,actual_source_original_face_remove_count=16,actual_real_curved_source_faces=128,actual_actual_visible_welded_edge_pairing=closed,actual_physical_bend_m=amp,actual_real_segment_length_m=span,actual_true_internal_leaf_node_attachment_error_m=err,actual_min_physical_triangle_m2=area,actual_strict_source_crossings=strict["actual_strict_nonshared_crossings"],actual_strict_source_axis_pairs=strict["actual_axis_pairs"],actual_all_new_axial_rings_monotone=all(b>a for a,b in zip(progress,progress[1:])))
  observed.append(row)
  if not ok:held.append(row)
  print(row,flush=True)
 out.mkdir(mode=0o700);data=J(dict(actual_source_old_ring2_ids=ring[2],actual_source_old_lower_ring3_ids=A,actual_source_old_upper_ring4_ids=B,actual_source_replaced_face_schedule_ids=replace,actual_source_new_faces=faces,actual_actual_first_source_node=leaf,actual_source_new_original_vertex_offset=N,actual_source_new_internal_ring_count=7,actual_early_source_bend_max_m=.0032,actual_source_early_bend_zero_from_age=2.6));(out/'actual-curved-internode-native-source.json').write_bytes(data);q=dict(actual_candidate_ready=not held,actual_original_source_geometry_sha256=H(r),actual_root_source_proof_sha256=H(rootproof.read_bytes()),actual_source_schedule_sha256=H((schedule/'temporal-face-schedule.json').read_bytes()),actual_curved_internode_source_bytes=len(data),actual_curved_internode_source_sha256=H(data),actual_source_rows=observed,actual_held_rows=held,scope='Actual early living Acer first internode physical subdivided bent tube, exact original endpoints, closed visible topology and first opposed leaf node source attachment; no native or art acceptance.');(out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(q))
if __name__=='__main__':
 a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','rootproof','schedule','out')];q=a.parse_args();main(q.cache,q.juvenile,q.rootproof,q.schedule,q.out)
