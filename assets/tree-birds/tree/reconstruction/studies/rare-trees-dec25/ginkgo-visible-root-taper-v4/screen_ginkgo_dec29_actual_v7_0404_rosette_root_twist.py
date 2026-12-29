"""Actual V7 .404 combined root/taper source, exact long-shoot welded
lamina/petiole + attached vein relief templates0/3 on all 16 eligible existing
real direct primary actors. Actual other 290 original actors unchanged.
"""
import argparse,json,hashlib,sys,itertools,time,math
from scipy.spatial.transform import Rotation
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(S),str(D.parent/'ginkgo-tagged-shoot-anatomy-v1'),str(D.parent/'paired-cambial-branch-emergence-v1')]
from botanical_geometry import lamina
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis,rotate_between,unit
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--batch',type=int,choices=range(2),required=True);p.add_argument('--prior-sha');a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh V7 full rosette physical partition')
 previous=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json','38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710');old=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json','ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1');prior=pin(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json','535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d');relief=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');dense=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json','d5f79951665c51db53b279f96a3ffe705ab865dce6352366e3498ce4e37231ba')
 mat={q['actual_source_variant']:q for q in relief['actual_material_donor_rows']};smat={q['actual_source_variant']:q for q in short['actual_material_donor_rows']};dense_rows={q['source_id']:q for q in dense['actual_source_actor_rows']};candidate=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json','78dcf9ab778495f24f6a0d914614654dfe34ee619971037a03873ba124ea3dcf');moved={q['source_id']:q for q in candidate['actual_source_rows']};need(len(moved)==242,'actual all source short rosette actors');groups=candidate['actual_distinct_rosette_groups'];need(len(groups)==59,'actual all 59 complete rosette groups');agg=pin(D/'Ginkgo-Dec29-Actual-V7-0404-All-Rosette-Contact-Aggregate.json','28d68d50ade4bf3f244becad8fb542150709f487c1d3d9112bc59c72b74901f4');roll=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Partition0-Material-Roll-Correction.json','0cbcf3feeba2e296d7815a51b308ab1103b4d5b3309d52b6016450779b12fe76');need([r['source_id']for r in roll['actual_held_rows']]==[36],'actual prior roll remaining held actor36');targets=sorted({r['source_id']for r in agg['actual_held_wood_rows']}|{36});need(len(targets)==8,'actual original 7 wood held + one old direct peer hold');targets=targets[a.batch*4:(a.batch+1)*4]

 key=W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';need(sha(key)==previous['actual_combined_geometry_sha256'],'actual V7 combined root and taper key');V=np.fromfile(key,'<f4').reshape(-1,3);g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');data={};rows=[]
 for x in previous['actual_original_source_actor_rows']:
  r=x['actual_original_source_actor'];i=r['index'];w=x['actual_source_display_weight'];M=np.asarray(x['actual_source_rest_matrix']);v,ff,rm=lamina('ginkgo',r['variant']);v=np.asarray(v,float).copy()
  if str(i)in old['actual_only_special_corrected_donor_rows']:
   q=old['actual_only_special_corrected_donor_rows'][str(i)];v[q['source_rows']]=q['actual_original_donor_vertices']
  need(dig(v,'<f8')==x['actual_source_donor_sha256']and dig(v*w@M.T+V[r['host']])==x['actual_world_sha256'],'actual source original donor, host and source pose')
  if dense_rows[i]['actual_donor_classification']!='original_other_held_donor':
   q=(smat if r['spur']>0 else mat)[r['variant']];v=np.asarray(q['actual_new_vertices_m']);ff=q['actual_new_triangles'];rm=q['actual_new_roles'];need(dig(v,'<f8')==q['actual_new_vertex_sha256'],'actual attached donor anatomy');p0=np.asarray(v*w@M.T+V[r['host']],'<f4');rows.append({'source_id':i,'actual_original_source_actor':r,'actual_original_source_display_weight':w,'actual_original_source_rest_matrix':M.tolist(),'actual_new_donor_sha256':dig(v,'<f8'),'actual_new_world_sha256':dig(p0),'actual_new_world_bounds_m':[p0.min(0).tolist(),p0.max(0).tolist()]})
  data[i]=(r,w,M,v,ff,rm)
 need(len(data)==306 and len(rows)==270 and all(q['actual_new_world_sha256']==dense_rows[q['source_id']]['actual_current_source_world_sha256']for q in rows),'actual entire current material source world exact')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 # All 306 source actors reconstructed exactly. No old local proof
 # transferred across moved neighbors. New broad prefilter is mathematically
 # redundant with old symmetric AABB (+/-1nm), and every narrow predicate,
 # source face ID, intentional contact rule stays exact.
 for i,q in moved.items():
  r,w,M,v,ff,rm=data[i];need(q['actual_original_source_actor']==r and w==q['actual_source_display_weight'] and dig(v,'<f8')==q['actual_donor_source_sha256'],'actual same original donor, weight, identity');r1=dict(r,host=q['actual_current_source_host']);M1=np.asarray(q['actual_current_source_rest_matrix']);need(dig(v*w@M1.T+V[r1['host']])==q['actual_current_source_world_sha256'],'actual physical current new seat and rest world exact');data[i]=(r1,w,M1,v,ff,rm)
 # Preserve previous five corrected actual poses before new checks.
 def overlay(q):
  i=q['source_id'];r,w,M,v,ff,rm=data[i];need(i not in range(40,46) and w==q['actual_source_weight'],'preserve original source timing/size');r1=dict(r,host=q['actual_current_source_host']);M1=np.asarray(q['actual_source_rest_matrix']);need(dig(v*w@M1.T+V[r1['host']])==q['actual_current_world_sha256'],'actual prior corrected exact current pose');data[i]=(r1,w,M1,v,ff,rm)
 for q in roll['actual_changed_source_rows']:overlay(q)
 if a.batch:
  q0=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Root-Twist-Batch0.json',a.prior_sha) if hasattr(a,'prior_sha')else None
  need(q0 is not None and q0['actual_batch']==0 and q0['actual_source_root_twist_candidate_sha256']==sha(D/'screen_ginkgo_dec29_actual_v7_0404_rosette_root_twist.py'),'exact prior batch0 source and receipt')
  for x in q0['actual_changed_source_rows']:overlay(x)
 md=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);DD=read('Dense-Vertex-Map.i32le','<i4')
 def actual_ring_basis(V,R,h):
  if R.shape[1]%2==0:return ring_basis(V,R,h)
  k,j0=np.argwhere(R==h)[0]
  def center(row):
   need(np.all(row>=0),'complete original odd ring required');return V[row].astype(float).mean(0)
  c=center(R[k]);ax=unit(center(R[min(k+1,len(R)-1)])-center(R[max(0,k-1)]));rad0=V[h].astype(float)-c;rad=unit(rad0-np.dot(rad0,ax)*ax);return int(k),int(j0),ax,rad,unit(np.cross(ax,rad))
 def narrow(A,B,fa,fb,role=None,seat=None,host=None,woodfaces=None):
  l1=A.min(1);h1=A.max(1);l2=B.min(1);h2=B.max(1)
  ia=np.flatnonzero(np.all((l1<h2.max(0)+1e-9)&(h1>l2.min(0)-1e-9),axis=1));ib=np.flatnonzero(np.all((l2<h1.max(0)+1e-9)&(h2>l1.min(0)-1e-9),axis=1))
  if not len(ia)or not len(ib):return set(),0,0
  aa=A[ia];bb=B[ib]
  if len(aa)<=len(bb):pair=broad(aa,bb,idx(bb))
  else:pair=broad(bb,aa,idx(aa))[:,::-1].copy()
  H,e=hit_pairs(aa,bb,pair,prox=seat,faceA=fa[ia],faceB=fb[ib],roleA=role[ia]if role is not None else None,host=host,woodfaces=woodfaces)
  return H,e,len(pair)
 # Physically roll entire leaf about its actual radial material
 # petiole axis. The original same-ring seat, donor, clock, length/weight,
 # petiole direction all stay exact. Test candidate against all real
 # current peers and local wood before replacing. No changing mates blindly.
 topology={};actors={0:{},1:{}};bounds={0:{},1:{}}
 def act(i,M,dia,h=None):
  r,w,old,v,ff,rm=data[i];r=dict(r,host=h) if h is not None else r;k=(dia,dig([len(x)for x in ff],'<i4'),dig([z for q in ff for z in q],'<i4'))
  if k not in topology:topology[k]=triangulate(ff,range(len(ff)),dia)
  S0,F0=topology[k];P=v*w@M.T+V[r['host']];_,F,T=valid(P,S0,F0);return {'t':T,'f':F,'role':np.asarray(rm)[F],'seat':V[r['host']].astype(float),'host':r['host'],'row':r}
 def bbox(x):return x['t'].min((0,1)),x['t'].max((0,1))
 for dia in (0,1):
  for i,(r,w,M,v,ff,rm) in data.items():
   x=act(i,M,dia);actors[dia][i]=x;bounds[dia][i]=bbox(x)
 def check(i,M,h=None):
  results=[];new={}
  for dia in (0,1):
   x=act(i,M,dia,h);new[dia]=x;l,h0=bbox(x);I=np.flatnonzero(active&np.all((lo<=h0+1e-9)&(hi>=l-1e-9),axis=1));need(len(I)<40000,'prior source local face cap');faces={int(k):f[o[k]:o[k+1]]for k in I};ss,F0=triangulate(list(faces.values()),list(faces),dia);_,F0,T=valid(V,ss,F0);H,e,n=narrow(x['t'],T,x['f'],F0,x['role'],x['seat'],x['host'],faces)if len(T)else(set(),0,0)
   peer={};ns=0
   for k,y in actors[dia].items():
    if i==k:continue
    l0,h1=bounds[dia][k]
    if np.any(l0>h0+1e-9)or np.any(h1<l-1e-9):continue
    P,_,n0=narrow(x['t'],y['t'],x['f'],y['f']);ns+=n0
    if P:peer[k]=sorted(P)
   results.append({'diag':dia,'actual_held_wood_pairs':sorted(H),'actual_intentional_source_host_pairs':e,'actual_narrow_wood_pairs':n,'actual_narrow_peer_pairs':ns,'actual_held_peer_pairs':peer})
  return results,new
 changed=[];attempts=[]
 def clear(Q):return not any(x['actual_held_wood_pairs']or x['actual_held_peer_pairs']for x in Q)
 for i in targets:
  r,w,M,v,ff,rm=data[i];origM=M.copy();Q,new=check(i,M);oldhost=r['host']
  if clear(Q):continue
  branch=r['branch'];b=md['axes'][branch];R=DD[md['offset'][branch]:md['offset'][branch]+b['rings']*b['sides']].reshape(b['rings'],b['sides']);k,j0,axis,rad,_=actual_ring_basis(V,R,oldhost)
  occupied={x[0]['host']for a0,x in data.items()if a0!=i};bank=[]
  # Only actual free source sectors on the same biological rosette station.
  # Every accepted original actor's material seat is left untouched.
  for h in R[k]:
   h=int(h)
   if h<0 or h in occupied:continue
   _,_,ax1,rad1,_=actual_ring_basis(V,R,h)
   for lean in (float(np.dot(M[:,1],ax1)),0.,-.24,.24):
    lean=float(np.clip(lean,-.24,.24));direction=unit(rad1+lean*ax1);NN=rotate_between(M[:,1],direction)@M;dot=float(np.dot(NN[:,1],rad1));need(dot>.96,'actual strongly outward source petiole axis')
    for ang in (0,-24,24):
     MM=Rotation.from_rotvec(NN[:,1]*math.radians(ang)).as_matrix()@NN;score=float(np.linalg.norm(MM-M))+.15*float(h!=oldhost);bank.append((score,h,MM,dot,ang,lean))
  bank.sort(key=lambda q:q[0]);selected=None;seen=[]
  # Distinct rigid physical poses only; deterministic best remaining 12.
  for score,h,MM,dot,ang,lean in bank:
   if any(h==h0 and np.max(np.abs(MM-M0))<1e-10 for h0,M0 in seen):continue
   seen.append((h,MM))
   P,NN=check(i,MM,h);attempts.append({'source_id':i,'actual_candidate_same_ring_host':h,'actual_radial_dot':dot,'actual_twist_degrees':ang,'actual_axial_lean':lean,'actual_candidate_checks':P})
   if clear(P):
    X=np.asarray(v*w@MM.T+V[h],'<f4');changed.append({'source_id':i,'actual_original_source_actor':moved[i]['actual_original_source_actor'],'actual_previous_source_host':oldhost,'actual_current_source_host':h,'actual_same_source_ring':int(k),'actual_prior_source_rest_matrix':origM.tolist(),'actual_source_rest_matrix':MM.tolist(),'actual_source_weight':w,'actual_radial_dot':dot,'actual_roll_degrees':ang,'actual_axial_lean':lean,'actual_current_world_sha256':dig(X),'actual_current_source_world_bounds_m':[X.min(0).tolist(),X.max(0).tolist()],'actual_final_checks':P})
    data[i]=(dict(r,host=h),w,MM,v,ff,rm)
    for dia in (0,1):actors[dia][i]=NN[dia];bounds[dia][i]=bbox(NN[dia])
    selected=h;print('corrected',i,oldhost,h,ang,flush=True);break
   if len(seen)>=12:break
  if selected is None:print('held',i,flush=True)
 # Re-evaluate every original held-pair target against the final actual
 # candidate cohort. No proof propagated from stale peer configurations.
 checks=[]
 for i in targets:
  Q,_=check(i,data[i][2]);checks.append({'source_id':i,'actual_final_wood_and_all_peer_rows':Q})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_rosette_root_twist_batch','actual_batch':a.batch,'actual_source_root_twist_candidate_sha256':sha(D/'screen_ginkgo_dec29_actual_v7_0404_rosette_root_twist.py'),'actual_prior_full_rosette_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json'),'actual_prior_full_contact_aggregate_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-All-Rosette-Contact-Aggregate.json'),'actual_prior_five_roll_correction_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Partition0-Material-Roll-Correction.json'),'actual_prior_batch_sha256':a.prior_sha,'actual_target_ids':targets,'actual_changed_source_rows':changed,'actual_candidate_attempt_rows':attempts,'actual_final_target_rows':checks,'actual_held_rows':[q for q in checks if not clear(q['actual_final_wood_and_all_peer_rows'])],'scope':'Only previously held distinct true material attachment seats adjusted on an available sector of same original cambial ring, actual radial orientation and constrained twist; original anatomy, material timing, donor size and all other actor seats unchanged. Final targeted local wood/all peers under exact prior contact predicates. Other all-crown prior checkpoints/holds remain distinct.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(changed),len(result['actual_held_rows']),flush=True)
if __name__=='__main__':main()
