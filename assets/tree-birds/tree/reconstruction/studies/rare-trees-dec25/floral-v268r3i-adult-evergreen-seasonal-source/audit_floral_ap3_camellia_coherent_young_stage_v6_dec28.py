"""Actual broad stage aerial assembly. All visible original foliage and
juvenile core donors, actual life clock and true finite current host. Each
changed original site tested against complete current wood and every
spatially relevant original visible source peer. No native execution."""
import ast,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import stage,phash,fhash
from floral_ap3_exact_source_contact_bvh_dec28 import hits
pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'tris','mesh_tri','bounded_gap'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'))
frame=int(sys.argv[1]);skin,oldwood,newwood,faces,old,rows,affected=stage(frame);assert set(old)==set(rows)
for name in rows:assert fhash(rows[name]['faces'])==fhash(old[name]['faces'])
changed={'leaf-'+str(r['site'])for r in affected};assert all(phash(rows[n]['points'])==phash(old[n]['points'])for n in rows if n not in changed)
# Exact triangulated candidate wood coordinates; geometry local AABB
# culling retains both actual original/candidate possible face contacts.
# Exact face bounds vectorized once; repeated indices pad bounds only.
nf=max(map(len,faces));fi=np.array([tuple(r)+(r[-1],)*(nf-len(r))for r in faces]);O=oldwood[fi];N=newwood[fi];wlo=np.minimum(O.min(1),N.min(1));whi=np.maximum(O.max(1),N.max(1))
checks=[];boxes={n:(np.minimum(np.asarray(old[n]['points']).min(0),np.asarray(v['points']).min(0)),np.maximum(np.asarray(old[n]['points']).max(0),np.asarray(v['points']).max(0)))for n,v in rows.items()}
# Compute own direct stem/petiole support and local new pairs for all
# changed actors. Peer culling includes original and new extents.
for a in affected:
 n='leaf-'+str(a['site']);A=np.asarray(old[n]['points']);B=np.asarray(rows[n]['points']);F=rows[n]['faces'];lo,hi=boxes[n];lo=lo-3e-6;hi=hi+3e-6;idx=np.flatnonzero(np.all(whi>=lo,axis=1)&np.all(wlo<=hi,axis=1))
 wf=[faces[j]for j in idx];host={j for j,f in enumerate(wf)if all(k<len(skin.descriptors)and skin.descriptors[k][0]==a['axis']for k in f)};neck={j for j,f in enumerate(F)if set(f)<=set(range(32 if a['kind']=='foliage'else 18))};allowed=set(a['actual_mount'].get('actual_allowed_mixed_source_face_ids',[]));host.update(j for j,oldid in enumerate(idx)if oldid in allowed)
 for d in (0,1):
  U=mesh_tri(A,F,d);V=mesh_tri(B,F,d);O=mesh_tri(oldwood,wf,d);N=mesh_tri(newwood,wf,d);oldhits,n0,_=hits(U,O,bounded_gap,3e-6);newhits,n1,_=hits(V,N,bounded_gap,3e-6);own={(x,y)for x,y in newhits if x in neck and y in host};added=newhits-oldhits-own;peers=[]
  for key,other in rows.items():
   if key==n or (key in changed and key<n):continue
   L,H=boxes[key]
   if np.any(H<lo)or np.any(L>hi):continue
   m0=mesh_tri(old[key]['points'],other['faces'],d);m1=mesh_tri(other['points'],other['faces'],d);x,t0,_=hits(U,m0,bounded_gap,3e-6);y,t1,_=hits(V,m1,bounded_gap,3e-6);n0+=t0;n1+=t1
   if y-x:peers.append(dict(actor=key,added_count=len(y-x),original_pairs=len(x),new_pairs=len(y),added_pairs=[list(p)for p in sorted(y-x)]))
  checks.append(dict(site=a['site'],axis=a['axis'],kind=a['kind'],diagonal=d,own_current_host_neck_contacts=len(own),old_wood_pairs=len(oldhits),new_wood_pairs=len(newhits),added_forbidden_wood_pairs=[list(p)for p in sorted(added)],actual_new_peer_pairs=peers,actual_narrow_tests=n0+n1,pass_local=bool(own)and not added and not peers and not a['actual_mount'].get('actual_mixed_ray_hold')))
 print(frame,a['site'],[(x['own_current_host_neck_contacts'],len(x['added_forbidden_wood_pairs']),sum(p['added_count']for p in x['actual_new_peer_pairs']),x['pass_local'])for x in checks[-2:]],flush=True)
out=dict(scope='Actual all visible old donor stage assembly and current wood, coherent two-live-shoot physical original source temporal correction; four individual stage checks only, not continuous lifecycle/native.',frame=frame,source_sha256=sha(D/'floral_ap3_camellia_coherent_young_stage_source_v6_dec28.py'),audit_sha256=sha(Path(__file__)),actual_original_actor_count=len(rows),actual_changed_actor_count=len(changed),actual_changed_actor_rows=affected,actual_old_wood_sha256=phash(oldwood),actual_new_wood_sha256=phash(newwood),actual_faces_sha256=fhash(faces),actual_actor_world_rows=[dict(name=n,original=phash(old[n]['points']),candidate=phash(rows[n]['points']),faces_sha256=fhash(rows[n]['faces']))for n in rows],checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False)
o=D/('floral-ap3-camellia-coherent-young-stage-f%d-v6-dec28-proof.json'%frame);assert not o.exists();o.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(o),len(rows),len(changed),out['pass_local'],flush=True)
