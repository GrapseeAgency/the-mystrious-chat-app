"""Actual original Cam parent10 five living child source group, same-date
current coherent core. Both true face fans, exact physical contact method
as qualified Rhodo; original foliage not yet qualified in this new source
composition, no native or temporal acceptance claim."""
import ast,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';assert hashlib.sha256(a.read_bytes()).hexdigest()=='1c4929b0b0fd93416989253c27b618e6144a08422e5fdeab3c3fb368442b338d';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent10_five_legacy_crown_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
C,H,Z,G,R,meta,host=source();F=[x for j,x in enumerate(H)if j not in R]+G;used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(Z[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));print('actual Cam coherent five-child topology',T,'material cells',len(R),flush=True)
rows=[]
for d in(0,1):
 new=indexed(Z,G,d);oldF=[x for j,x in enumerate(H)if j not in R];old=indexed(C,oldF,d);hits,t=contact(new,old);outside=[(k,f,vs)for k,f,vs in hits if not set(vs)&set(oldF[f])];hits2,t2=contact(new,new);peer=[(k,f,vs)for k,f,vs in hits2 if not set(vs)&set(G[f])];area=np.linalg.norm(np.cross(new[1][:,1]-new[1][:,0],new[1][:,2]-new[1][:,0]),axis=1);ok=not outside and not peer and min(area)>1e-13;rows.append(dict(diagonal=d,outside_count=len(outside),self_or_peer_count=len(peer),actual_outside_contact_sample=outside[:20],actual_internal_contact_sample=[(int(new[2][k]),f,vs)for k,f,vs in peer[:30]],minimum_double_area_m2=float(min(area)),actual_pair_tests=t+t2,pass_local=bool(ok)));print(d,'pass',ok,'outside',len(outside),'self or peer',len(peer),flush=True)
p=dict(scope='Actual Cam f188 original parent10 five legacy children11,12,19,26,33. Actual coherent source wood exact prior checkpoint. New physical source geometry only, original donor/foliage/global crown/native/temporal held',actual_axes=meta,actual_face_ranges=host,previous_wood_sha256=phash(C),previous_faces_sha256=fhash(H),new_wood_sha256=phash(Z),new_faces_sha256=fhash(F),actual_topology=T,actual_predicate_counts=COUNTERS,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-camellia-parent10-five-legacy-crown-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
