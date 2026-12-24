"""Independent actual native surface sampling in the same guarded stock readback process."""
from pathlib import Path
import bpy,hashlib,json,sys
from mathutils import Vector
p=Path(bpy.data.filepath);a=p.with_suffix('.author.json')
def sha(x):
 with Path(x).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert sha(a)=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
proof=p.parent/'neutral-factory-ui-identity-proof.json';assert sha(proof)=='d13609d639b20ea4113fc0583e5069ec0b6f434259168ef423a1c5393a18c924'
r=json.loads(a.read_text());assert r['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional' in r['status'];S=bpy.context.scene;D=bpy.data
assert r['summary']==dict(owned_wood_axis_count=802,real_compound_leaf_count=6128,native_flowering_cohorts=2644,native_persistent_and_green_fruit_actors=320)
assert len(r['stable_axis_history'])==802 and r['stable_axis_history'][0]['id']==0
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
q={f:ring_data(f)for f in (1,30,175,380,510,774,822)}
assert q[1]['trunk_base_max_actual_ring_diameter_mm']<9 and q[30]['trunk_base_max_actual_ring_diameter_mm']<15
assert q[30]['trunk_base_max_actual_ring_diameter_mm']>.5 and q[30]['terminal_last_stored_ring_diameter_mm']<1.
assert q[175]['trunk_base_max_actual_ring_diameter_mm']<90 and q[510]['trunk_base_max_actual_ring_diameter_mm']>350
assert q[30]['actual_trunk_tip_z_m']<q[175]['actual_trunk_tip_z_m']<q[380]['actual_trunk_tip_z_m']
old=[D.objects[n]for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil')]
assert all(v.hide_render for v in old)
bed=D.objects['Jacaranda V2 • seamless planted bed'];assert not bed.hide_render and len(bed.data.vertices)>1000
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
print('JACARANDA V2 PROVISIONAL INDEPENDENT ACTUAL LIVE TAPER AND BED PASS',out.name,flush=True)
