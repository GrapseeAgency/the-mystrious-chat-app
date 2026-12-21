"""Exact R11 pre-modifier collar profile; no Blender or authoring. JSON to stdout."""
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np

BASE="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
if len(sys.argv)!=3 or sys.flags.optimize:
    raise SystemExit("Usage: python shoulder_profile.py EXACT.blend audit_first_leader.py (no -O)")
helper=Path(sys.argv[2])
source=helper.read_bytes()
assert hashlib.sha256(source).hexdigest()==BASE
with contextlib.redirect_stdout(io.StringIO()) as buffer:
    raw={}
    exec(compile(source,"<exact original anatomy reproducer>","exec"),raw)
prior=json.loads(buffer.getvalue())
owner=raw["COLLAR"]
xyz,edges=raw["records"][owner][2:4]
assert xyz.shape==(176,3)
rings=xyz.reshape(8,22,3)
# Ensure same angular slot traces a native edge through every stored course.
native_edges={tuple(sorted(map(int,x))) for x in edges}
assert all((a,a+22) in native_edges for a in range(154))
centers=rings.mean(axis=1)
gaps=np.linalg.norm(np.diff(centers,axis=0),axis=1)
assert np.all(gaps>0)
curves=np.concatenate(([0.],np.cumsum(gaps)))
tang=np.empty((8,3),float); tang[0]=centers[1]-centers[0]; tang[-1]=centers[-1]-centers[-2]
tang[1:-1]=centers[2:]-centers[:-2]
tang/=np.linalg.norm(tang,axis=1,keepdims=True)
rel=rings-centers[:,None,:]
axial=np.einsum("ijk,ik->ij",rel,tang)
plane=rel-axial[...,None]*tang[:,None,:]
r=np.linalg.norm(plane,axis=2)
assert np.min(r)>0
slopes=np.diff(r,axis=0)/gaps[:,None]
bend=np.diff(slopes,axis=0)
ring_i,sector=map(int,np.unravel_index(np.argmax(np.abs(bend)),bend.shape))
seg,j=map(int,np.unravel_index(np.argmax(np.abs(slopes)),slopes.shape))
rm,rx=r.min(axis=1),r.max(axis=1)
rapid=(22*seg+j,22*(seg+1)+j)
turn_strip=[(22*i+sector,22*(i+1)+sector) for i in (ring_i,ring_i+1)]
neighborhood=set(rapid)|{v for e in turn_strip for v in e}
spatial={}
for name in (raw["ROOT"],raw["SCION"]):
    donor=raw["records"][name]
    pass0=raw["alignments"](xyz,edges,donor[2],donor[4],0)
    pass1=raw["alignments"](xyz,edges,donor[2],donor[4],1)
    hit={tuple(sorted(map(int,edges[i]))) for i,_ in pass0.keys()&pass1.keys()}
    assert len(hit)==prior["stored_transverse_sided_contacts"][name]["strict_stable_source_edge_count"]
    spatial[name]={"strongest_slope_edge_intersects":rapid in hit,
                   "strongest_slope_change_strip_edge_contacts":[e for e in turn_strip if e in hit],
                   "contact_edges_sharing_a_vertex_with_either_feature":sum(bool(set(x)&neighborhood) for x in hit)}
# Vertex ring ordering is exact. "Slope" is radial change per centerline distance,
# not face curvature, visual roughness, or comparison to a biological threshold.
def v(a):return np.asarray(a).tolist()
result={
    "scope":"Exact original static cage; plane-projected radial profile only, not native evaluated contact, visible defect, or artist edit.",
    "source_commit":prior["master_commit"],"master_sha256":prior["master_sha256"],
    "authentic_connected_longitudinal_slots":22,"world_placement_changes":0,
    "prior_exact_stored_contacts_unchanged":prior["stored_transverse_sided_contacts"],
    "total_collar_centerline_scene_units":float(curves[-1]),
    "ring_profile":[{"ring_index":i,"course":float(raw["course"][i*22]),
                      "station_scene_units":float(curves[i]),"min_radius_scene_units":float(rm[i]),
                      "max_radius_scene_units":float(rx[i]),"radial_spread_scene_units":float(rx[i]-rm[i]),
                      "max_min_radius_ratio":float(rx[i]/rm[i]),"stored_taper_parameter":float(raw["taper"][i*22]),
                      "min_radius_slot":int(r[i].argmin()),"max_radius_slot":int(r[i].argmax()),
                      "out_of_plane_extent_scene_units":v([axial[i].min(),axial[i].max()])} for i in range(8)],
    "max_absolute_slotwise_radial_slope":{"from_ring":seg,"to_ring":seg+1,"native_slot":j,
                                        "native_vertex_ids":[22*seg+j,22*(seg+1)+j],
                                        "signed_slope":float(slopes[seg,j])},
    "max_absolute_change_of_consecutive_slotwise_slopes":{"three_rings":[ring_i,ring_i+1,ring_i+2],
        "native_slot":sector,"native_vertex_ids":[i*22+sector for i in range(ring_i,ring_i+3)],
        "slopes":v(slopes[ring_i:ring_i+2,sector]),"signed_delta":float(bend[ring_i,sector])},
    "stored_contact_overlap_with_localized_features":spatial,
    "native_or_artwork_claim":False
}
print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
