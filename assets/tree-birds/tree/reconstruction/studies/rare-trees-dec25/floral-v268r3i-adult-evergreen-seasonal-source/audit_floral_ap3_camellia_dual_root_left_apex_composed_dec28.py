"""Independent source composition of qualified root4, root6, five leaves,
existing apex. No native and no general lifecycle/visual claim."""
import ast,hashlib,json,sys,math,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';assert sha(P)=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6'
names={'triangles','tri_contact','patch_contact','poshash','facehash'};root_nodes=[n for n in ast.parse(P.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert len(root_nodes)==len(names)
# Audit equivalent source actual footprint from original full left-apex actor source.
q=D/'audit_floral_ap3_camellia_existing_left_leaf_rest_dec28.py';assert sha(q)=='8c52dcf381374076113f127a43653837d98549ab3d03ef07b7421e3078919caa'
prefix=q.read_text().split('checks=[]')[0];exec(compile(prefix,str(q)+' exact prior actual actors and original geometry','exec'))
# The previous script defines P differently, restore explicit strict root predicates.
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py'
exec(compile(ast.Module(body=root_nodes,type_ignores=[]),str(P)+' exact prior root strict contact predicates','exec'))
from floral_ap3_juvenile_root_transition_dec28 import topology
from floral_ap3_camellia_shallow_root_crest_v2_dec28 import shallow_crest
from floral_ap3_camellia_root6_compact_aperture_dec28 import compact_skin
from floral_ap3_camellia_dual_root_compact_composed_dec28 import compose_root
from floral_ap3_camellia_left_rest_apex_native_source_dec28 import expected
pins={'floral-ap3-camellia-shallow-root-crest-v2-dec28-proof.json':'1016aa40b446f0f853db366467a6cef197eee3b3cb933e88ea13b1c728f1fbad','floral-ap3-camellia-root6-compact-aperture-dec28-proof.json':'9f3488eae2757d6ed3e57ee1f500352fad814cc7eec8516de4025af22d7f6880','floral-ap3-camellia-left-rest-pointed-apex-composed-dec28-proof.json':'500c1ab8ae389fc570abd5d2db553591dc320cb50187a864cca456942af771fb'}
assert all(sha(D/n)==h and json.loads((D/n).read_text()).get('pass_local',json.loads((D/n).read_text()).get('pass_compose')) for n,h in pins.items())
basal=cfg['base_radius']*depth_fraction(axes[0],115)
r4,_=shallow_crest(skin,raw,115,basal);assert poshash(r4.points)==json.loads((D/list(pins)[0]).read_text())['new_raw_sha256']
c,new,full,restored,bridge,metrics=compose_root(skin,raw,115,basal)
r6=transition(c,full,115,basal);assert poshash(r6.points)==json.loads((D/list(pins)[1]).read_text())['new_raw_sha256']
assert topology(new)==topology(r6)
def facekeys(root):return {tuple(root.points[j]for j in f)for f in root.faces}
A0,A4,A6,A=map(facekeys,(root,r4,r6,new))
# Exact geometry-set union: all unaffected faces shared, each correction exactly
# independent with no extra surface changes or lost original unrelated faces.
removed4=A0-A4;removed6=A0-A6;added4=A4-A0;added6=A6-A0
assert not(removed4&removed6) and not(added4&added6)
assert A==(A0-removed4-removed6)|added4|added6
f4=[f for f in new.faces if tuple(new.points[j]for j in f)in added4];f6=[f for f in new.faces if tuple(new.points[j]for j in f)in added6]
assert len(f4)==len(added4) and len(f6)==len(added6)
# Actual cross interactions between the two changed patch sources only.
cross=[]
for d in(0,1):
 x=patch_contact(new.points,f4,list(enumerate(f6)),d)
 assert not x['outside_face_contact_ids']
 cross.append(dict(diagonal=d,actual_cross_pair_tests=x['outside_pair_tests'],outside_face_contact_ids=x['outside_face_contact_ids']))
# Exact prior actor worlds reconstructed from untouched original skin, mounts,
# donor faces and clocks. Check complete old+new root-change spatial bounds
# against all existing 55 foliage arrays and the original qualified meristem.
exact=expected(E,skin,raw,tracks,sites,M);assert len(exact)==6
patchpoints=np.asarray([v for f in removed4|removed6|added4|added6 for v in f])
lo,hi=patchpoints.min(0),patchpoints.max(0)
def separation(p):
 p=np.asarray(p);return float(np.maximum(p.min(0)-hi,lo-p.max(0)).max())
gaps={str(x['id']):min(separation(x['old']),separation(x['new']))for x in rows}
gaps['main-meristem']=separation(exact['main-meristem']['points'])
# Preserve all source actor arrays and their known contacts: no old/new
# actor can reach any of the original or changed basal surfaces.
assert min(gaps.values())>3e-6
receipt=dict(scope='actual f115 Cam source union of qualified root4+root6 and five left leaves+existing pointed apex; root changes spatially disjoint all actors, no native or full-life',source_sha256=sha(D/'floral_ap3_camellia_dual_root_compact_composed_dec28.py'),audit_sha256=sha(Path(__file__)),prior_pins=pins,actual_raw_sha256=poshash(new.points),actual_faces_sha256=facehash(new.faces),topology=topology(new),original_actor_source_owner_and_clock_exact=True,prior_actor_world_hashes_exact=sorted(exact),actual_all_foliage_actors=len(rows),minimum_basal_actor_box_gap_m=min(gaps.values()),actual_minimum_actor_gap_id=min(gaps,key=gaps.get),root4_removed_faces=len(removed4),root4_added_faces=len(added4),root6_removed_faces=len(removed6),root6_added_faces=len(added6),unchanged_original_coordinate_faces=len(A0-removed4-removed6),cross_checks=cross,pass_compose=True,native_acceptance=False)
o=D/'floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(sha(o),receipt['minimum_basal_actor_box_gap_m'],flush=True)
