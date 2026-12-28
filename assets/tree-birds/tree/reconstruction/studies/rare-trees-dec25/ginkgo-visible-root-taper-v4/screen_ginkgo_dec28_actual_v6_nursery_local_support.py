"""Distinct bounded original-main-and-nursery-local source proof. Full seven-stage all-peer/all-wood source attempt timed out under 100s cap; do not retry it. Exact true original nursery material frame and donor only, original main faces/attached bridge face neighborhood and same ten nursery peers. Other wood, other source cohorts, release, V6 orientation and continuous contact held."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(P),str(S)]
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,wood_contacts,peer_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from botanical_geometry import lamina
from botanical_presets import SPEC
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact prior source '+p.name);return json.loads(p.read_bytes())
def sm(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh local source output')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v6=pin(D/'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json','35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac');ret=pin(D/'Ginkgo-Dec28-Actual-Main-Cohort-Age-Retirement-Source.json','3f7d1740869053cc329fed38a2fb27183c1c29ce7f0937804ae8483cb9691731')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual exact original member');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(S/n)==j['original_stock_source_sha256'][n],'exact actual donor and clock')
 md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');L,R=read('Original-Organ-Rows.json');c=SPEC['ginkgo'];q=md['axes'][0];ring=dense[:q['rings']*q['sides']].reshape(q['rings'],q['sides']);rmap={r['source_id']:r for r in v6['actual_source_original_nursery_lineage_remap']};R={r['source_id']:r for r in ret['actual_individual_source_rows']};src={r['index']:r for r in L if r['index']in rmap};need(set(src)==set(range(10)),'actual original ten source nursery IDs only')
 oldp=W/'ginkgo-dec28-continuous-young-correction-transport/Ginkgo-Dec28-Actual-Transport-Age-0p236.f32le';need(sha(oldp)=='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12','exact prior qualified source nursery rest');old=np.fromfile(oldp,'<f4').reshape(-1,3)
 def basis(V,h):_,_,ax,rad,side=ring_basis(V,ring,h);return np.column_stack((side,rad,ax))
 rel={i:basis(old,rmap[i]['source_original_host']).T@np.asarray(R[i]['actual_original_stable_rest'])for i in range(10)}
 # Actual original material support, exact existing source faces sharing source main rings around every newly mapped site, including real attached bridge faces. Not global wood.
 faceid=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));near=ring[max(0,min(x['new_material_ring']for x in rmap.values())-3):min(len(ring),max(x['new_material_ring']for x in rmap.values())+4)].flatten();ids=np.unique(faceid[np.isin(flat,near[near>=0])]);need(len(ids)<40000,'actual local source face cap');faces={int(i):flat[off[i]:off[i+1]].tolist()for i in ids};tri={diag:triangulate(list(faces.values()),list(faces),diag)for diag in (0,1)}
 donors={i:lamina('ginkgo',i)for i in range(4)};leaftri={i:{diag:triangulate(donors[i][1],range(len(donors[i][1])),diag)for diag in (0,1)}for i in range(4)}
 epochs=[];held=[]
 for age in (.130,.180,.236,.29,.345,.404,.46):
  q=next(x for x in v6['actual_source_mother_rows']if x['age']==age);p0=W/'ginkgo-dec28-actual-leader-material-internode-development-v6'/f'Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));need(sha(p0)==q['actual_candidate_geometry_sha256'],'exact V6 source age');V=np.fromfile(p0,'<f4').reshape(-1,3)
  present={};released=[]
  for i,r in src.items():
   n=rmap[i];s=R[i];need(n['source_original_host']==r['host']==s['source_host']and n['actual_original_birth']==r['age']==s['source_birth']and n['actual_original_phase']==r['phase']==s['source_phase'],'unchanged source original donor/birth clock')
   st=next((x for x in s['actual_age_source_samples']if x['age']==age),None)
   if st and st['source_state']in('age_releasing','detached'):released.append(i);continue
   w=float(s['original_actual_mature_size'] if age>=.236 else r['scale']*sm((age-r['age'])/.071)*sm((.5-c['flush']-r['phase']*c['flush_spread'])/.068))
   if w<=.018:continue
   h=n['new_material_host'];M=basis(V,h)@rel[i];need(abs(np.linalg.det(M)-1)<1e-8,'actual proper basis transport');v=np.asarray(donors[r['variant']][0],float);need(dig(v,'<f8')==s['actual_original_donor_sha256'],'same exact donor')
   X=v*w@M.T+V[h];present[i]=(h,w,M,X)
  checks=[]
  for diag in (0,1):
   ss,ff,T=valid(V,*tri[diag]);A={}
   for i,(h,w,M,X) in present.items():
    var=src[i]['variant'];ss0,ff0,TT=valid(X,*leaftri[var][diag]);A[i]={'t':TT,'f':ff0,'role':np.asarray(donors[var][2])[ff0],'seat':V[h].astype(float),'host':h,'row':src[i]}
   for i,(h,w,M,X) in present.items():
    x=A[i];qlo,qhi=X.min(0),X.max(0);cand=np.flatnonzero(np.all((T.min(1)<=qhi+1e-9)&(T.max(1)>=qlo-1e-9),axis=1));bad,e=wood_contacts(x,T[cand],ff[cand],faces)if len(cand)else(set(),0);peer={k:sorted(peer_contacts(x,y))for k,y in A.items()if k!=i};peer={k:q for k,q in peer.items()if q};checks.append({'source_id':i,'diagonal':diag,'actual_source_host':h,'actual_attached_weight':w,'actual_world_sha256':dig(X),'actual_rest_matrix':M.tolist(),'actual_source_material_seat_m':V[h].tolist(),'actual_source_radial_dot':float(M[:,1]@basis(V,h)[:,1]),'actual_local_tested_wood_triangles':len(cand),'actual_held_local_wood_pairs':sorted(bad),'actual_held_nursery_peer_pairs':peer,'actual_intentional_material_seat_contacts':e})
    if bad or peer:held.append({'age':age,'diag':diag,'source_id':i,'actual_local_wood_count':len(bad),'actual_nursery_peer_count':len(peer)})
  epochs.append({'age':age,'actual_source_visible_nursery_count':len(present),'actual_release_positions_held_ids':released,'actual_local_source_checks':checks})
 q={'schema':'anuxeve.ginkgo.dec28.actual_v6_nursery_local_material_support','actual_v6_source_manifest_sha256':'35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac','actual_source_retirement_sha256':'3f7d1740869053cc329fed38a2fb27183c1c29ce7f0937804ae8483cb9691731','actual_local_original_source_face_ids_sha256':dig(ids,'<i4'),'actual_local_original_source_face_count':len(ids),'actual_same_original_nursery_ids':list(range(10)),'actual_no_other_actor_changes':True,'actual_local_nursery_held':held,'actual_source_epochs':epochs,'scope':'Actual local original main material support around real remapped nursery ring sites and same ten nursery peers, both exact source diagonals, same original donor, birth and age-retirement window. Full all-peer wood screen held at prior wall cap, other source actors and wood remain untested, V6 dormant orientation and release/continuous/native held.'};a.out.open('x').write(json.dumps(q,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held),[(x['age'],x['actual_source_visible_nursery_count'])for x in epochs],flush=True)
if __name__=='__main__':main()
