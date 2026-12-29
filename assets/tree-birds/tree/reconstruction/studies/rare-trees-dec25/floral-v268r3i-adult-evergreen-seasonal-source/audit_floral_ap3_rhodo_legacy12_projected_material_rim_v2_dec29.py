"""New f188 explicit original legacy axis12 donor mesh, same-date exact core
contact checks both fans. Do not treat as prior held full actor scope or
native stock. Original actual path/radius/clock receipts checked by source."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact','patch_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
from floral_ap3_rhodo_legacy12_projected_material_rim_v2_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,V,G,removed,meta=source();assert np.array_equal(W,V[:len(W)]);H=[f for j,f in enumerate(F)if j not in removed]+G;used=sorted({i for f in H for i in f});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in f)for f in H],(),{},(),{}));print('topology',T,'actual material faces',len(removed),'native child clock',meta['original_clock'],flush=True)
rows=[]
for d in(0,1):
 z=patch_contact(V,G,[(j,f)for j,f in enumerate(F)if j not in removed],d);q=V[np.array([t for f in G for t in triangles(f,d)])];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);ok=not z['outside_face_contact_ids']and not z['self_contacts']and min(area)>1e-13;rows.append(dict(diagonal=d,patch=z,minimum_double_area_m2=float(min(area)),pass_local=bool(ok)));print('diag',d,'pass',ok,z,flush=True)
p=dict(scope='New original native-legacy-axis12 explicit welded source donor at f188, exact live core only; other legacy surfaces and leaves/peer/whole temporal contact held',meta=meta,old=phash(W),old_faces=fhash(F),new=phash(V),new_faces=fhash(H),actual_topology=T,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-legacy12-projected-material-rim-v2-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
