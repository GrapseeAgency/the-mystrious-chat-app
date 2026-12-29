"""Actual V7 .404 combined root/taper source, exact long-shoot welded
lamina/petiole + attached vein relief templates0/3 on all 16 eligible existing
real direct primary actors. Actual other 290 original actors unchanged.
"""
import argparse,json,hashlib,sys,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(S),str(D.parent/'ginkgo-tagged-shoot-anatomy-v1'),str(D.parent/'paired-cambial-branch-emergence-v1')]
from botanical_geometry import lamina
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis,rotate_between,unit
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh V7 material leaf geometry')
 previous=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json','38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710');old=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json','ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1');prior=pin(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json','535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d');relief=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');dense=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json','d5f79951665c51db53b279f96a3ffe705ab865dce6352366e3498ce4e37231ba')
 mat={q['actual_source_variant']:q for q in relief['actual_material_donor_rows']};smat={q['actual_source_variant']:q for q in short['actual_material_donor_rows']};dense_rows={q['source_id']:q for q in dense['actual_source_actor_rows']};targets={q['source_id']for q in dense['actual_source_actor_rows']if q['actual_donor_classification']=='actual_new_short_shoot_material_candidate' and q['actual_original_source_actor']['branch']==35};need(len(targets)==6,'actual complete original short shoot cluster branch35, all six source actors')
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
 # Exact original source assigns three physical petioles to one identical
 # vertex per short-spur station. Give each real original identity a separate
 # cambial insertion on the *same* source branch ring, not a fake displaced
 # or scaled blade. Preserve clocks, original host ID in lineage and donor.
 md=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);dd=read('Dense-Vertex-Map.i32le','<i4');A=md['axes'][35];R=dd[md['offset'][35]:md['offset'][35]+A['rings']*A['sides']].reshape(A['rings'],A['sides'])
 check0=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Short-Fan-Cluster35-Material-Relief-Source.json','ffd0b7a041ac688c2de5564d3341565f7cc8e7a9979a2bff039bb96242aaacfa')
 def build(r,w,M,v,ff,rm,dia):
  def donor(kind,var):return v.tolist(),ff,rm
  return leafgeom(r,V,w,M,donor,dia)
 props={};history=[]
 # Scope candidate bank to the five nearest biological azimuth sectors of
 # each original petiole projected onto actual living local ring.
 for i in sorted(targets):
  r,w,M,v,ff,rm=data[i];oldhost=r['host'];k,j0,ax,rad,side=ring_basis(V,R,oldhost)
  Q=[]
  for h in R[k]:
   _,j1,ax1,rad1,side1=ring_basis(V,R,int(h))
   d=unit(rad1+.25*float(np.dot(M[:,1],ax1))*ax1)
   NN=rotate_between(M[:,1],d)@M
   score=float(np.linalg.norm(NN-M))
   Q.append((score,int(h),NN,float(np.dot(d,rad1)),j1))
  Q.sort(key=lambda x:x[0]);bank=[]
  for score,h,M1,dot,j1 in Q[:5]:
   r1=dict(r,host=h);checks0=[];newgeom={}
   for dia in (0,1):
    x=build(r1,w,M1,v,ff,rm,dia);t=x['t'];l=t.min((0,1));h1=t.max((0,1));I=np.flatnonzero(active&np.all((lo<=h1+1e-9)&(hi>=l-1e-9),axis=1));need(len(I)<40000,'same source local face cap')
    face={int(k0):f[o[k0]:o[k0+1]]for k0 in I};ss,ff0=triangulate(list(face.values()),list(face),dia);_,ff0,T=valid(V,ss,ff0);H,e=wood_contacts(x,T,ff0,face)if len(T)else(set(),0)
    checks0.append({'diag':dia,'actual_intentional_seat_pairs':e,'actual_held_wood_pairs':sorted(H)})
    newgeom[dia]=x
   history.append({'source_id':i,'actual_original_source_host':oldhost,'actual_distinct_candidate_host':h,'actual_source_ring':int(k),'actual_sector':int(j1),'actual_direction_dot_radial':dot,'actual_pose_distance':score,'actual_local_wood_checks':checks0})
   if not any(z['actual_held_wood_pairs'] for z in checks0):bank.append((score,h,M1,newgeom))
  props[i]=bank
 # Choose the least changed physically separated seats per real rosette.
 best={}
 for group in ([40,41,42],[43,44,45]):
  chosen=None
  for combo in sorted(itertools.product(*(props[i] for i in group)),key=lambda q:sum(x[0]for x in q)):
   if len({x[1] for x in combo})!=3:continue
   if any(peer_contacts(x[3][dia],y[3][dia])for x,y in itertools.combinations(combo,2)for dia in (0,1)):continue
   chosen=combo;break
  if chosen is not None:
   for i,x in zip(group,chosen):best[i]=x
 # Mutate only the scoped candidate rows, retain original source metadata.
 changed=[]
 for i,(score,h,M1,_) in best.items():
  r,w,M,v,ff,rm=data[i];world=np.asarray(v*w@M1.T+V[h],'<f4');changed.append({'source_id':i,'actual_original_source_actor':r,'actual_source_new_host':h,'actual_source_rest_matrix':M1.tolist(),'actual_source_weight':w,'actual_source_donor_sha256':dig(v,'<f8'),'actual_source_world_sha256':dig(world),'actual_original_source_rest_matrix':M.tolist(),'actual_same_source_ring':True})
  data[i]=(dict(r,host=h),w,M1,v,ff,rm)
 checks=[]
 for dia in (0,1):
  actors={}
  for i,(r,w,M,v,ff,rm) in data.items():
   def donor(kind,var):return v.tolist(),ff,rm
   actors[i]=leafgeom(r,V,w,M,donor,dia)
  bounds={i:(x['t'].min((0,1)),x['t'].max((0,1)))for i,x in actors.items()}
  for i in sorted(targets):
   x=actors[i];l,h=bounds[i];ids=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(ids)<40000,'prior actual local face cap')
   faces={int(k):f[o[k]:o[k+1]]for k in ids};ss,ff=triangulate(list(faces.values()),list(faces),dia);_,ff,T=valid(V,ss,ff);hold,e=wood_contacts(x,T,ff,faces)if len(T)else(set(),0);peer={}
   for k,y in actors.items():
    if i==k:continue
    l0,h0=bounds[k]
    if np.any(l0>h+1e-9)or np.any(h0<l-1e-9):continue
    H=peer_contacts(x,y)
    if H:peer[k]=sorted(H)
   checks.append({'source_id':i,'diag':dia,'actual_local_wood_face_count':len(ids),'actual_local_wood_triangle_count':len(T),'actual_intentional_true_material_contact_count':e,'actual_held_wood_pairs':sorted(hold),'actual_held_peer_pairs':peer})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_short_fan_cluster35_separate_cambial_seats','actual_prior_held_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Short-Fan-Cluster35-Material-Relief-Source.json'),'actual_candidate_wood_screen_rows':history,'actual_candidate_source_changed_actor_rows':changed,'actual_all_six_source_rosette_seats_corrected':len(changed)==6,'actual_combined_source_geometry_sha256':sha(key),'actual_new_donor_source_sha256':sha(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-Source.json'),'actual_candidate_source_actor_rows':rows,'actual_other_source_candidate_actor_count':300,'actual_scoped_source_check_rows':checks,'actual_held_rows':[q for q in checks if q['actual_held_wood_pairs']or q['actual_held_peer_pairs']],'scope':'Actual same-ring distinct cambial leaf seats for two original short rosettes, anatomical physical source correction rather than identical original host socket. Every original source actor, donor, weight/clock preserved; only qualified candidate host sector and rigid orientation changed. Whole-peer comparison across 306 original actors including 270 material candidates. Any holds remain held; no full lifecycle/native/optic acceptance.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(checks),len(result['actual_held_rows']),flush=True)
if __name__=='__main__':main()
