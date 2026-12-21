"""Project the exact stored two-donor crossing evidence into a conservative edit exclusion.
python protected_collar_mask.py EXACT.blend ORIGINAL_AUDIT.py SHOULDER_RECEIPT.json
Zero-based indices, exact original stored collar topology ONLY. Stdout JSON.
"""
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
PROFILE="ae76595af5edf236eb5b3892b68a805de4cdacbbb6fe37aff9eb06a116ca4f8d"

def digest(x):return hashlib.sha256(x).hexdigest()

def canonical(x):return json.dumps(x,separators=(",",":"),sort_keys=True,allow_nan=False).encode()

if len(sys.argv)!=4 or sys.flags.optimize:
    raise SystemExit(__doc__)
source=Path(sys.argv[2]).read_bytes()
profile_bytes=Path(sys.argv[3]).read_bytes()
assert digest(source)==AUDIT and digest(profile_bytes)==PROFILE
profile=json.loads(profile_bytes)
g={}
with contextlib.redirect_stdout(io.StringIO()) as receipt:
    exec(compile(source,"<pinned stored-cage audit>","exec"),g)
older=json.loads(receipt.getvalue())
assert profile["master_sha256"]==older["master_sha256"]
assert profile["prior_exact_stored_contacts_unchanged"]==older["stored_transverse_sided_contacts"]
collar=g["records"][g["COLLAR"]]
xyz,edges,faces=collar[2:5]
edge_keys=[tuple(sorted(map(int,e))) for e in edges]
by_endpoints={e:i for i,e in enumerate(edge_keys)}
assert len(xyz)==176 and len(faces)==156 and len(by_endpoints)==len(edge_keys)==330
mesh_faces=[tuple(map(int,f)) for f in faces]
seeds={}
for name in (g["ROOT"],g["SCION"]):
    donor=g["records"][name]
    a=g["alignments"](xyz,edges,donor[2],donor[4],0)
    b=g["alignments"](xyz,edges,donor[2],donor[4],1)
    same=sorted(a.keys()&b.keys())
    assert digest(canonical(same))==older["stored_transverse_sided_contacts"][name]["edge_face_pairs_sha256"]
    seeds[name]={i for i,_ in same}
contact=set.union(*seeds.values())
p=profile["max_absolute_slotwise_radial_slope"]["native_vertex_ids"]
q=profile["max_absolute_change_of_consecutive_slotwise_slopes"]["native_vertex_ids"]
profile_edges={by_endpoints[tuple(sorted(x))] for x in (p,q[:2],q[1:])}
# Protect the measured growth transition as well as both observed contact sets.
seed=contact|profile_edges
seed_vertices={v for i in seed for v in edge_keys[i]}
# Complete all faces incident to any seed endpoint, then freeze every vertex
# of those faces and every edge touching any frozen vertex. An artist must not
# move an endpoint indirectly through adjacent faces, smooth weights or topology.
face_band={i for i,f in enumerate(mesh_faces) if set(f)&seed_vertices}
frozen_vertices={v for i in face_band for v in mesh_faces[i]}
frozen_edges={i for i,e in enumerate(edge_keys) if set(e)&frozen_vertices}
assert seed<=frozen_edges and seed_vertices<=frozen_vertices
out={
    "scope":"Proposed pre-modifier exclusion only. Unlisted IDs are not a native free patch or editable allowance.",
    "source_commit":older["master_commit"],"master_sha256":older["master_sha256"],
    "original_collar_object":g["COLLAR"],"edge_ids_are":"zero-based stored Blender edge list indices, before modifiers",
    "stored_vertex_edge_face_counts":[176,330,156],
    "ordered_original_edge_endpoint_table_sha256":digest(canonical(edge_keys)),
    "donor_contact_edge_ids":{n:sorted(xs) for n,xs in seeds.items()},
    "both_donor_contact_edge_ids":sorted(set.intersection(*seeds.values())),
    "raw_profile_feature_edge_ids":sorted(profile_edges),
    "excluded_edge_ids":sorted(frozen_edges),
    "excluded_vertex_ids":sorted(frozen_vertices),
    "seed_one_ring_face_ids":sorted(face_band),
    "counts":{"contact_union_edges":len(contact),"protected_seed_edges":len(seed),"excluded_edges":len(frozen_edges),
              "excluded_vertices":len(frozen_vertices),"seed_one_ring_faces":len(face_band),
              "unclassified_edges_not_an_edit_allowance":len(edges)-len(frozen_edges)},
    "limitations":"Stored transverse intersections only; does not detect tangency or reconstruct evaluated contact. Reject any remeshed/reordered topology without mapping, preserve PROTECTED geometry and data under a later independently verified native edit.",
    "native_or_edit_performed":False
}
print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
