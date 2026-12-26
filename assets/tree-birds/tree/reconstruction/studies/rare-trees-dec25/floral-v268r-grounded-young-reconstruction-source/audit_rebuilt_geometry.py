"""Pure source geometry audit. Does not invoke Blender, read native bytes,
claim optics or import bpy. Actual Skin vertex/timing evaluation, using
both possible true source terrain quad triangulations. Scope explicitly
includes sample-only grade measurements, not native ray/triangle tests.
"""
import argparse, hashlib, json, sys, math
from pathlib import Path
D=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path)
 p.add_argument('--species',required=True,choices=('rhododendron-arboreum','camellia-japonica'))
 p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 E=a.engine.resolve();ref=json.loads((D/'prepared-source-hashes.json').read_text())
 for name,pin in ref['prepared_source_sha256'].items():
  if sha(E/name)!=pin:raise SystemExit('actual reconstructed engine pin mismatch: '+name)
 if a.output.exists():raise SystemExit('new evidence path only')
 sys.path.insert(0,str(E))
 import plant_graph as pg
 import vascular_skin_final as engine
 from root_refinement import RootTerrain
 from surface_floor import MeshGrade
 from animation_plan import flower_schedule,pioneer_rows,scale_rows
 import numpy as np
 assert 'bpy' not in sys.modules
 c,axes,sites=pg.graph(a.species);_,prior_axes,prior_sites=pg.source_graph(a.species)
 g=pg.metric_graph_proof(a.species)
 terrain=RootTerrain(c,axes);grid=terrain.grid()
 grade=MeshGrade(grid,[(x,y,terrain.height(x,y)) for x in grid for y in grid])
 rho=a.species.startswith('rhodo')
 old_schedules=[flower_schedule(s,rho) for s in prior_sites if s['flower']]
 current_schedules=[flower_schedule(s,rho) for s in sites if s['flower']]
 assert len(old_schedules)==len(current_schedules)
 oldclock=engine.length_fraction,engine.depth_fraction
 def new_measure(skin,pts,f):
  descriptors=np.array(skin.descriptors);Q=np.array(pts)
  ids=[i.id for i in skin.axes if i.kind=='root'];ri=np.isin(descriptors[:,0],ids)
  R=Q[ri];grade_pairs=np.array([grade.pair(x,y) for x,y,z in R])
  exposure=R[:,2]-grade_pairs[:,0];visible=R[exposure>0.]
  radii=np.linalg.norm(visible[:,:2],axis=1)
  ends=[]
  for axis in ids:
   sel=(descriptors[:,0]==axis)&(descriptors[:,1]==len(skin.plans[axis]['us'])-1)
   T=Q[sel];assert len(T)==skin.plans[axis]['n']
   gap=[z-grade.pair(x,y)[0] for x,y,z in T]
   ends.append(dict(axis=axis,terminal_ring_count=len(T),max_terminal_ring_gap_m=max(gap),min_terminal_ring_gap_m=min(gap)))
  new_ids=[x.id for x in skin.axes[len(prior_axes):]]
  branches=[]
  for axis in new_ids:
   assert axis in skin.plans and axis in skin.holes
   face_ids=[j for j,i in enumerate(skin.face_axis) if i==axis]
   sel=descriptors[:,0]==axis
   P=Q[sel]
   area=[]
   # Stable native input surface triangulation, both coarse original quad
   # diagonals are independent. Small unformed frontier faces are excluded
   # from any claim of developed active skin.
   for face_id in face_ids:
    face=skin.faces[face_id]
    if len(face)==3:
     p0,p1,p2=Q[list(face)];area.append(np.linalg.norm(np.cross(p1-p0,p2-p0))*.5)
    elif len(face)==4:
     v=Q[list(face)];p0,p1,p2,p3=v
     area.extend(float(np.linalg.norm(np.cross(v[j]-v[i],v[k]-v[i]))*.5) for i,j,k in ((0,1,2),(0,2,3),(0,1,3),(1,2,3)))
   branches.append(dict(axis=axis,real_welded_junction=True,
    actual_source_face_count=len(face_ids),actual_axis_point_count=len(P),
    actual_source_triangles_nonzero_area_at_float64=int(sum(x>1e-18 for x in area)),
    actual_source_triangle_samples=len(area),
    max_world_z_m=float(P[:,2].max()),min_world_z_m=float(P[:,2].min())))
  return dict(frame=f,trunk_max_z_m=float(Q[descriptors[:,0]==0,2].max()),
   root_max_above_lower_grade_m=float(exposure.max()),
   root_max_visible_radius_m=float(radii.max()) if len(radii) else 0.,
   root_terminal_rings=ends,new_true_wood_branch_source_geometry=branches)
 engine.length_fraction=pg.prev.length_fraction;engine.depth_fraction=pg.prev.depth_fraction
 old=engine.Skin(c,prior_axes,a.species)
 old115=new_measure(old,old.positions(115),115)
 engine.length_fraction,engine.depth_fraction=oldclock
 skin=engine.Skin(c,axes,a.species)
 assert skin.proof['fallback_overlapping_collars']==0 and skin.proof['orientation_errors']==0 and skin.proof['connected_components']==1
 frames=(1,36,65,85,100,115,140,180,205,235,258,365,720)
 rows=[];previous_h=-math.inf
 for f in frames:
  r=new_measure(skin,skin.positions(f),f)
  assert r['trunk_max_z_m']>=previous_h-1e-4
  previous_h=r['trunk_max_z_m'];rows.append(r)
  print(a.species,'frame',f,'leader',r['trunk_max_z_m'],'root max gap',max(x['max_terminal_ring_gap_m'] for x in r['root_terminal_rings']),flush=True)
 cur115=next(r for r in rows if r['frame']==115)
 assert cur115['trunk_max_z_m']<old115['trunk_max_z_m']*.59
 assert cur115['root_max_visible_radius_m']<old115['root_max_visible_radius_m']
 assert cur115['root_max_above_lower_grade_m']<old115['root_max_above_lower_grade_m']
 assert all(x['max_terminal_ring_gap_m']<0 for x in cur115['root_terminal_rings'])
 # Record any source-stage distal tip not buried, rather than falsely
 # labeling the entire lifespan accepted. Candidate native held if needed.
 holds=[dict(frame=r['frame'],axis=x['axis'],source_tip_gap_m=x['max_terminal_ring_gap_m']) for r in rows for x in r['root_terminal_rings'] if x['max_terminal_ring_gap_m']>1e-5]
 proof=dict(scope='Pure actual source Skin vertex and terrain samples plus exact graph/clock identity; no native/optical/physical-device claim.',
   actual_species=a.species,engine_sha256=ref['prepared_source_sha256'],
   actual_graph_proof=g,actual_reconstructed_integrated_welded_topology=skin.proof,
   actual_old_source_f115=old115,actual_new_source_f115=cur115,actual_new_source_age_samples=rows,
   sampled_new_distal_root_grade_hold=holds,
   all_sampled_root_terminal_rings_below_source_lower_grade=(not holds),
   flower_schedules_exact_equal_count=sum(x==y for x,y in zip(old_schedules,current_schedules)),
   flower_schedule_total=len(current_schedules),
   source_only=True,native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 print('SEALED PURE SOURCE',sha(a.output),a.output.stat().st_size,'holds',len(holds),flush=True)
if __name__=='__main__':main()
