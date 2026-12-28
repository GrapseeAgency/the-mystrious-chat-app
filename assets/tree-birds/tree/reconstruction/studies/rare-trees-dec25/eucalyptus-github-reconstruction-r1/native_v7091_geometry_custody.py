import hashlib,json,numpy as np
from mathutils import Matrix
from native_install_v709_actual_host_coherent_retained_paper import FIELD,PROTOTYPE,PAPER
from native_v706_current_f423_three_lip_specimen import clock_screen,readmesh,actor_rows,rawhash

def sig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def a(c,k,n,d):
 x=np.empty(len(c)*n,dtype=d);c.foreach_get(k,x);return hashlib.sha256(x.tobytes()).hexdigest()
def ident(v):
 if isinstance(v,Matrix):
  assert len(v)==4 and all(len(v[r])==4 for r in range(4)),('unexpected Matrix dimensions',len(v))
  return [[float(v[r][c]) for c in range(4)]for r in range(4)]
 if hasattr(v,'name_full'):return [type(v).__name__,v.name_full]
 if isinstance(v,(str,bool,int,float))or v is None:return v
 if hasattr(v,'keys'):return {str(k):ident(v[k])for k in sorted(v.keys())}
 if hasattr(v,'__iter__'):return [ident(x)for x in v]
 raise AssertionError(type(v))
def props(o):return {str(k):ident(o[k])for k in sorted(o.keys())if k!='_RNA_UI'}
def drv(o):
 z=o.animation_data
 if z is None:return []
 return sorted([(f.data_path,f.array_index,f.driver.type,f.driver.expression,[(v.name,v.type,[(ident(t.id),t.data_path,t.bone_target,t.transform_type,t.transform_space,t.rotation_mode)for t in v.targets])for v in f.driver.variables])for f in z.drivers],key=lambda x:(x[0],x[1]))
TYPES={'FLOAT':('value',1,'<f4'),'INT':('value',1,'<i4'),'BOOLEAN':('value',1,'?'),'FLOAT_VECTOR':('vector',3,'<f4'),'FLOAT2':('vector',2,'<f4'),'FLOAT_COLOR':('color',4,'<f4'),'BYTE_COLOR':('color',4,'<f4'),'INT8':('value',1,'<i4'),'INT32_2D':('value',2,'<i4'),'QUATERNION':('value',4,'<f4'),'FLOAT4X4':('value',16,'<f4')}
def snapshot(bpy,S,D):
 clock=clock_screen(bpy,S,D);meshes={};slots={}
 for m in sorted(D.meshes,key=lambda x:x.name):
  fields={}
  for t in m.attributes:
   if t.name==FIELD:assert m.name==PROTOTYPE;continue
   assert t.data_type in TYPES,(m.name,t.name,t.data_type);k,n,d=TYPES[t.data_type];fields[t.name]=[t.domain,t.data_type,a(t.data,k,n,d)]
  k=m.shape_keys;keys=None if k is None else [k.use_relative,drv(k),props(k),[(q.name,q.relative_key.name if q.relative_key else None,q.value,q.slider_min,q.slider_max,q.mute,q.vertex_group,a(q.data,'co',3,'<f4'))for q in k.key_blocks]]
  meshes[m.name]=sig([a(m.vertices,'co',3,'<f4'),a(m.edges,'vertices',2,'<i4'),a(m.loops,'vertex_index',1,'<i4'),a(m.polygons,'loop_start',1,'<i4'),a(m.polygons,'loop_total',1,'<i4'),a(m.polygons,'material_index',1,'<i4'),a(m.polygons,'use_smooth',1,'?'),fields,keys,props(m)]);slots[m.name]=[None if x is None else x.name for x in m.materials]
 objects={o.name:sig([o.type,ident(o.data),ident(o.parent),o.parent_type,o.parent_bone,ident(o.matrix_basis),ident(o.matrix_parent_inverse),ident(o.matrix_world),o.hide_render,o.hide_viewport,props(o),drv(o),[(m.name,m.type,m.show_viewport,m.show_render,ident(getattr(m,'node_group',None)),props(m))for m in o.modifiers]])for o in S.objects}
 groups={g.name:sig([props(g),drv(g),sorted((n.name,n.bl_idname,n.label)for n in g.nodes),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)])for g in D.node_groups}
 v,f=readmesh(bpy,D.objects['Wood continuous bole · shared annual rings']);rows,pf,ids,loc=actor_rows(bpy,D.objects[PAPER]);assert len(v)==22913 and len(pf)==31268 and len(rows)==11
 evaluated={'host':rawhash(v),'host_faces':sig(f),'paper':{str(i):rawhash(q)for i,q in rows.items()},'paper_faces':sig(pf),'paper_ids':hashlib.sha256(np.asarray(ids,'<i4').tobytes()).hexdigest(),'paper_local':hashlib.sha256(np.asarray(loc,'<i4').tobytes()).hexdigest()}
 return {'raw_geometry_clocks':sig([meshes,objects,groups,props(clock),evaluated]),'mesh_count':len(meshes),'object_count':len(objects),'group_count':len(groups),'material_slots':slots,'evaluated':evaluated}
