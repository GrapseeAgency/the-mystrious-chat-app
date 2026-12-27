"""Future independent read-only native V268R stock proof. No renderer,
external image or save. Root guarded invocation required; not run by the
source worker. Raw shape-key seats, actual evaluated root grade rays, actual
point tissue-age, original corolla donor and actual local calyx anatomy.
"""
import bpy,sys,math,json,hashlib,argparse
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--engine',required=True);p.add_argument('--input',required=True)
p.add_argument('--sha256',required=True);p.add_argument('--species',required=True);p.add_argument('--manifest',required=True);p.add_argument('--metric-cache',required=True,type=Path);p.add_argument('--metric-cache-sha256',required=True);p.add_argument('--author-receipt',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
E=Path(a.engine);src=Path(a.input)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ref=json.loads(Path(a.manifest).read_text())
from array import array
cache_manifest=a.metric_cache/'source-cache-manifest.json';assert sha(cache_manifest)==a.metric_cache_sha256
cache=json.loads(cache_manifest.read_text());assert cache['source_sha256']==ref['prepared_source_sha256'] and cache['species']==a.species
assert all((a.metric_cache/n).stat().st_size==v['bytes'] and sha(a.metric_cache/n)==v['sha256'] for n,v in cache['files'].items())
cache_owners={int(k):v for k,v in json.loads((a.metric_cache/'owner-tracks.json').read_text()).items()}
assert all(sha(E/n)==h for n,h in ref['prepared_source_sha256'].items())
assert sha(src)==a.sha256
sys.path.insert(0,str(E))
from plant_graph import graph, reach_frame, living_mount_site, source_mounted_tracks
from vascular_skin_final import Skin
from graph_text_codec import encode_graph,check_stored_graph
from native_anatomy import shape_frames
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
scene=bpy.context.scene
author=json.loads(a.author_receipt.read_text());assert author['sha256']==a.sha256 and author['source_sha256']==ref['prepared_source_sha256']
assert scene.frame_current==1 and len(scene.objects)==author['actual_all_final_native_objects_count']==author['total_objects']
mirrors=[o for o in scene.objects if o.get('exact_dormant_viewport_render_visibility_mirror')];actions=set()
for o in mirrors:
 act=o.animation_data.action;actions.add(act.as_pointer())
 f=next(fc for fc in act.fcurves if fc.data_path=='hide_render');g=next(fc for fc in act.fcurves if fc.data_path=='hide_viewport')
 assert [(tuple(k.co),k.interpolation)for k in f.keyframe_points]==[(tuple(k.co),k.interpolation)for k in g.keyframe_points]
assert len(mirrors)==author['actual_viewport_only_mirrored_objects'] and len(actions)==author['actual_viewport_only_mirrored_actions']

cfg,axes,sites=graph(a.species);assert scene['taxon']==cfg['taxon'] and 'V268R' in scene['revision']
skin=Skin(cfg,axes,a.species);rho=a.species.startswith('rhodo')
_,graph_proof=encode_graph(cfg,axes,sites)
assert check_stored_graph(bpy.data.texts['Living tree axial graph.json'].as_string(),graph_proof)==scene['canonical_axial_graph_sha256']
core=scene.objects['Connected cambial wood | roots and scaffold'];mesh=core.data
assert len(mesh.vertices)==len(skin.descriptors) and [tuple(f.vertices) for f in mesh.polygons]==skin.faces
assert [v.value for v in mesh.attributes['source_axis_id'].data]==[i for i,k,j in skin.descriptors]
expected=[float(reach_frame(axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]
actual=[v.value for v in mesh.attributes['living_tissue_birth'].data]
assert actual==expected and max(actual)>215 and min(actual)==1.
keys=mesh.shape_keys;assert list(core['shape_source_frames'])==shape_frames()
shape={};actual_full_shape_hashes={}
# Every actual reopened native raw shape key precisely matches the
# full exact source-precompute float32 bytes; retain direct source
# recomputation seven landmarks below as independent geometry witness.
for f in shape_frames():
 k=keys.key_blocks[0 if f==1 else 'Cambial tissue growth frame %04d'%f]
 q=array('f',[0.])*(3*len(k.data));k.data.foreach_get('co',q)
 actual_full_shape_hashes[str(f)]=hashlib.sha256(q.tobytes()).hexdigest()
assert actual_full_shape_hashes==cache['frame_f32_sha256']
for f in (1,85,115,140,180,365,720):
 k=keys.key_blocks[0 if f==1 else 'Cambial tissue growth frame %04d'%f]
 pts=skin.positions(f);err=max(math.dist(tuple(v.co),q) for v,q in zip(k.data,pts));assert err<3e-6
 shape[str(f)]=dict(max_actual_raw_native_source_vertex_error_m=err,native_vertex_count=len(k.data))
scene.frame_set(115);bpy.context.view_layer.update()
k=keys.key_blocks['Cambial tissue growth frame 0115'];assert k.value>.9999
assert all(o.hide_render for o in scene.objects if o.name.startswith(('Resting bud ','Open flower ')))
soil=scene.objects['Rooted terrain • shade soil'];ev=soil.evaluated_get(bpy.context.evaluated_depsgraph_get());inv=ev.matrix_world.inverted();direction=(inv.to_3x3()@Vector((0,0,-1))).normalized()
def ground(x,y):
 hit,q,normal,index=ev.ray_cast(inv@Vector((x,y,20)),direction);assert hit
 return (ev.matrix_world@q).z
root_rays=[]
for axis in [x.id for x in axes if x.kind=='root']:
 sel=[j for j,(i,ri,_) in enumerate(skin.descriptors) if i==axis and ri==len(skin.plans[i]['us'])-1]
 gaps=[]
 for j in sel:
  q=core.matrix_world@k.data[j].co;gaps.append(q.z-ground(q.x,q.y))
 assert len(gaps)==skin.plans[axis]['n'] and max(gaps)<0
 root_rays.append(dict(actual_native_root_axis=axis,actual_root_terminal_ring_ray_count=len(gaps),max_native_raw_root_terminal_gap_m=max(gaps)))
# The new permanent side branches are present in real actual integrated
# source topology and their actual leaf sites and ages remain in Blender.
wood={int(o['axis_id']):o for o in scene.objects if 'axis_id' in o}
seat={int(o.name.split()[2]):o for o in scene.objects if o.name.startswith('Shoot seat ')}
new_ids=[a0.id for a0 in axes if hasattr(a0,'_living_parent_support')];assert len(new_ids)==7
assert all(i in skin.plans and i in skin.holes and wood[i].hide_render and wood[i].hide_viewport for i in new_ids)
witness=[];actual_full_owner_samples=0
owner_tracks=source_mounted_tracks(skin,axes,sites,a.species,[115])
for j,s in enumerate(sites):
 if not living_mount_site(s):continue
 obj=seat[j];assert obj['parent_axis_id']==s['axis'] and int(obj['birth_frame'])==s['birth'] and math.dist(tuple(obj.location),s['point'])<2e-6
 assert obj.get('living_cambial_mount') and obj.parent and obj.parent['source_site_id']==j
 mount=obj.parent;expected_offset=owner_tracks[j][0][1]
 assert math.dist(tuple(mount.location),expected_offset)<3e-6
 assert math.dist(tuple(obj.matrix_world.translation),tuple(v+w for v,w in zip(s['point'],expected_offset)))<4e-6
 action=mount.animation_data.action
 actual_curves=[fc for fc in action.fcurves if fc.data_path=='location'];assert len(actual_curves)==3
 for date,coords in cache_owners[j]:
  for fc in actual_curves:
   assert abs(fc.evaluate(date)-coords[fc.array_index])<4e-6
   actual_full_owner_samples+=1
 assert len([fc for fc in action.fcurves if fc.data_path=='location'])==3
 assert all(len(fc.keyframe_points)==len(shape_frames()) and abs(fc.evaluate(115)-expected_offset[fc.array_index])<3e-6 for fc in action.fcurves if fc.data_path=='location')
 foliage=scene.objects[('True individual upper photosynthetic leaf ' if s.get('individual_upper') else 'Juvenile pioneer foliage ' if s.get('interim') else 'Evergreen leaf cohort ')+f'{j:04d}']
 assert foliage.parent==obj and foliage.data and foliage.animation_data
 witness.append(dict(site=j,parent_axis=s['axis'],birth=s['birth'],actual_f115_native_scale=float(foliage.scale.x),actual_f115_native_mount_offset_m=tuple(mount.location)))
assert len(witness)==len(owner_tracks)==84 and sum(s.get('individual_upper',False) for s in sites)==60
added=[q for q in witness if sites[q['site']].get('terminal_flush')]
assert len(added)==12 and sum(q['actual_f115_native_scale']>=.18 for q in added)==9
assert sum(q['actual_f115_native_scale']>=.18 for q in witness if sites[q['site']].get('individual_upper'))==37
mat=mesh.materials[0];assert mat.name==('rho_bark' if rho else 'cam_bark')
nd=mat.node_tree;assert any(n.bl_idname=='ShaderNodeAttribute' and n.attribute_name=='living_tissue_birth' for n in nd.nodes)
clk=nd.nodes['V268R native biological scene time'];fcs=[fc for fc in nd.animation_data.action.fcurves if 'V268R native biological scene time' in fc.data_path]
assert len(fcs)==1 and len(fcs[0].keyframe_points)==2 and all(v.interpolation=='LINEAR' for v in fcs[0].keyframe_points)
assert abs(fcs[0].evaluate(115)-115)<1e-5
assert scene.objects.get('Detail camera • grounded young V268R f115')
assert scene.camera.name=='Main fixed root portrait'
# True fresh mesh dimensions, from actual reopened donor vertices, not a
# metadata assertion. Calyces remain fixed in original native open/fold
# tissues, while actual petals have nontrivial closed/open geometric change.
flowers=[]
for j in range(8):
 m=bpy.data.meshes[f'{a.species} | flower anatomy {j}'];fold=m.attributes['closed_bud_position'].data
 assert len(m.vertices)==len(fold) and len(m.vertices)>0
 coords=[v.co.copy() for v in m.vertices]
 size=[]
 if rho:
  polys=[f for f in m.polygons if m.materials[f.material_index].name=='sepal']
  assert len(polys)==95 and all(len(f.vertices)==3 for f in polys)
  for f in polys:
   i1,i2,i3=f.vertices;root=(coords[i1]+coords[i3])*.5
   size.append((coords[i2]-root).length);assert all((coords[k]-fold[k].vector).length<1e-7 for k in (i1,i2,i3))
  assert min(size)>=.001 and max(size)<=.002
 else:
  for k0 in range(9):
   b=k0*80;mid=[(coords[b+2*(i*5+2)]+coords[b+2*(i*5+2)+1])*.5 for i in range(8)]
   length=sum((q-r).length for q,r in zip(mid,mid[1:]));size.append(length)
   assert all((coords[k]-fold[k].vector).length<1e-7 for k in range(b,b+80))
  assert .002<=min(size[:4])<=max(size[:4])<=.005
  assert .01<=min(size[4:])<=max(size[4:])<=.02
 morph=sum((v-f.vector).length>1e-6 for v,f in zip(coords,fold));assert morph>0
 flowers.append(dict(actual_native_donor=j,calyx_actual_metric_lengths_m=size,actual_morphing_corolla_vertices=morph))
# Independently verify reopened exact extra shade geometry (all actual float32
# source vertices) and every raw leaf base from the actual original terrain.
from root_refinement import RootTerrain
from surface_floor import MeshGrade,shade_blade_rows,grass_vertices
terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
rows=shade_blade_rows(cfg,axes,grade,rho);shade=scene.objects['Woodland shade sedge • organic irregular living blades']
assert int(shade['new_shade_real_blades'])==len(rows) and len(shade.data.vertices)==len(rows)*11
shade_err=0.
for j,(_,x,y,z,phi,L,w,_) in enumerate(rows):
 vv,tip=grass_vertices(x,y,z,phi,L,w);expected=[p for q in vv for p in q]+[tip]
 for k,q in enumerate(expected):shade_err=max(shade_err,math.dist(tuple(shade.data.vertices[j*11+k].co),q))
assert shade_err<2e-6
# Actual evaluated local renewal geometry at the original three fixed petiole
# pivots; not a shader attribute presence or scale assertion alone.
from animation_plan import renewal_rows,scale_rows,flower_schedule
renewal_site=next((j,s)for j,s in enumerate(sites)if not s.get('interim') and not s.get('juvenile') and s['phase']<.42)
j,rs=renewal_site;renewal=scene.objects[f'New flush {j:04d}']
rr=renewal_rows(rs,rho);rf=rr[3][0];scene.frame_set(rf);bpy.context.view_layer.update()
mod=renewal.modifiers['Native spring leaf fixed petiole expansion'];socket=renewal['native_fixed_renewal_socket']
weight=float(mod[socket]);assert .35<weight<.60 and abs(renewal.scale.x-1)<1e-5
raw=renewal.data;attr=raw.attributes['fixed_renewal_leaf_base'].data;ev=renewal.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.data
assert len(raw.vertices)==len(em.vertices)==len(attr)
renewal_error=max((em.vertices[i].co-(attr[i].vector+(v.co-attr[i].vector)*weight)).length for i,v in enumerate(raw.vertices));assert renewal_error<3e-6
# Actual asynchronous local corolla shell mesh evaluation with unchanged
# calyx/stamen vertices. At partial anthesis the folds vary by real member.
j,fs=next((j,s)for j,s in enumerate(sites)if s['flower']);flower=scene.objects[f'Open flower {j:04d}'];start,peak,end,return_start,return_peak,_=flower_schedule(fs,rho)
ff=start+10;scene.frame_set(ff);bpy.context.view_layer.update()
mod=flower.modifiers['Botanical petal unfold'];opening=float(mod[flower['corolla_open_socket']]);assert 0<opening<1
raw=flower.data;closed=raw.attributes['closed_bud_position'].data;beg=raw.attributes['actual_local_anthesis_onset'].data;fin=raw.attributes['actual_local_anthesis_finish'].data
em=flower.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;assert len(em.vertices)==len(raw.vertices)
anthesis_error=0.;member_weights=set();actual_changed=0
for i,v in enumerate(raw.vertices):
 t=max(0.,min(1.,(opening-beg[i].value)/(fin[i].value-beg[i].value)))
 q=closed[i].vector+(v.co-closed[i].vector)*t
 anthesis_error=max(anthesis_error,(em.vertices[i].co-q).length)
 if (v.co-closed[i].vector).length>1e-6:member_weights.add(round(t,5));actual_changed+=1
assert anthesis_error<3e-6 and len(member_weights)>1 and actual_changed>0
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert sha(src)==a.sha256
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(scope='Independent read-only fresh V268R3 actual native stock; no render accepted',species=a.species,sha256=a.sha256,actual_raw_native_shape_scope=shape,actual_full_native_object_count=len(scene.objects),actual_viewport_mirror_objects=len(mirrors),actual_viewport_mirror_actions=len(actions),actual_full_native_shape_f32_sha256=actual_full_shape_hashes,actual_full_native_owner_key_samples=actual_full_owner_samples,actual_metric_cache_sha256=a.metric_cache_sha256,actual_root_terminal_ring_native_grade_rays_f115=root_rays,actual_welded_new_branch_ids=new_ids,actual_fixed_recovery_leaf_sites=witness,actual_new_terminal_flush_leaf_sites=added,actual_visible_true_individual_leaf_count_f115=37,actual_native_tissue_station_birth_count=len(actual),actual_native_calyx_and_corolla_donors=flowers,actual_true_juvenile_reproductive_bud_count_f115=0,actual_shade_native_blade_count=len(rows),actual_shade_native_max_source_vertex_error_m=shade_err,actual_fixed_renewal_native_local_vertex_error_m=renewal_error,actual_fixed_renewal_native_weight=weight,actual_native_local_corolla_vertex_error_m=anthesis_error,actual_corolla_distinct_member_weights=len(member_weights),source_sha256=ref['prepared_source_sha256']),sort_keys=True),flush=True)
