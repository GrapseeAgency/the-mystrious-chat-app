"""Independent V2.1 Camellia stock reopen: editable welded anatomy, season-specific
closed/emerging/open corolla cohorts and actual petal
surface evaluation only. Read-only; no renders or source save.
"""
import bpy,sys,json,hashlib,argparse,math,collections
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
from plant_graph import graph,SPECIES,length_fraction,depth_fraction,ArcPath
from vascular_skin import Skin
from native_anatomy import shape_frames
from animation_plan import flower_schedule
from graph_text_codec import encode_graph,check_stored_graph
from phenology_verify_plan import WITNESS_FRAMES,TOL,tracks,expected_at,cohort_counts,discrete,verify_progression,endpoints
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(a.input)
assert hashlib.sha256(source.read_bytes()).hexdigest()==a.sha256
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene;slug=next(k for k,c in SPECIES.items() if c['taxon']==s['taxon']);rho=slug.startswith('rhodo')
assert slug=='camellia-japonica' and not rho
cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
# Recompute the complete deterministic graph with the pinned author codec,
# then verify the exact canonical data actually stored in native Blender Text.
expected_document,expected_graph_proof=encode_graph(cfg,axes,sites);del expected_document
stored_text=bpy.data.texts['Living tree axial graph.json'].as_string()
assert check_stored_graph(stored_text,expected_graph_proof)==s['canonical_axial_graph_sha256']
stored=json.loads(stored_text);del stored_text
assert len(stored['axes'])==len(axes) and len(stored['sites'])==len(sites)
for a0,b in zip(axes,stored['axes']):
 assert a0.id==b['id'] and a0.parent==b['parent'] and a0.kind==b['kind'] and a0.birth==b['birth'] and a0.end==b['end']
 assert max(math.dist(p,q) for p,q in zip(a0.points,b['points']))<2e-6
wo=sorted([o for o in s.objects if 'axis_id' in o],key=lambda o:o['axis_id']);fol=[o for o in s.objects if o.name.startswith('Evergreen leaf cohort')];pi=[o for o in s.objects if o.name.startswith('Juvenile pioneer foliage')]
bl=[o for o in s.objects if o.name.startswith('Open flower')];bd=[o for o in s.objects if o.name.startswith('Resting bud')];fr=[o for o in s.objects if o.name.startswith('Fruit capsule')]
assert len(wo)==len(axes) and len(fol)==sum(not x.get('interim',False) for x in sites) and len(pi)==sum(x.get('interim',False) for x in sites)
assert len(bl)==len(bd)==len(fr)==sum(x['flower'] for x in sites)
for o,g in zip(wo,axes):
 assert o['axis_id']==g.id and o['parent_axis']==g.parent and abs(o['arc_station']-g.station)<1e-6
 pts=o.data.splines[0].points;assert len(pts)==len(g.points) and max(math.dist(tuple(v.co)[:3],q) for v,q in zip(pts,g.points))<2e-6
 assert o.data.animation_data.action and o.data.materials
 assert bool(o.hide_render)==(g.id in skin.plans) and bool(o.hide_viewport)==(g.id in skin.plans)
 if g.order>=1:
  assert o.data.use_map_taper and o.data.taper_radius_mode=='MULTIPLY' and o.data.taper_object.name.startswith('Mapped distal growth taper')
seats=sorted([o for o in s.objects if o.name.startswith('Shoot seat ')],key=lambda o:int(o.name.split()[2]));assert len(seats)==len(sites)
for o,g in zip(seats,sites):
 assert math.dist(tuple(o.location),g['point'])<2e-6 and o['parent_axis_id']==g['axis'] and o.animation_data and o.animation_data.action
 assert 0<=o['wind_phase_slot']<48
core=s.objects['Connected cambial wood | roots and scaffold'];assert core and not core.hide_render and core.type=='MESH';m=core.data
assert core['integrated_axis_count']==skin.proof['integrated_axes'] and core['welded_child_junctions']==skin.proof['welded_child_junctions']
assert len(m.vertices)==skin.proof['vertices'] and len(m.polygons)==skin.proof['faces']
assert [tuple(poly.vertices) for poly in m.polygons]==skin.faces
axis_attr=m.attributes['source_axis_id'];assert [v.value for v in axis_attr.data]==[i for i,k,j in skin.descriptors]
sub=core.modifiers.get('Continuous bark and collar surface refinement');assert sub and sub.type=='SUBSURF' and sub.levels==sub.render_levels==1
keys=m.shape_keys;frames=shape_frames();assert len(keys.key_blocks)==len(frames) and keys.animation_data and keys.animation_data.action
assert list(core['shape_source_frames'])==frames
# Check actual native shape coordinates independently from the static mesh topology.
shape_evidence={}
for f in (1,85,180,365,720):
 k=keys.key_blocks[0 if f==1 else 'Cambial tissue growth frame %04d'%f];pts=skin.positions(f)
 err=max(math.dist(tuple(a0.co),q) for a0,q in zip(k.data,pts));assert err<3e-6
 s.frame_set(f);bpy.context.view_layer.update()
 active=sum(v.value>.999 for v in keys.key_blocks[1:]);assert active==(0 if f==1 else 1)
 if f!=1:assert k.value>.999
 shape_evidence[str(f)]=dict(max_native_shape_vertex_error_m=err,native_key_value=float(k.value),active_non_basis_shapes=active,vertex_count=len(k.data))
# A real evaluated Catmull–Clark skin is still one closed, connected wood shell.
s.frame_set(365);bpy.context.view_layer.update();co=core.evaluated_get(bpy.context.evaluated_depsgraph_get());me=co.to_mesh()
try:
 edges=collections.Counter();neighbors=collections.defaultdict(set)
 for poly in me.polygons:
  loop=tuple(poly.vertices)
  for aa,bb in zip(loop,loop[1:]+loop[:1]):edges[tuple(sorted((aa,bb)))]+=1;neighbors[aa].add(bb);neighbors[bb].add(aa)
 assert all(v==2 for v in edges.values());seen={0};todo=[0]
 while todo:
  u=todo.pop()
  for q in neighbors[u]-seen:seen.add(q);todo.append(q)
 assert len(seen)==len(me.vertices) and len(me.vertices)-len(edges)+len(me.polygons)==2
 root_eval=dict(vertices=len(me.vertices),faces=len(me.polygons),edges=len(edges),boundary_edges=0,connected_components=1,lowest_visible_wood_z_m=min(v.co.z for v in me.vertices));assert root_eval['lowest_visible_wood_z_m']<0
finally:co.to_mesh_clear()
# Real corolla geometry modifier: all flowers share a topology-aware field, not
# tiny scaled copies of a wholly open blossom. Read actual before/after vertices.
for o in bl:
 mod=o.modifiers.get('Botanical petal unfold');assert mod and mod.type=='NODES' and mod.node_group and o.get('native_corolla_morph')
 data=o.data;assert data.get('true_morph_vertex_count',0)>0 and data.attributes.get('closed_bud_position')
 assert o.animation_data and o.animation_data.action and any('Botanical petal unfold' in fc.data_path for fc in o.animation_data.action.fcurves)
flower=min(bl,key=lambda o:flower_schedule(sites[int(o.name.split()[-1])],rho)[0]);site=sites[int(flower.name.split()[-1])];start,peak,*_=flower_schedule(site,rho)
opening={}
for f in (start+5,peak):
 s.frame_set(f);bpy.context.view_layer.update();eo=flower.evaluated_get(bpy.context.evaluated_depsgraph_get());mod=eo.modifiers.get('Botanical petal unfold');frac=float(mod[flower['corolla_open_socket']]);assert 0<=frac<=1.0001
 ev=eo.to_mesh();src=flower.data;closed=src.attributes['closed_bud_position'].data
 try:
  assert len(ev.vertices)==len(src.vertices)==len(closed)
  err=max((v.co-(b.vector+(o.co-b.vector)*frac)).length for v,o,b in zip(ev.vertices,src.vertices,closed));assert err<3e-6
  different=sum((o.co-b.vector).length>1e-6 for o,b in zip(src.vertices,closed));assert different>0
  opening[str(f)]=dict(actual_modifier_open_fraction=frac,evaluated_shape_error_m=err,authored_corolla_vertex_differences=different,actual_geometry_vertex_count=len(ev.vertices))
 finally:eo.to_mesh_clear()
assert opening[str(start+5)]['actual_modifier_open_fraction']<.5 and opening[str(peak)]['actual_modifier_open_fraction']>.98
# Evergreen adult / staggered bloom / fruit / winter / rebloom are real data
# states, not proof of rendered pictures or photorealism.
states={}
by_index=lambda objects:{int(o.name.split()[-1]):o for o in objects}
flowers=by_index(bl);buds=by_index(bd);fruits=by_index(fr)
assert len(flowers)==len(bl) and len(buds)==len(bd) and len(fruits)==len(fr)
expected_tracks=tracks(sites);assert set(flowers)==set(buds)==set(fruits)==set(expected_tracks)
season_cohorts={};geometry_witnesses={};early,late=endpoints(sites)
for f in (1,85,180,365,390,533,*WITNESS_FRAMES):
 s.frame_set(f);bpy.context.view_layer.update();state=dict(trunk_fraction=length_fraction(axes[0],f),trunk_radius_factor=depth_fraction(axes[0],f),evergreen_cohorts=sum(o.scale.x>.85 for o in fol),pioneer_leaves=sum(o.scale.x>.45 for o in pi),open_corolla_instances=sum(o.scale.x>.60 for o in bl),resting_buds=sum(o.scale.x>.4 for o in bd),fruit=sum(o.scale.x>.3 for o in fr),visible_minor_axes=sum(o.data.bevel_factor_end>.999 for o in wo if not o.hide_render))
 if f==1:assert state['open_corolla_instances']==0 and state['trunk_fraction']<.03
 if f==180:assert state['pioneer_leaves']>20
 if f>=365:assert state['evergreen_cohorts']>=.90*len(fol) and state['visible_minor_axes']==len(axes)-skin.proof['integrated_axes']
 if f==(407 if rho else 390):assert state['open_corolla_instances']>len(bl)*.35
 if f==533:assert state['fruit']>0 and state['open_corolla_instances']==0
 if f in WITNESS_FRAMES:
  # Compare every actual native scene object and evaluated modifier channel with
  # its own immutable site schedule, not one representative frame or aggregate.
  dg=bpy.context.evaluated_depsgraph_get();pred=expected_at(expected_tracks,f);actual={};max_error=[0.,0.,0.,0.]
  for i in pred:
   bb=buds[i].evaluated_get(dg);cc=flowers[i].evaluated_get(dg);rr=fruits[i].evaluated_get(dg)
   mm=cc.modifiers['Botanical petal unfold'];fraction=float(mm[flowers[i]['corolla_open_socket']])
   v=(float(bb.scale.x),float(cc.scale.x),float(rr.scale.x),fraction);actual[i]=v
   for j in range(4):max_error[j]=max(max_error[j],abs(v[j]-pred[i][j]))
  assert max(max_error)<TOL,('actual evaluated schedule differs',f,max_error)
  seen=cohort_counts(actual.values());wanted=cohort_counts(pred.values());assert discrete(seen)==discrete(wanted),('actual cohort census differs',f,seen,wanted)
  assert abs(seen['max_actual_open_fraction']-wanted['max_actual_open_fraction'])<TOL
  assert state['resting_buds']==seen['visible_protective_buds'] and state['open_corolla_instances']==seen['enlarged_corolla_sites']
  season_cohorts[str(f)]=dict(**seen,complete_per_site_native_comparison=True,max_native_track_errors=max_error,expected_source_counts=wanted)
  # At the critical winter transition, compare actual folded/partially emerging
  # and closed tissue geometry to the authored per-vertex morph in the native
  # evaluated mesh, and later the same source geometry fully blooming.
  if f in (648,720):
   witnesses={}
   for i,label in ((early,'early_return'),(late,'later_return')):
    obj=flowers[i];eo=obj.evaluated_get(dg);ev=eo.to_mesh();src=obj.data;closed=src.attributes['closed_bud_position'].data;frac=actual[i][3]
    try:
     assert len(ev.vertices)==len(src.vertices)==len(closed)
     mx=max((v.co-(b.vector+(o.co-b.vector)*frac)).length for v,o,b in zip(ev.vertices,src.vertices,closed));assert mx<3e-6
     n=sum((o.co-b.vector).length>1e-6 for o,b in zip(src.vertices,closed));assert n>0
     witnesses[label]=dict(site_index=i,actual_geometry_open_fraction=frac,max_vertex_morph_error_m=mx,vertices=len(ev.vertices),moving_authored_vertices=n,visible_protective_bud_scale=actual[i][0],native_corolla_scale=actual[i][1])
    finally:eo.to_mesh_clear()
   geometry_witnesses[str(f)]=witnesses
 states[str(f)]=state
verify_progression(season_cohorts)
assert .05<geometry_witnesses['648']['early_return']['actual_geometry_open_fraction']<.55
assert geometry_witnesses['648']['later_return']['actual_geometry_open_fraction']<=TOL
assert all(w['actual_geometry_open_fraction']>.9 for w in geometry_witnesses['720'].values())
assert s.camera.name=='Main fixed root portrait' and s.objects.get('Detail camera • living root flare') and s.objects.get('Detail camera • welded branch collar') and s.objects.get('Detail camera • authored bloom anatomy')
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert hashlib.sha256(source.read_bytes()).hexdigest()==a.sha256
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(taxon=s['taxon'],sha256=a.sha256,axis_count=len(wo),complete_stored_graph_proof=expected_graph_proof,whole_connected_skin=skin.proof,native_shape_state_evidence=shape_evidence,native_evaluated_welded_skin=root_eval,native_opening_surface_evidence=opening,native_flower_count=len(bl),native_shoot_count=len(seats),states=states,camellia_winter_native_cohorts=season_cohorts,camellia_winter_native_vertex_witnesses=geometry_witnesses,camera=s.camera.name,editor_native=True,scope='Actual Blender independent read-only source topology, shape and opening state. No render, no photographic or app integration claim.'),separators=(',',':')))
