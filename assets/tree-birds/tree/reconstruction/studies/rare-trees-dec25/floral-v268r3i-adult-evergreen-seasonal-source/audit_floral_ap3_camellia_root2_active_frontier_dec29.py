"""Actual Cam root2 preserved legitimate material aperture and physically
active source young root frontier, both fans. Compare changed complete
same-root patch against unchanged actual core and other roots, original
five residual same-root faces addressed. No native/full life claim."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_root2_active_frontier_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,V,meta=source();used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));moved=set(np.flatnonzero(np.any(W!=V,axis=1)));G=[x for x in F if moved&set(x)];O=[x for x in F if not moved&set(x)];assert len(G)+len(O)==len(F);print('physical root2 active frontier',meta['actual_physical_path_span_m'],'rings',len(meta['actual_original_distal_ring_rows']),'patch faces',len(G),T,flush=True);checks=[]
for d in(0,1):
 def test(P):
  a=indexed(P,G,d);b=indexed(P,O,d);h,t=contact(a,b);out=[(k,f,vs)for k,f,vs in h if not set(vs)&set(O[f])];h2,t2=contact(a,a);internal=[(k,f,vs)for k,f,vs in h2 if not set(vs)&set(G[f])];area=np.linalg.norm(np.cross(a[1][:,1]-a[1][:,0],a[1][:,2]-a[1][:,0]),axis=1);return out,internal,t+t2,float(min(area))
 ao,ab,at,aa=test(W);bo,bb,bt,ba=test(V);ok=not bo and not bb and ba>1e-13;checks.append(dict(diagonal=d,old_actual_outside_pairs=len(ao),new_actual_outside_pairs=len(bo),new_actual_outside_sample=bo[:10],old_actual_internal_pairs=len(ab),new_actual_internal_pairs=len(bb),new_actual_internal_sample=bb[:10],old_actual_min_area_m2=aa,new_actual_min_area_m2=ba,actual_pair_tests=at+bt,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(ao),len(bo),'self',len(ab),len(bb),'area',ba,flush=True)
p=dict(scope='Actual root2 active underground crown material, current source growth clock and true grade sampled at f85. Same original physical aperture and first ring retained, all original vertex/face IDs exact; previous other roots and whole native/continuous held.',meta=meta,previous_world_sha256=phash(W),new_world_sha256=phash(V),actual_same_faces_sha256=fhash(F),actual_topology=T,actual_predicate_counts=COUNTERS,checks=checks,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-root2-active-frontier-f85-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
