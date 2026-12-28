"""Actual changed-only complete stage composition. Reuse exact prior full
source coordinate proof for every unchanged actor; newly changed source
actors against every nearby old/new peer and real wood. No native."""
import ast,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from floral_ap3_camellia_coherent_stage_final_assembly_dec28 import stage,phash,fhash
from floral_ap3_exact_source_contact_bvh_dec28 import hits
pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'tris','mesh_tri','bounded_gap'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'))
f=int(sys.argv[1]);skin,O,W,F,old,rows,affected,target,prior=stage(f);A={r['site']:r for r in affected};nf=max(map(len,F));fi=np.array([tuple(r)+(r[-1],)*(nf-len(r))for r in F]);U=O[fi];V=W[fi];wlo=np.minimum(U.min(1),V.min(1));whi=np.maximum(U.max(1),V.max(1));checks=[]
for i in target:
 n='leaf-'+str(i);a=A[i];P=np.asarray(old[n]['points']);Q=np.asarray(rows[n]['points']);fac=rows[n]['faces'];lo=np.minimum(P.min(0),Q.min(0))-3e-6;hi=np.maximum(P.max(0),Q.max(0))+3e-6;ids=np.flatnonzero(np.all(whi>=lo,axis=1)&np.all(wlo<=hi,axis=1));wf=[F[j]for j in ids];host={j for j,g in enumerate(wf)if all(v<len(skin.descriptors)and skin.descriptors[v][0]==a['axis']for v in g)};allowed=set(a['actual_mount'].get('actual_allowed_mixed_source_face_ids',[]));host.update(j for j,oid in enumerate(ids)if oid in allowed);neck={j for j,g in enumerate(fac)if set(g)<=set(range(18))}
 for d in(0,1):
  B0=mesh_tri(P,fac,d);B1=mesh_tri(Q,fac,d);x,n0,_=hits(B0,mesh_tri(O,wf,d),bounded_gap,3e-6);y,n1,_=hits(B1,mesh_tri(W,wf,d),bounded_gap,3e-6);own={(u,v)for u,v in y if u in neck and v in host};bad=y-x-own;peer=[]
  for k,v in rows.items():
   if k==n:continue
   P0=np.asarray(old[k]['points']);P1=np.asarray(v['points']);l=np.minimum(P0.min(0),P1.min(0));h=np.maximum(P0.max(0),P1.max(0))
   if np.any(h<lo)or np.any(l>hi):continue
   g=v['faces'];nf=max(map(len,g));fi=np.array([tuple(t)+(t[-1],)*(nf-len(t))for t in g]);u=P0[fi];w=P1[fi];l=np.minimum(u.min(1),w.min(1));h=np.maximum(u.max(1),w.max(1));ii=np.flatnonzero(np.all(h>=lo,axis=1)&np.all(l<=hi,axis=1));ff=[g[j]for j in ii]
   if not ff:continue
   c,t0,_=hits(B0,mesh_tri(P0,ff,d),bounded_gap,3e-6);e,t1,_=hits(B1,mesh_tri(P1,ff,d),bounded_gap,3e-6);n0+=t0;n1+=t1
   if e-c:peer.append(dict(actor=k,added_pairs=[(a,int(ii[b]))for a,b in sorted(e-c)]))
  ok=bool(own)and not bad and not peer and not a['actual_mount'].get('actual_mixed_ray_hold');checks.append(dict(site=i,diagonal=d,actual_true_host_contacts=len(own),actual_new_forbidden_wood_pairs=[(x,int(ids[y]))for x,y in sorted(bad)],actual_new_peer_pairs=peer,actual_pair_tests=n0+n1,pass_local=ok));print(f,i,d,ok,len(bad),len(peer),flush=True)
 o=D/('floral-ap3-camellia-coherent-stage-f%d-final-site%d-dec28-proof.json'%(f,i));assert not o.exists();o.write_text(json.dumps(checks[-2:],sort_keys=True,indent=2)+'\n')
p=D/f'floral-ap3-camellia-coherent-young-stage-f{f}-v4-dec28-proof.json';out=dict(scope='Actual wider young Cam sampled stage final source assembly; unchanged coordinate actors reuse exact prior full peer/host source proof; changed source roles requalified all visible peers and actual wood. Continuous lifecycle/native pending.',frame=f,prior_sha256=sha(p),source_sha256=sha(D/'floral_ap3_camellia_coherent_stage_final_assembly_dec28.py'),audit_sha256=sha(Path(__file__)),actual_old_actor_count=len(old),actual_all_unchanged_actors_exact=len(old)-len(target),actual_target_sites=target,actual_target_rows=[a for a in affected if a['site']in target],actual_actor_rows=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for n,x in rows.items()],actual_raw_sha256=phash(W),actual_faces_sha256=fhash(F),actual_new_checks=checks,pass_complete_source_stage=all(x['pass_local']for x in checks),native_acceptance=False)
o=D/('floral-ap3-camellia-coherent-stage-f%d-final-assembly-dec28-proof.json'%f);assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_complete_source_stage'],flush=True)
