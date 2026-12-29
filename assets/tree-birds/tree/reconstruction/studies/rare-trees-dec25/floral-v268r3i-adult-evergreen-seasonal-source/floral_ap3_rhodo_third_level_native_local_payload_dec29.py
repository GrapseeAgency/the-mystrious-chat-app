"""Native-ready actual local diagnostic payload only. Does not import bpy,
launch Blender, render, save a master, or claim whole-crown acceptance.
Caller must use real existing Rhodo stock material and authored camera;
complete welded wood includes core; visible foliage scope is exactly ten
qualified local original actors, explicitly NOT the entire f188 crown.
"""
import json,hashlib,numpy as np
from pathlib import Path
from floral_ap3_rhodo_legacy2768_third_level_crown_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def payload():
 p=D/'floral-ap3-rhodo-legacy2768-third-level-crown-f188-dec29-proof.json';assert hashlib.sha256(p.read_bytes()).hexdigest()=='c68fa092cbb9ec3a154bb39e101ddaff16b84435e0c729f40c6c3670ea88c27b';q=json.loads(p.read_text());assert q['pass_local']and not q['native_acceptance'];C,H,Z,G,R,A,T,m=source();F=[x for j,x in enumerate(H)if j not in R]+G;assert phash(Z)==q['new_wood_sha256']and fhash(F)==q['new_faces_sha256']
 p0=D/'floral-ap3-rhodo-two-legacy-living-foliage-v3-f188-dec29-proof.json';assert hashlib.sha256(p0.read_bytes()).hexdigest()=='91a23ea0768c8dc55186497630573c06a8f6f580c14c694604202948030f91e0';a=json.loads(p0.read_text());by={x['name']:x for x in a['actual_actor_rows']};assert a['pass_local']and set(A)==set(by)and all(phash(x['points'])==by[n]['candidate']and fhash(x['faces'])==by[n]['faces']for n,x in A.items());assert phash(T['points'])==m['actual_terminal_actor']['new']and fhash(T['faces'])==m['actual_terminal_actor']['faces'];A=dict(A);A['leaf-3940']=T
 used=sorted({i for face in F for i in face});remap={i:j for j,i in enumerate(used)};faces=[tuple(remap[i]for i in x)for x in F];points=Z[used];assert len(points)==q['actual_topology']['vertices']and len(faces)==q['actual_topology']['faces'];assert all(np.array_equal(points[list(face)],Z[list(orig)])for face,orig in zip(faces,F))
 local=np.concatenate([np.array(x['points'])for x in A.values()]);return dict(scope='Actual original local f188 branch13 subtree and parent11 sibling12; local optical diagnostic only; complete core wood, ten local original actor donors, all other 157 original actors/105 legacy curves NOT delivered here',frame=188,points=points,faces=faces,actual_original_indexed_wood_sha256=q['new_wood_sha256'],actual_native_compacted_wood_sha256=phash(points),actual_native_compacted_faces_sha256=fhash(faces),actors=A,actual_local_actor_bbox_m=[local.min(0).tolist(),local.max(0).tolist()],material_requirement='Use real stock Rhododendron source material payload, no generic material substitution; root must author/verify native scene and optical diagnostic.',native_acceptance=False)
