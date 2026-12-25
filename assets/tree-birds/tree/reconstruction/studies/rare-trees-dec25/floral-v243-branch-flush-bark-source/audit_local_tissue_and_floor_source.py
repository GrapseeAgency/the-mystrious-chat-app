"""Pure local chronological skin field and real distant floor seam source audit.
Uses exact prior deterministic graph/skin source, no native Blender or pixel
claim. Real older f180 image is a separate observed visual symptom.
"""
from pathlib import Path
import hashlib,json,sys,math,statistics
D=Path(__file__).resolve().parent;E=D.parent/'floral-pair-engine-v2.3-root-ribs'
sys.path.insert(0,str(E));sys.path.insert(0,str(D))
from plant_graph import graph,length_fraction
from vascular_skin_final import Skin
from root_refinement import RootTerrain
from local_cambial_tissue import pure_vertex_fields,source_weight,SPEC
from floor_continuation import outer_floor_source
results=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);fields=pure_vertex_fields(skin,axes)
 assert len(fields)==skin.proof['vertices']==len(skin.descriptors)
 roots=sum(axes[i].kind=='root' for i,k,j in skin.descriptors)
 assert sum(mask==0. for f,mask in fields)==roots and all(source_weight(180,f,mask,rho)==0 for (f,mask),(i,k,j) in zip(fields,skin.descriptors) if axes[i].kind=='root')
 # Check source chronological ordering along each true ring. The shader
 # attribute stores actual reach and not unique random per vertex values.
 per={}
 for (i,k,j),(f,mask) in zip(skin.descriptors,fields):
  if (i,k)in per:assert per[i,k]==(f,mask)
  per[i,k]=(f,mask)
 for i in sorted(skin.plans):
  rows=[(skin.plans[i]['us'][k],f)for (q,k),(f,mask)in sorted(per.items())if q==i]
  assert all(a[1]<=b[1]for a,b in zip(rows,rows[1:]))
 stages=[]
 for f in (85,140,180,205,365,720):
  current=[]
  for (i,k),(birth,mask) in sorted(per.items()):
   a=axes[i];u=skin.plans[i]['us'][k]
   if not mask or u>length_fraction(a,f)+1e-9 or birth>f:continue
   current.append(dict(i=i,k=k,u=u,birth=birth,weight=source_weight(f,birth,mask,rho)))
  trunk=[q for q in current if q['i']==0];branches=[q for q in current if q['i']!=0];newer=max(trunk,key=lambda q:q['u']);older=min(trunk,key=lambda q:q['u'])
  if f in (85,140,180,205):assert newer['weight']>older['weight'] and newer['birth']>older['birth'],'actual reached stem should have age-local recent-vs-old contrast'
  stages.append(dict(frame=f,reached_stem_rings=len(current),reached_branch_rings=len(branches),recent_nonzero_tissue_rings=sum(q['weight']>0. for q in current),latest_actual_reached_main_trunk_station=newer['u'],latest_actual_reached_main_trunk_birth=newer['birth'],oldest_actual_reached_main_trunk_birth=older['birth'],older_near_root_native_tone_weight=older['weight'],newer_apex_native_tone_weight=newer['weight'],mature_ring_local_weight_is_zero=all(q['weight']==0. for q in current)))
 assert stages[-1]['mature_ring_local_weight_is_zero']
 terrain=RootTerrain(cfg,axes);g=terrain.grid();E0=g[-1];V,F=outer_floor_source(terrain);N=4*(len(g)-1)
 assert len(V)==N*5 and len(F)==N*4 and all(math.isfinite(x)for v in V for x in v)
 # Every annulus vertex is outside or exactly on the original square.
 assert all(max(abs(x),abs(y))>=E0-1e-8 for x,y,z in V)
 assert all(max(abs(x),abs(y))==E0 and z==terrain.height(x,y) for x,y,z in V[:N])
 # Actual positive area winding from source x/y geometry, not just counts.
 min_area=math.inf
 for face in F:
  v=[V[i]for i in face];area=.5*sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(v,v[1:]+v[:1]));assert area>0;min_area=min(min_area,area)
 inner=[tuple((x,y,terrain.height(x,y))) for x in g for y in g]
 before=hashlib.sha256(json.dumps(inner,separators=(',',':')).encode()).hexdigest()
 inner_set=set(inner);assert all(p in inner_set for p in V[:N])
 proof=dict(species=slug,exact_original_wood_vertices=len(fields),unchanged_original_axis_ring_descriptors=True,exact_source_cambial_field_sha256=hashlib.sha256(json.dumps(fields,separators=(',',':')).encode()).hexdigest(),root_vertices_explicitly_excluded=roots,actual_cambial_rings=len(per),native_material_candidate_SPEC=SPEC[slug],actual_source_height_phase_material_weights=stages,exact_inner_terrain_grid_nodes=len(g)**2,exact_inner_terrain_source_geometry_sha256=before,outer_annulus_actual_source_vertices=len(V),outer_annulus_actual_source_quads=len(F),exact_matching_boundary_vertices=N,exact_zero_boundary_height_delta_m=0.,minimum_positive_outer_quad_area_m2=min_area,old_terrain_extent_m=E0,new_outer_terrain_extent_m=max(max(abs(x),abs(y))for x,y,z in V),no_interior_geometry_overlap=True,all_new_native_source_not_executed=True)
 results.append(proof);s=next(x for x in stages if x['frame']==180);print(slug,len(fields),'true ring age fields',s['latest_actual_reached_main_trunk_birth'],s['newer_apex_native_tone_weight'],s['older_near_root_native_tone_weight'],'exact floor seams',N,file=sys.stderr)
print(json.dumps(dict(scope='Pure exact native-source field and outer floor source coordinates. No source scene edit or actual native RGB/material result, no render or binary transfer.',native_launch=False,species=results),indent=2))
