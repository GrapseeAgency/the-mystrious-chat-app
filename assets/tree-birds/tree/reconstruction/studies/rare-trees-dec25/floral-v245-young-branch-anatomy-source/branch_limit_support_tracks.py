"""Exact real branch-surface native limit tracks, no bpy launch.
The visible/abscission calculation is the already audited V244 actual
limit stencil source. Hidden pre-emergence cage support uses the real
branch radius/depth, not the trunk depth. All visible integer samples
and old body shape times retained. No change to original leader tracks.
"""
from limit_support_track import actual_limit_tracks,sparse_key_coordinates
from plant_graph import depth_fraction,add,mul,sub
def branch_tracks(faces,nodes,axes,frames,coords):
 assert nodes and all(n['source_axis']>0 and n['source_axis']==n['actual_source_parent_face_axis_id']for n in nodes)
 tracks,proof=actual_limit_tracks(faces,nodes,axes,frames,coords)
 for n in nodes:
  a=axes[n['source_axis']];i=n['id'];start=n['emergence_frame']
  out=[]
  for f,p in tracks[i]:
   if f<start:
    q=(0.,0.,0.)
    for j,w in zip(n['triangle_indices'],n['barycentric_weights']):q=add(q,mul(coords[f][j],w))
    r=n['parent_radius_m']*depth_fraction(a,f)
    inner=min(.0018,max(.00010,.016*r));p=sub(q,mul(n['actual_radial_direction'],inner))
   out.append((f,p))
  assert len(out)==proof[i]['source_support_samples']
  tracks[i]=out
 return tracks,proof
def native_branch_limit_tracks(core,skin,nodes,axes):
 frames,coords=sparse_key_coordinates(core,skin.faces,nodes)
 return branch_tracks(skin.faces,nodes,axes,frames,coords)
