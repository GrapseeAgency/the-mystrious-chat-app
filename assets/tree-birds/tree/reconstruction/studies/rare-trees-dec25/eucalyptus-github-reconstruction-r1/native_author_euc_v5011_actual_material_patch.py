"""Root-only fresh material-only stage from actual V49 immutable native.
All actual physical layers/geometry, original source clocks and UVs retained.
Not a V58/V59 held geometry override or native optic acceptance."""
import sys,argparse,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_patch_euc_v5011_actual_exposed_cortex_material import patch_mats
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def j(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def array(a,key,n,dt):
 v=np.empty(len(a)*n,dt);a.foreach_get(key,v);return H(v.tobytes())
def driver_rows(id):
 a=id.animation_data
 if a is None:return []
 return [(f.data_path,f.array_index,f.driver.expression,[(v.name,v.type,[(t.id.name if t.id else None,t.data_path)for t in v.targets])for v in f.driver.variables])for f in a.drivers]
def snapshot(D,S):
 rows=[];keys=[]
 for m in sorted(D.meshes,key=lambda x:x.name):
  r=dict(name=m.name,vertices=array(m.vertices,'co',3,'f4'),loops=array(m.loops,'vertex_index',1,'i4'),polygon_starts=array(m.polygons,'loop_start',1,'i4'),polygon_sizes=array(m.polygons,'loop_total',1,'i4'),face_material_indices=array(m.polygons,'material_index',1,'i4'),uv=[(a.name,array(a.data,'uv',2,'f4'))for a in m.uv_layers],materials=[x.name if x else None for x in m.materials],attributes=[])
  for a in m.attributes:
   t={'FLOAT':('value',1,'f4'),'INT':('value',1,'i4'),'FLOAT_VECTOR':('vector',3,'f4'),'FLOAT2':('vector',2,'f4'),'BOOLEAN':('value',1,'?'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4')}.get(a.data_type)
   if t:r['attributes'].append((a.name,a.domain,a.data_type,array(a.data,*t)))
  if m.shape_keys:
   k=m.shape_keys;keys.append((m.name,[(x.name,x.relative_key.name,array(x.data,'co',3,'f4'))for x in k.key_blocks],driver_rows(k)))
  rows.append(r)
 objects=[dict(name=o.name,parent=o.parent.name if o.parent else None,local=tuple(tuple(r)for r in o.matrix_basis),drivers=driver_rows(o),mods=[(m.name,m.type)for m in o.modifiers])for o in sorted(S.objects,key=lambda x:x.name)]
 return dict(actual_all_literal_mesh_source_sha256=H(j(rows)),actual_all_native_shape_key_and_driver_source_sha256=H(j(keys)),actual_all_source_object_transforms_parent_driver_sha256=H(j(objects)),actual_literal_mesh_count=len(rows),actual_native_shape_key_owner_count=len(keys),actual_source_object_count=len(objects))
def main():
 import bpy
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('master','static','date','out','cache','fields','proof')];p.add_argument('--permit',required=True);q=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_ACTUAL_EUC_V5011_MATERIAL_ONLY_AUTHOR' and not q.out.exists() and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
 old='0dcd3bdffc4d2b668578ec734cc10570a22601dc69b70c9efaa56d6c8765b7db';assert sha(q.master)==old and sha(q.static)=='f59b759a9d992a3affd0a1414a6118c03418ab1ed05b0dddc441347dd5e18354' and sha(q.date)=='08e7807af15503f490dc642bc7bae98f846c4940006d4da5a6cfdabee163d37a'
 proof=json.loads(q.proof.read_bytes());assert sha(q.proof)=='d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c' and proof['actual_candidate_ready'];S=bpy.context.scene;D=bpy.data;C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));VA=[('a',C,'["Years"]')];VD=[('d',C,'["Day"]')]
 def material(name,rgba,rough=.56):
  m=D.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True;g=m.node_tree;b=g.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=rgba;b.inputs['Roughness'].default_value=rough;return m,g,b
 def ramp(g,x,pts,label,xy):
  n=g.nodes.new('ShaderNodeValToRGB');n.label=label;n.location=xy;n.color_ramp.interpolation='LINEAR';e=n.color_ramp.elements;e[0].position,e[0].color=pts[0];e[1].position,e[1].color=pts[-1]
  for a,b in pts[1:-1]:e.new(a).color=b
  g.links.new(x,n.inputs[0]);return n.outputs['Color']
 def driver(id,path,expr,vars):
  f=id.driver_add(path);d=f.driver;d.type='SCRIPTED';d.expression=expr
  for name,target,path in vars:
   v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=target;v.targets[0].data_path=path
  assert d.is_simple_expression;return f
 before=snapshot(D,S);expected=json.loads((q.cache/'source-expectations.json').read_bytes());fact=patch_mats(bpy,material,ramp,driver,VA,VD,q.fields,q.cache,expected);after=snapshot(D,S);assert before==after
 info=dict(scope='New V5011 actual native material-only candidate from exact V49; geometry, all old native shape keys, all mesh material slot roles/names and scalar author clocks exactly unchanged. No optic acceptance.',actual_previous_native_sha256=old,actual_previous_static_sha256=sha(q.static),actual_previous_date_stock_sha256=sha(q.date),actual_v50_independent_source_proof_sha256=sha(q.proof),actual_before_after_literal_native_geometry_exact=True,actual_native_geometry_signature=after,actual_patch=fact);D.texts.new('V5011 exact native geometry and prior V49 material lineage').write(json.dumps(info,sort_keys=True));bpy.ops.wm.save_as_mainfile(filepath=str(q.out),compress=True,check_existing=False);assert sha(q.master)==old;print(json.dumps(info,sort_keys=True),flush=True)
if __name__=='__main__':main()
