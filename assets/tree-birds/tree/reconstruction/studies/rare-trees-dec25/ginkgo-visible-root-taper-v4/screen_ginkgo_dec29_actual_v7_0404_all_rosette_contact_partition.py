"""Actual V7 .404 combined root/taper source, exact long-shoot welded
lamina/petiole + attached vein relief templates0/3 on all 16 eligible existing
real direct primary actors. Actual other 290 original actors unchanged.
"""
import argparse,json,hashlib,sys,itertools,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(S),str(D.parent/'ginkgo-tagged-shoot-anatomy-v1'),str(D.parent/'paired-cambial-branch-emergence-v1')]
from botanical_geometry import lamina
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--partition',type=int,choices=range(6),required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh V7 full rosette physical partition')
 previous=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json','38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710');old=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json','ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1');prior=pin(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json','535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d');relief=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');dense=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json','d5f79951665c51db53b279f96a3ffe705ab865dce6352366e3498ce4e37231ba')
 mat={q['actual_source_variant']:q for q in relief['actual_material_donor_rows']};smat={q['actual_source_variant']:q for q in short['actual_material_donor_rows']};dense_rows={q['source_id']:q for q in dense['actual_source_actor_rows']};candidate=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json','78dcf9ab778495f24f6a0d914614654dfe34ee619971037a03873ba124ea3dcf');moved={q['source_id']:q for q in candidate['actual_source_rows']};need(len(moved)==242,'actual all source short rosette actors');groups=candidate['actual_distinct_rosette_groups'];need(len(groups)==59,'actual all 59 complete rosette groups');partition=groups[a.partition*10:(a.partition+1)*10];targets={i for q in partition for i in q['actual_original_source_actors']};need(targets<=set(moved),'actual source rosette partition')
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
 def narrow(A,B,fa,fb,role=None,seat=None,host=None,woodfaces=None):
  l1=A.min(1);h1=A.max(1);l2=B.min(1);h2=B.max(1)
  ia=np.flatnonzero(np.all((l1<h2.max(0)+1e-9)&(h1>l2.min(0)-1e-9),axis=1));ib=np.flatnonzero(np.all((l2<h1.max(0)+1e-9)&(h2>l1.min(0)-1e-9),axis=1))
  if not len(ia)or not len(ib):return set(),0,0
  aa=A[ia];bb=B[ib]
  if len(aa)<=len(bb):pair=broad(aa,bb,idx(bb))
  else:pair=broad(bb,aa,idx(aa))[:,::-1].copy()
  H,e=hit_pairs(aa,bb,pair,prox=seat,faceA=fa[ia],faceB=fb[ib],roleA=role[ia]if role is not None else None,host=host,woodfaces=woodfaces)
  return H,e,len(pair)
 checks=[];peers=[];processed=set()
 for dia in (0,1):
  # Exact same source donor topology, but triangulate each unique source
  # face roster only once; strict area test stays in each actual world pose.
  topology={};actors={}
  for i,(r,w,M,v,ff,rm) in data.items():
   key0=(dig([len(x)for x in ff],'<i4'),dig([z for q in ff for z in q],'<i4'))
   if key0 not in topology:topology[key0]=triangulate(ff,range(len(ff)),dia)
   S0,F0=topology[key0];P=v*w@M.T+V[r['host']];_,F,T=valid(P,S0,F0)
   actors[i]={'t':T,'f':F,'role':np.asarray(rm)[F],'seat':V[r['host']].astype(float),'host':r['host'],'row':r}
  bounds={i:(x['t'].min((0,1)),x['t'].max((0,1)))for i,x in actors.items()}
  for i in sorted(targets):
   x=actors[i];l,h=bounds[i];ids=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(ids)<40000,'prior actual local face cap')
   faces={int(k):f[o[k]:o[k+1]]for k in ids};ss,ff=triangulate(list(faces.values()),list(faces),dia);_,ff,T=valid(V,ss,ff);hold,e,n=narrow(x['t'],T,x['f'],ff,x['role'],x['seat'],x['host'],faces)if len(T)else(set(),0,0);peer={}
   for k,y in actors.items():
    if i==k:continue
    l0,h0=bounds[k]
    if np.any(l0>h+1e-9)or np.any(h0<l-1e-9):continue
    z=(dia,min(i,k),max(i,k))
    if z not in processed:
     A=actors[z[1]];B=actors[z[2]];H,_,n0=narrow(A['t'],B['t'],A['f'],B['f']);peers.append({'diag':dia,'source_actor_a':z[1],'source_actor_b':z[2],'actual_narrow_pair_count':n0,'actual_held_peer_pairs':sorted(H)});processed.add(z)
   checks.append({'source_id':i,'diag':dia,'actual_local_wood_face_count':len(ids),'actual_local_wood_triangle_count':len(T),'actual_narrow_wood_pair_count':n,'actual_intentional_true_material_contact_count':e,'actual_held_wood_pairs':sorted(hold)})
  print('partition',a.partition,'diag',dia,'rows',len(checks),'peer rows',len(peers),flush=True)
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_all_rosette_contact_partition','partition':a.partition,'actual_current_full_rosette_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json'),'actual_combined_geometry_sha256':sha(W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le'),'actual_all_source_actors':len(data),'actual_complete_rosette_groups':partition,'actual_target_count':len(targets),'actual_scoped_wood_rows':checks,'actual_scoped_peer_rows':peers,'actual_held_wood_rows':[q for q in checks if q['actual_held_wood_pairs']],'actual_held_peer_rows':[q for q in peers if q['actual_held_peer_pairs']],'scope':'All current 306 source actors rebuilt; each target has actual local wood screen and every conservatively overlapping original-current peer. Existing triangle degeneracy/1nm broad/strict-interior/2mm exact-host petiole exemption unchanged. Six complete partitions needed, no native/art/lifecycle claim.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(checks),len(peers),len(result['actual_held_wood_rows']),len(result['actual_held_peer_rows']),flush=True)
if __name__=='__main__':main()
