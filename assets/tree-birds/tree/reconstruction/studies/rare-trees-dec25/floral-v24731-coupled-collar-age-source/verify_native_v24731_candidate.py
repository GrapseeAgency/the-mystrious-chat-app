"""V24731 strict independent local stock readback of all V246 retained
source geometry, old real physical leaves, existing phenology, root/bark/
soil and metadata, plus the new actual chronological floral bud and real
branch flush leaf source. No render, save or write to native source.
"""
import bpy,sys,json,hashlib,argparse,math,collections
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parent;ENGINE=BASE.parent/'floral-pair-engine-v2.3-root-ribs';JUVENGINE=BASE.parent/'floral-v24-juvenile-persistence';SURFENGINE=BASE.parent/'floral-v241-juvenile-surface-seats';APICAL=BASE.parent/'floral-v2421-apical-runtime-source';REFINE=BASE.parent/'floral-v243-branch-flush-bark-source';PHYS=BASE.parent/'floral-v244-apical-evaluated-skin-source';V243=BASE.parent/'floral-v243-integrated-candidate';V244=BASE.parent/'floral-v244-integrated-physical-candidate';V2441=BASE.parent/'floral-v2441-runtime-metadata-candidate';sys.path.insert(0,str(ENGINE));sys.path.insert(0,str(JUVENGINE));sys.path.insert(0,str(SURFENGINE));sys.path.insert(0,str(APICAL));sys.path.insert(0,str(REFINE));sys.path.insert(0,str(V243));sys.path.insert(0,str(PHYS));sys.path.insert(0,str(V244));sys.path.insert(0,str(V2441));V245=BASE.parent/"floral-v245-young-branch-anatomy-source";sys.path.insert(0,str(V245));V246=BASE.parent/"floral-v246-mature-cambial-union-source";sys.path.insert(0,str(V246));sys.path.insert(0,str(BASE))
from plant_graph import graph,SPECIES,length_fraction,depth_fraction,ArcPath
from coupled_collar_age_skin_v24731 import CoupledCollarAgeSkinV24731 as Skin
from native_anatomy import shape_frames
from animation_plan import flower_schedule
from graph_text_codec import encode_graph,check_stored_graph
from root_refinement import RootTerrain
from verify_juvenile_native_v241 import verify_native_juvenile
from verify_surface_supports import verify_actual_surface_supports
from verify_apical_native_v24731 import verify_actual_apical_nodes
from verify_material_floor_v2441 import verify_v243_material_and_floor
from apical_node_plan import plan_leader_nodes
from phenology_verify_plan import WITNESS_FRAMES,TOL,tracks,expected_at,cohort_counts,discrete,verify_progression,endpoints
from verify_v245_chronology_and_branch import verify_actual_chronological_buds,verify_actual_branch_nodes
from verify_growing_floral_bud_support import verify_actual_v246_growing_bud_support
from native_owner_motion_stock_v24731 import verify_actual_owner_motion_stock
from body_native_contract_v24731 import source_body_contract
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(a.input)
assert hashlib.sha256(source.read_bytes()).hexdigest()==a.sha256
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene;slug=next(k for k,c in SPECIES.items() if c['taxon']==s['taxon']);rho=slug.startswith('rhodo')
cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug,sites);contract=source_body_contract(slug)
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
apical_source_planned,legacy_main_display=plan_leader_nodes(cfg,axes,sites,slug)
legacy_main_ids={i for i,q in legacy_main_display};assert len(legacy_main_ids)==18
assert len(wo)==len(axes) and len(fol)==sum(not x.get('interim',False) and not x.get('juvenile',False) for x in sites)
assert {int(o.name.split()[-1]) for o in pi}=={i for i,q in enumerate(sites) if q.get('interim')}-legacy_main_ids and len(pi)==sum(x.get('interim',False) for x in sites)-18
assert s.get('v242_apical_emergence_source') and str(s['revision']).startswith('V2.4.7.3.1 actual coupled living juvenile cambium and source owner continuity candidate') and s.get('v243_existing_branch_flush_source') and s.get('v243_local_cambial_tissue_source') and s.get('v243_ground_source')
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
assert s['v246_exact_cambial_union_patch_sha256']==hashlib.sha256((V246/'v246-exact-readable-seam-patches.json').read_bytes()).hexdigest() and s['v246_actual_union_target_count']==len(skin.v246_patches)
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
expected_tracks=tracks(sites) if not rho else {};assert rho or set(flowers)==set(buds)==set(fruits)==set(expected_tracks)
season_cohorts={};geometry_witnesses={};early,late=endpoints(sites) if not rho else (-1,-1)
for f in ((1,85,180,365,407,533,648,710,720) if rho else (1,85,180,365,390,533,*WITNESS_FRAMES)):
 s.frame_set(f);bpy.context.view_layer.update();state=dict(trunk_fraction=length_fraction(axes[0],f),trunk_radius_factor=depth_fraction(axes[0],f),evergreen_cohorts=sum(o.scale.x>.85 for o in fol),pioneer_leaves=sum(o.scale.x>.45 for o in pi),open_corolla_instances=sum(o.scale.x>.60 for o in bl),resting_buds=sum(o.scale.x>.4 for o in bd),fruit=sum(o.scale.x>.3 for o in fr),visible_minor_axes=sum(o.data.bevel_factor_end>.999 for o in wo if not o.hide_render))
 if f==1:assert state['open_corolla_instances']==0 and state['trunk_fraction']<.03
 if f==180:assert state['pioneer_leaves']>20
 if f>=365:assert state['evergreen_cohorts']>=.90*len(fol) and state['visible_minor_axes']==len(axes)-skin.proof['integrated_axes']
 if f==(407 if rho else 390):assert state['open_corolla_instances']>len(bl)*.35
 if f==533:assert state['fruit']>0 and state['open_corolla_instances']==0
 if rho and f==648:assert state['resting_buds']>0 and state['open_corolla_instances']==0
 if rho and f==720:assert state['resting_buds']==0 and state['open_corolla_instances']==len(bl)
 if not rho and f in WITNESS_FRAMES:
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
if not rho:
 verify_progression(season_cohorts)
 assert .05<geometry_witnesses['648']['early_return']['actual_geometry_open_fraction']<.55
 assert geometry_witnesses['648']['later_return']['actual_geometry_open_fraction']<=TOL
 assert all(w['actual_geometry_open_fraction']>.9 for w in geometry_witnesses['720'].values())
# Authenticate actual finer native terrain geometry and actual root skin/soil
# contact. The new roots' distal portions are buried at multiple rings, not
# only at the terminal cap. Compare exact authored grid and true native rays.
s.frame_set(365);bpy.context.view_layer.update();terrain_model=RootTerrain(cfg,axes);grid=terrain_model.grid();soil=s.objects['Rooted terrain • shade soil'];assert soil['v22_root_contact_grid_nodes']==len(grid)**2 and len(soil.data.vertices)==len(grid)**2
soil_error=max(math.dist(tuple(v.co),(x,y,terrain_model.height(x,y))) for v,(x,y) in zip(soil.data.vertices,((x,y) for x in grid for y in grid)));assert soil_error<3e-6
so=soil.evaluated_get(bpy.context.evaluated_depsgraph_get());im=so.matrix_world.inverted();d=(im.to_3x3()@Vector((0,0,-1))).normalized()
def ground(x,y):
 hit,q,n,index=so.ray_cast(im@Vector((x,y,20)),d);assert hit
 return (so.matrix_world@q).z
k=core.data.shape_keys.key_blocks['Cambial tissue growth frame 0365'];assert k.value>.99999
root_contact={}
for i in sorted(skin.plans):
 if axes[i].kind!='root':continue
 rows=collections.defaultdict(list)
 for v,(aid,ri,_) in zip(k.data,skin.descriptors):
  if aid==i:
   q=core.matrix_world@v.co;rows[ri].append(q.z-ground(q.x,q.y))
 upper={ri:max(zs) for ri,zs in rows.items()};distal=[z for ri,z in upper.items() if skin.plans[i]['us'][ri]>=.75];assert distal and max(distal)<0 and upper[max(upper)]<-.05*cfg['base_radius']
 visible=[ri for ri,z in upper.items() if z>.004];vismax=0.
 for v,(aid,ri,_) in zip(k.data,skin.descriptors):
  if aid==i and ri in visible:
   q=core.matrix_world@v.co
   if q.z-ground(q.x,q.y)>.004:vismax=max(vismax,math.hypot(q.x,q.y))
 root_contact[str(i)]=dict(terminal_ring_clearance_m=upper[max(upper)],distal_ring_max_clearance_m=max(distal),above_ground_ring_count=len(visible),visible_outer_radius_m=vismax,actual_source_root_ring_samples=sum(len(x) for x in rows.values()))
assert len(root_contact)==sum(a.kind=='root' for a in axes)
# New biological hierarchy: several true surface ribs and remaining genuine
# shallow embedded roots. Do not require every supporting root to protrude.
visible=[x['visible_outer_radius_m'] for x in root_contact.values() if x['above_ground_ring_count']>0]
assert (3<=len(visible)<=5 if rho else 2<=len(visible)<=4) and len(visible)<len(root_contact)
assert max(visible)/min(visible)>1.45
# Native editable age-keyed bark shaders, rooted metric coordinates, and fine
# material relief really exist on the actual stored skin; no pixel claim.
bark_evidence={}
for name in ('rho_bark','cam_bark'):
 ma=bpy.data.materials[name];age=ma.node_tree.nodes['V22 cambial tissue maturity'];assert ma['v22_native_age_keyframes']==6 and ma['v22_metric_root_moisture_stain'] and ma['v23_native_metric_albedo_microflecks'] and age.bl_idname=='ShaderNodeValue';assert any(n.label=='Fine metric bark albedo texture' and n.bl_idname=='ShaderNodeTexNoise' and abs(n.inputs['Scale'].default_value-(98 if name=='rho_bark' else 112))<1e-5 for n in ma.node_tree.nodes)
 ad=ma.node_tree.animation_data;assert ad and ad.action
 fc=[c for c in ad.action.fcurves if 'V22 cambial tissue maturity' in c.data_path and 'default_value' in c.data_path];assert len(fc)==1 and len(fc[0].keyframe_points)==6
 frames=(1,85,180,258,365,720);expected=(.06,.18,.52,.79,.97,1.);values=[float(fc[0].evaluate(f)) for f in frames];assert all(abs(x-y)<3e-6 for x,y in zip(values,expected))
 bark_evidence[name]=dict(actual_native_bark_age_samples=dict(zip(map(str,frames),values)),material_model=ma['v22_bark_model'])
assert core.data.materials[0].name==('rho_bark' if rho else 'cam_bark')
# Actual leaf-shell midrib support against the same true mesh terrain, not
# simply an authored property. Every physical shell retains several contacts.
litter=s.objects['Weathered leaf litter'];grass=s.objects['Sedge and grass • real blades'];nv=len(litter.data.vertices);assert nv%130==0 and nv//130==litter['v23_grounded_litter_shells'] and litter['v23_grounded_litter_shells']>0 and grass['v23_curved_local_grass_blades']>0
leaf_contacts=[]
for leaf in range(nv//130):
 clear=[]
 for i in (3,4,5,6,7):
  q=litter.matrix_world@litter.data.vertices[leaf*130+(i*5+2)*2+1].co;clear.append(q.z-ground(q.x,q.y))
 leaf_contacts.append(sum(-.005<=x<=.0006 for x in clear))
assert min(leaf_contacts)>=3,'physical fallen leaf lacks midrib ground contact'
assert s.get('v23_root_rib_model') and s.get('v24_juvenile_persistence_model') and s.get('v241_surface_seat_model')
surface_juvenile_proof=verify_actual_surface_supports(bpy,s,cfg,axes,sites,slug,skin,core)
juvenile_proof=verify_native_juvenile(bpy,s,cfg,axes,sites,slug,soil,terrain_model,grid)
apical_proof=verify_actual_apical_nodes(bpy,s,cfg,axes,sites,slug,skin,core,soil,terrain_model,grid)
material_floor_proof=verify_v243_material_and_floor(bpy,s,cfg,axes,slug,skin,core,soil,terrain_model,grid)
assert s.camera.name=='Main fixed root portrait' and s.objects.get('Detail camera • living root flare') and s.objects.get('Detail camera • welded branch collar') and s.objects.get('Detail camera • authored bloom anatomy')
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert hashlib.sha256(source.read_bytes()).hexdigest()==a.sha256
# Original true root/ground/cambial/leaf geometry and seasonal proof above
# remains intact. Corrected initial bud clocks leave exact previous winter
# per-site source tracks unchanged, also independently verify all new tracks.
chronological_bud_proof=verify_actual_chronological_buds(s,sites,slug)
actual_branch_leaf_proof=verify_actual_branch_nodes(bpy,s,cfg,axes,sites,slug,skin,core,soil,grid)
actual_v246_growing_bud_proof=verify_actual_v246_growing_bud_support(bpy,s,sites,slug)
assert s['v24731_actual_coupled_living_cambium_source'] and s['v24731_original_root_and_mature_point_source_exact'] and s['v24731_actual_native_body_all_shape_keys_exact_source'] and s['v24731_original_actual_owner_source_ledger_sha256']==contract['source_exact_actual_owner_motion_ledger_sha256']
actual_owner_body_proof=verify_actual_owner_motion_stock(bpy,s,core,skin,axes,sites,slug)
assert actual_owner_body_proof['actual_native_unique_owner_track_count']==s['v24731_actual_native_owner_group_count'] and actual_owner_body_proof['actual_native_original_curve_actor_count']==s['v24731_actual_original_minor_curve_parent_actor_count'] and actual_owner_body_proof['actual_native_original_shoot_seat_actor_count']==s['v24731_actual_original_shoot_parent_actor_count'] and actual_owner_body_proof['actual_native_original_source_axes_count']==s['v24731_actual_original_owner_source_axis_count']
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(taxon=s['taxon'],sha256=a.sha256,axis_count=len(wo),complete_stored_graph_proof=expected_graph_proof,whole_connected_skin=skin.proof,native_shape_state_evidence=shape_evidence,native_evaluated_welded_skin=root_eval,native_opening_surface_evidence=opening,native_flower_count=len(bl),native_shoot_count=len(seats),states=states,camellia_winter_native_cohorts=season_cohorts,camellia_winter_native_vertex_witnesses=geometry_witnesses,v22_actual_root_terrain_contact=root_contact,v22_actual_root_contact_grid_nodes=len(grid)**2,v22_native_terrain_max_source_error_m=soil_error,v22_native_bark_evidence=bark_evidence,v23_native_litter_shells=len(leaf_contacts),v23_min_native_midrib_ground_contact_samples_per_leaf=min(leaf_contacts),v23_native_curved_local_grass_blades=grass["v23_curved_local_grass_blades"],v24_native_juvenile_persistence=juvenile_proof,v241_native_surface_seated_laterals=surface_juvenile_proof,v2421_native_apical_emergence=apical_proof,v244_actual_limit_surface_support_verification=True,v243_native_local_material_ground_proof=material_floor_proof,v245_actual_native_chronological_bud_proof=chronological_bud_proof,v245_actual_native_branch_leaf_proof=actual_branch_leaf_proof,v246_actual_native_growing_floral_bud_proof=actual_v246_growing_bud_proof,v246_actual_exact_mixed_seam_patch_sha256=s["v246_exact_cambial_union_patch_sha256"],v246_actual_optimized_mixed_seam_count=len(skin.v246_patches),v246_independent_actual_native_full_control_mesh_topology=True,v24731_actual_native_independent_body_and_owner_motion=actual_owner_body_proof,v24731_actual_new_early_pose_overlay_count=s['v24731_new_early_pose_overlay_count'],v24731_actual_native_source_mature_root_identity=True,camera=s.camera.name,editor_native=True,scope='Actual Blender independent read-only source topology, shape and opening state. No render, no photographic or app integration claim.'),separators=(',',':')))
