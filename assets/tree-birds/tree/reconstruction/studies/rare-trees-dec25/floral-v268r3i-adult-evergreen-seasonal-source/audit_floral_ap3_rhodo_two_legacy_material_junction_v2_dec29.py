"""Coherent f188 original Rhodo parent11 physical laterals12+13. Actual
original child path/clock/radii exact, one consistent core and separate
real material apertures, both candidates' entire physical patches compared
jointly. Prior axis12 source PASS preserved; peer/core scope limited to
these two legacy branches, all other legacy surfaces and foliage held."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact','patch_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
from floral_ap3_rhodo_multi_legacy_projected_rim_dec29 import source
from floral_ap3_rhodo_legacy12_projected_material_rim_v2_dec29 import source as exact12
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
W,F,V,G,removed,meta=exact12();prior=json.load(open(D/'floral-ap3-rhodo-legacy12-projected-material-rim-v2-f188-dec29-proof.json'));assert prior['pass_local'] and phash(W)==prior['old']and fhash(F)==prior['old_faces'] and phash(V)==prior['new']and fhash([f for j,f in enumerate(F)if j not in removed]+G)==prior['new_faces'],'direct existing qualified axis12 exact indexed geometry required'
W2,F2,V2,G2,removed2,meta2=source(13);assert np.array_equal(W,W2)and F==F2 and not (removed&removed2)and np.array_equal(W,V[:len(W)])and np.array_equal(W,V2[:len(W)])
# Existing qualified axis12 surface and material annulus kept byte-exact.
# Same original vertex prefix, add new axis13 vertices once; remap only
# those new indices. Actual parent material apertures may not overlap.
base=len(W);shift=len(V)-base;C=np.concatenate((V,V2[base:]));J=G+[tuple(i if i<base else i+shift for i in f)for f in G2];R=removed|removed2;H=[f for j,f in enumerate(F)if j not in R]+J;used=sorted({i for f in H for i in f});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(C[used]),[tuple(remap[i]for i in f)for f in H],(),{},(),{}));print('combined topology',T,'parent aperture faces',len(removed),len(removed2),'clocks',meta['original_clock'],meta2['original_clock'],flush=True)
rows=[]
for d in(0,1):
 z=patch_contact(C,J,[(j,f)for j,f in enumerate(F)if j not in R],d);q=C[np.array([t for f in J for t in triangles(f,d)])];area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);ok=not z['outside_face_contact_ids']and not z['self_contacts']and min(area)>1e-13;rows.append(dict(diagonal=d,combined_patch=z,minimum_double_area_m2=float(min(area)),pass_local=bool(ok)));print('diag',d,'pass',ok,z,flush=True)
p=dict(scope='Actual original legacy axis12+13 same material parent11 at f188; same-date combined physical core/peer geometry check only, other legacy surfaces, leaf and temporality held',actual_source_axes=[meta,meta2],original_core_world_sha256=phash(W),original_core_faces_sha256=fhash(F),qualified_axis12_world_sha256=prior['new'],qualified_axis12_faces_sha256=prior['new_faces'],combined_world_sha256=phash(C),combined_faces_sha256=fhash(H),actual_topology=T,checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False);o=D/'floral-ap3-rhodo-two-legacy-material-junction-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
