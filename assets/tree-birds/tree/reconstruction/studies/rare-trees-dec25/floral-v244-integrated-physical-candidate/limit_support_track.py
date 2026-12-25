"""Efficient exact physical support source through actual native body growth.
One-level stock smooth-limit geometry, same original phyllotactic source
nodes, real leaf/petiole donors, tissue growth clock and abscission. Sparse
limit stencils are evaluated once per source shape sample; actual between-
key shape interpolation is linear. Resolve the true local triangulated
surface at EVERY visible integer frame, not only adult/control-cage keys.

No bpy launch. Source builder/verifier explicitly passes native KeyBlocks and
topology. The previous source analytical method is pinned imported unchanged.
"""
import bisect,math
from plant_graph import add,sub,mul,norm
from apical_node_plan import seat_from_shape as cage_seat
from subdivided_apical_seats import estimate,ray_quad
from limit_apical_seats import LimitSubdivision

def interpolated_quad(a,b,t):
 return tuple(estimate(p,q,t)for p,q in zip(a,b))
def source_sample(own,corner,uv,rad):
 # Exactly the prior audited stock LIMIT local method, but use the already
 # evaluated/between-key interpolated limit quads. No extra native geometry.
 q=own[corner];u,v=uv;seed=estimate(estimate(q[0],q[1],u),estimate(q[3],q[2],u),v)
 hits=[]
 for diag in (0,1):
  h=ray_quad(seed,rad,q,diag)
  if not h:h=[a for qq in own for a in ray_quad(seed,rad,qq,diag)if abs(a)<.004]
  if not h:raise RuntimeError('source limit skin lost mapped radial face')
  hits.append(min(h,key=abs))
 bark=add(seed,mul(rad,min(hits)))
 width=norm(sub(q[1],q[0]))+norm(sub(q[2],q[3]));inset=min(.00075,.00030+.018*width)
 return sub(bark,mul(rad,inset)),abs(hits[0]-hits[1]),inset

def actual_limit_tracks(faces,nodes,axes,frames,coords):
 """Native-author/verifier-independent shape-provider adapter.
 Each coords[f][vertex] = actual native control KeyBlock xyz, in metres.
 No write here. Candidate visible support keys for each integer emergence
 to abscission inclusive; hidden unborn earlier keys preserve old control
 support, and posthandoff hidden keys retain corrected future skin alignment.
 Exact native leaf/fallen handoff now samples corrected support at drop.
 """
 cc=LimitSubdivision(faces,nodes);frames=list(frames);assert frames==sorted(set(frames))and frames[0]==1 and frames[-1]==720
 tracks={};proof={}
 # Same tessellated target face reused by nearby real nodes. Cache pre-
 # evaluated actual shape-key corners across all source node references.
 exact={}
 def at_face(fi,f):
  k=(fi,f)
  if k not in exact:exact[k]=cc.evaluate_patch(fi,coords[f])
  return exact[k]
 for node in nodes:
  i=node['id'];fi,near,corner,uv,indices=cc.plan[i];rad=tuple(node['actual_radial_direction'])
  start=node['emergence_frame'];drop=node['abscission_frame']
  keep=sorted(set(frames)|set(range(start,drop+1)));track=[];dmax=0.;minin=1.;maxin=0.
  for f in keep:
   if f<start:
    # Invisible pre-emergence only; original source cage anchors remain.
    assert f in coords;q,_,_=cage_seat(node,coords[f],axes,f)
   else:
    a=frames[bisect.bisect_right(frames,f)-1];b=frames[bisect.bisect_left(frames,f)]
    t=(f-a)/(b-a)if a!=b else 0.
    oa=at_face(fi,a);ob=at_face(fi,b)
    own=oa if a==b else [interpolated_quad(p,q,t)for p,q in zip(oa,ob)]
    q,d,inset=source_sample(own,corner,uv,rad);dmax=max(dmax,d);minin=min(minin,inset);maxin=max(maxin,inset)
   track.append((f,q))
  assert all(math.isfinite(x)for f,q in track for x in q) and len(track)==len(keep) and start in keep and drop in keep
  tracks[i]=track;proof[i]=dict(source_support_samples=len(track),first_visible_source_frame=start,source_handoff_frame=drop,minimum_local_true_bark_inset_m=minin,maximum_local_true_bark_inset_m=maxin,maximum_two_native_diagonal_disagreement_m=dmax)
 return tracks,proof

def sparse_key_coordinates(core,faces,nodes):
 # Native RNA source adapter: only needed physical local vertices retained
 # from each actual stock Blender coordinate sample. No full mesh copy,
 # evaluated dependency-graph or rendering sweep.
 cc=LimitSubdivision(faces,nodes);indices=cc.indices;del cc
 mod=core.modifiers['Continuous bark and collar surface refinement']
 assert mod.subdivision_type=='CATMULL_CLARK'and mod.levels==mod.render_levels==1 and mod.use_limit_surface and len(core.modifiers)==1
 assert not any(a.name in ('crease_edge','crease_vert') for a in core.data.attributes)
 keys=core.data.shape_keys.key_blocks;frames=list(core['shape_source_frames'])
 assert frames==sorted(set(frames))and frames[0]==1 and frames[-1]==720 and len(keys)==len(frames)
 coords={}
 for f in frames:
  k=keys[0 if f==1 else 'Cambial tissue growth frame %04d'%f]
  coords[f]={i:tuple(k.data[i].co)for i in indices}
 return frames,coords
def native_limit_tracks(core,skin,nodes,axes):
 faces=skin.faces
 # Actual authored core geometry uses the exact source face topology, no
 # substituted mesh or controller. Independent earlier reopened checks
 # already verify all original source body polygons and shape keys.
 frames,coords=sparse_key_coordinates(core,faces,nodes)
 return actual_limit_tracks(faces,nodes,axes,frames,coords)
