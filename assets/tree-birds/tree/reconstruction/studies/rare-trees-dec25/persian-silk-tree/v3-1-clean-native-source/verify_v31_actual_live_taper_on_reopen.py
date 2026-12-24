"""Independent actual native surface sampling in the same guarded stock readback process."""
from pathlib import Path
import bpy,hashlib,json,sys
from mathutils import Vector
p=Path(bpy.data.filepath);a=p.with_suffix('.author.json')
def sha(x):
 with Path(x).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)=='846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3'
assert sha(a)=='cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583'
proof=p.parent/'neutral-factory-ui-identity-proof.json';assert sha(proof)=='b171f75cbf4094c015bda3b2b47139631f88f1f3e299ab8493bb2132366188a1'
r=json.loads(a.read_text());S=bpy.context.scene;D=bpy.data
assert r['summary']==dict(owned_wood_axis_count=576,real_compound_leaf_count=3081,native_flowering_cohorts=1290,native_persistent_and_green_fruit_actors=236)
assert len(r['stable_axis_history'])==576 and r['stable_axis_history'][0]['id']==0
root=D.objects[r['stable_axis_history'][0]['native_object']]
assert len(root.data.vertices)==13*11
entry=S.frame_current
def ring_data(frame):
 S.frame_set(frame);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 e=root.evaluated_get(g);co=[e.matrix_world@v.co for v in e.data.vertices]
 assert len(co)==143
 c=[];diam=[]
 for i in range(13):
  v=co[i*11:(i+1)*11];mid=sum(v,Vector((0.,0.,0.)))/11
  c.append(mid.copy());diam.append(2*max((q-mid).length for q in v)*1000)
 return dict(trunk_base_max_actual_ring_diameter_mm=diam[0],terminal_last_stored_ring_diameter_mm=diam[-1],
  actual_trunk_tip_z_m=c[-1].z,actual_ring_diameters_mm=diam)
q={f:ring_data(f)for f in (1,30,175,380,534,738,822)}
assert q[1]['trunk_base_max_actual_ring_diameter_mm']<9 and q[30]['trunk_base_max_actual_ring_diameter_mm']<15
assert q[30]['trunk_base_max_actual_ring_diameter_mm']>.5 and q[30]['terminal_last_stored_ring_diameter_mm']<1.
assert q[175]['trunk_base_max_actual_ring_diameter_mm']<90 and q[534]['trunk_base_max_actual_ring_diameter_mm']>350
assert q[30]['actual_trunk_tip_z_m']<q[175]['actual_trunk_tip_z_m']<q[380]['actual_trunk_tip_z_m']
old=[D.objects[n]for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil')]
assert all(v.hide_render for v in old)
bed=D.objects['Silk V3 • seamless planted bed'];assert not bed.hide_render and len(bed.data.vertices)>1000
mat=bed.data.materials[0];names=[n.bl_idname for n in mat.node_tree.nodes]
assert 'ShaderNodeBsdfTransparent'in names and 'ShaderNodeMapRange'in names
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(p)==r['sha256']
args=sys.argv[sys.argv.index('--')+1:];assert args[0]=='audit'
out=Path(args[1]).parent/'actual-live-taper-and-bed.json'
result=dict(master_sha256=sha(p),native_stock=bpy.app.version_string,stem_root_object=root.name,actual_evaluated_native_dates=q,
 original_rectangular_ground_elements_hidden=True,actual_seamless_radial_bed_native_object=bed.name,bed_vertex_count=len(bed.data.vertices),
 real_native_material_transparent_receding_ground=True,stock_scope='Actual native evaluated trunk cross-section/terminal ring witness and existing ground/material check, not a rendered visual, field physiology, or whole-scene collision proof.')
with out.open('x')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('V3.1 INDEPENDENT ACTUAL LIVE TAPER AND BED PASS',out.name,flush=True)
