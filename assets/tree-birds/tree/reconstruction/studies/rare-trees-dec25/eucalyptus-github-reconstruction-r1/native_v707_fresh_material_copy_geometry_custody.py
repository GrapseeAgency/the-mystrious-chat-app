from pathlib import Path
import hashlib,json,sys
import numpy as np
from native_v706_current_f423_three_lip_specimen import clock_screen,actor_rows,readmesh,rawhash,NAME
from native_install_v707_coherent_weathered_cortex_remnants import install

def H(b):return hashlib.sha256(b).hexdigest()
def J(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def arr(c,k,n,dt):
 a=np.empty(len(c)*n,dtype=dt);c.foreach_get(k,a);return H(a.tobytes())
def ident(v):
 if hasattr(v,'name_full'):return [type(v).__name__,v.name_full]
 if isinstance(v,(str,bool,int,float))or v is None:return v
 if hasattr(v,'keys'):return {str(k):ident(v[k]) for k in sorted(v.keys())}
 if hasattr(v,'__iter__'):return [ident(x)for x in v]
 raise AssertionError(type(v))
def props(o):return {str(k):ident(o[k])for k in sorted(o.keys()) if k!='_RNA_UI'}
def drivers(o):
 a=o.animation_data
 if a is None:return []
 return sorted([(f.data_path,f.array_index,f.driver.type,f.driver.expression,[(v.name,v.type,[(ident(t.id),t.data_path,t.bone_target,t.transform_type,t.transform_space,t.rotation_mode)for t in v.targets])for v in f.driver.variables])for f in a.drivers],key=lambda x:(x[0],x[1]))
def snapshot(bpy,S,D):
 clock=clock_screen(bpy,S,D);meshes={};slots={}
 for m in sorted(D.meshes,key=lambda z:z.name):
  a={}
  for t in m.attributes:
   z=t.data_type;n={'FLOAT':('value',1,'<f4'),'INT':('value',1,'<i4'),'BOOLEAN':('value',1,'?'),'FLOAT_VECTOR':('vector',3,'<f4'),'FLOAT2':('vector',2,'<f4'),'FLOAT_COLOR':('color',4,'<f4'),'BYTE_COLOR':('color',4,'<f4'),'INT8':('value',1,'<i4'),'INT32_2D':('value',2,'<i4'),'QUATERNION':('value',4,'<f4'),'FLOAT4X4':('value',16,'<f4')};assert z in n,(m.name,t.name,z);p,k,d=n[z];a[t.name]=[t.domain,z,arr(t.data,p,k,d)]
  k=m.shape_keys;keys=None if k is None else [k.use_relative,drivers(k),props(k),[(q.name,q.relative_key.name if q.relative_key else None,q.value,q.slider_min,q.slider_max,q.mute,q.vertex_group,arr(q.data,'co',3,'<f4'))for q in k.key_blocks]]
  meshes[m.name]=H(J([arr(m.vertices,'co',3,'<f4'),arr(m.edges,'vertices',2,'<i4'),arr(m.loops,'vertex_index',1,'<i4'),arr(m.polygons,'loop_start',1,'<i4'),arr(m.polygons,'loop_total',1,'<i4'),arr(m.polygons,'material_index',1,'<i4'),arr(m.polygons,'use_smooth',1,'?'),a,keys,props(m)]));slots[m.name]=[None if x is None else x.name for x in m.materials]
 objects={o.name:H(J([o.type,ident(o.data),ident(o.parent),o.parent_type, o.parent_bone,ident(o.matrix_basis),ident(o.matrix_parent_inverse),ident(o.matrix_world),o.hide_render,o.hide_viewport,props(o),drivers(o),[(m.name,m.type,m.show_viewport,m.show_render,ident(getattr(m,'node_group',None)),props(m))for m in o.modifiers]]))for o in S.objects}
 groups={g.name:H(J([props(g),drivers(g),sorted((n.name,n.bl_idname,n.label)for n in g.nodes),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)]))for g in D.node_groups}
 trunk=D.objects['Wood continuous bole · shared annual rings'];paper=D.objects['V61 actual host bound cortical paper shells'];v,f=readmesh(bpy,trunk);rows,pf,ids,loc=actor_rows(bpy,paper);assert len(v)==22913 and len(pf)==31268 and len(rows)==11
 evaluated={'host':rawhash(v),'host_faces':H(J(f)),'paper':{str(i):rawhash(q)for i,q in rows.items()},'paper_faces':H(J(pf)),'paper_ids':H(np.asarray(ids,'<i4').tobytes()),'paper_local':H(np.asarray(loc,'<i4').tobytes())}
 return {'geometry':H(J([meshes,objects,groups,evaluated,props(clock)])),'mesh_count':len(meshes),'object_count':len(objects),'node_group_count':len(groups),'material_slots':slots,'evaluated':evaluated}
def mutate(bpy,S,D):
 before=snapshot(bpy,S,D);fact=install(bpy,S,D);bpy.context.view_layer.update();after=snapshot(bpy,S,D);assert all(before[k]==after[k]for k in before if k!='material_slots');diff=[(n,j,a,b)for n,slots in before['material_slots'].items()for j,(a,b)in enumerate(zip(slots,after['material_slots'][n]))if a!=b];assert all(len(s)==len(after['material_slots'][n])for n,s in before['material_slots'].items()) and {(n,j)for n,j,a,b in diff}==set(map(tuple,fact['changed_living_material_slots'])) and all(a==fact['original_material_archived']and b==fact['new_material']for n,j,a,b in diff);return {'same_native_geometry_roles_and_clocks':True,'before':before,'after':after,'material_install':fact,'actual_changed_slots':diff}
