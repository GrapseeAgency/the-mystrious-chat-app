"""Actual connected physical cortex native attachment source module.
Only callable after exact source point proof and independent whole swept
strict solid-interior/other-ribbon source clearance. Current exact V47 or
V231 mother source key hashes required; build 20 real living outer ridge
shape keys and same original woodwind/evaluated scene-age field. Actual
local mature-tissue birth and mother physical chart on each source host.
No native launch or root/material mutation by this module itself."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
AGE='anuxeve_actual_evaluated_wood_growth_age';BIRTH='cambial_bark_birth_age';FLOW='cambial_bark_axis_flow';RAD='living_bark_radial_metres';AX='living_bark_axial_metres'
R=Path(__file__).resolve().parent.parent
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def build(mother,scene,stage,species,planfile,plan_sha,point_proof,point_sha,strictfile,strict_sha,position_cache,cache_sha,name_suffix):
 import bpy
 for p,h in ((planfile,plan_sha),(point_proof,point_sha),(strictfile,strict_sha)):need(sha(p)==h,'actual exact source geometry/strict evidence '+p.name)
 plan=json.loads(planfile.read_text());proof=json.loads(point_proof.read_text());strict=json.loads(strictfile.read_text());need(proof['actual_plan_sha256']==plan_sha and strict['actual_source_connected_ribbon_plan_sha256']==plan_sha and strict['actual_source_point_proof_sha256']==point_sha and len(strict['actual_39_source_samples'])==39 and not strict['actual_strict_crossing_holds'],'actual exact independently strict connected physical cortex source candidate')
 if species=='ginkgo':
  from ginkgo_v57_connected_longitudinal_physical_cortex_ribbons_source import point,V47
  need(plan['actual_original_recessed_root_source_proof_sha256']==V47 and strict['actual_original_recessed_root_proof_sha256']==V47,'actual V47 mother source')
 else:
  sys.path.insert(0,str(R/'sweetgum-trunk-physical-cork-geometry-v3'));from sweetgum_v37_connected_narrow_nonpeeling_physical_cork_ribbons_source import point,V231
  need(plan['actual_original_recessed_root_source_proof_sha256']==V231 and strict['actual_original_recessed_root_proof_sha256']==V231,'actual V231 mother source')
 manifest=position_cache/'Connected-Cortex-Source-Position-Cache.json';need(sha(manifest)==cache_sha,'exact actual source-derived connected cortex cache manifest');cm=json.loads(manifest.read_text());need(cm['actual_source_plan_sha256']==plan_sha and cm['actual_source_point_proof_sha256']==point_sha and cm['actual_source_strict_proof_sha256']==strict_sha and cm['actual_original_root_source_sha256']==plan['actual_original_recessed_root_source_proof_sha256']and len(cm['members'])==20 and {q.name for q in position_cache.iterdir()}==set(cm['members'])|{manifest.name},'actual exact independent source-derived connected cortex position cache roster');sys.path.insert(0,str(stage));need(sha(stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','actual exact native source age/wind module')
 from botanical_nodes import prop_driver,woodwind,AGE as SOCKET
 from botanical_presets import SPEC
 vertices=plan['actual_source_vertices'];hosts=np.asarray(plan['actual_host_vertex_ids'],np.int32);ages=[r['age']for r in plan['actual_source_key_rows']];me=mother.data;need(len(me.shape_keys.key_blocks)==20 and len(ages)==20,'actual complete mother lifecycle source keys')
 allpos=[];rows=[]
 for i,(age,k,r) in enumerate(zip(ages,me.shape_keys.key_blocks,plan['actual_source_key_rows'])):
  V=np.empty((len(k.data),3),np.float32);k.data.foreach_get('co',V.reshape(-1));need(digest(V[hosts])==r['source_host_vertices_sha256'],'actual native source host coordinates exact for connected cortex')
  f=position_cache/f'Connected-Cortex-Key-{i:02d}.f32le';h=cm['members'][f.name];need(f.is_file()and not f.is_symlink()and f.stat().st_size==h['bytes']and sha(f)==h['sha256']==r['actual_physical_ribbon_source_positions_sha256']and h['shape']==[len(vertices),3]and h['age']==age,'actual exact derived source connected cortex position member');Q=np.fromfile(f,dtype='<f4').reshape(len(vertices),3);need(digest(Q)==r['actual_physical_ribbon_source_positions_sha256'],'actual exact original source connected cortex positions');allpos.append(Q);rows.append({'age':age,'actual_native_mother_host_sha256':digest(V[hosts]),'actual_native_connected_cortex_positions_sha256':digest(Q)})
 need(name_suffix in ('trunk-ridges','root-ridges'),'actual distinct attached native skin domain');name=f'Living connected longitudinal {species} cortex | {name_suffix} | actual shared anatomical rings';need(name not in bpy.data.objects,'fresh actual native connected skin object')
 m=bpy.data.meshes.new(name);m.from_pydata(allpos[0].tolist(),[],plan['actual_faces']);m.update();o=bpy.data.objects.new(name,m);bpy.data.collections['01 | The same living plant'].objects.link(o)
 for f in m.polygons:f.use_smooth=True
 charts={}
 for n in (FLOW,RAD,AX):
  at=me.attributes[n];k0=3 if at.data_type=='FLOAT_VECTOR'else 1;p0='vector'if k0==3 else'value';v=np.empty((len(at.data),k0),np.float32);at.data.foreach_get(p0,v.reshape(-1));out=[]
  for q in vertices:
   ids=np.asarray(q['primary_host']);u,b=q['uv'];R0=v[ids].astype(float);z=(1-u)*(1-b)*R0[0]+u*(1-b)*R0[1]+u*b*R0[2]+(1-u)*b*R0[3]
   if q['secondary_host'] is not None:
    R1=v[np.asarray(q['secondary_host'])].astype(float);d=q['secondary_v'];z1=(1-u)*(1-d)*R1[0]+u*(1-d)*R1[1]+u*d*R1[2]+(1-u)*d*R1[3];need(np.linalg.norm(z-z1)<2e-6,'actual shared old source ring edge bark chart continuous')
   if n==FLOW:z/=max(np.linalg.norm(z),1e-12)
   out.append(z)
  Q=np.asarray(out,np.float32);f=m.attributes.new(n,at.data_type,'POINT');f.data.foreach_set(p0,Q.reshape(-1));charts[n]=digest(Q)
 # Physical new source local tissue birth was evaluated from the actual
 # original fractional anatomical ring station (not global age). Exact
 # same array drives material visibility and source geometry maturity.
 birth=np.asarray([q['local_birth_age']for q in vertices],np.float32);a0=m.attributes.new(BIRTH,'FLOAT','POINT');a0.data.foreach_set('value',birth);charts[BIRTH]=digest(birth)
 o.shape_key_add(name='Basis | actual connected old cortex source')
 for i,b in enumerate(ages[1:],1):
  k=o.shape_key_add(name=f'Age {i:02d} | true attached longitudinal cortex');k.data.foreach_set('co',allpos[i].reshape(-1));aa=ages[i-1];n=ages[i+1]if i+1<len(ages)else 1.;expr=f'max(0,min(1,(v-{aa:.7f})/{b-aa:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))';prop_driver(k,'value',scene,SOCKET,expr)
 woodwind(o,scene,SPEC[species]);t=o.modifiers[0].node_group;g=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');l=z.inputs['Geometry'].links[0];src=l.from_socket;t.links.remove(l);n=t.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type='FLOAT';n.domain='POINT';n.inputs['Name'].default_value=AGE;t.links.new(src,n.inputs['Geometry']);v=next(x for x in n.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));t.links.new(g.outputs['Growth age'],v);t.links.new(n.outputs['Geometry'],z.inputs['Geometry'])
 o['Source']='True connected longitudinal physical old cortex on exact original anatomical ring quad edges; whole strict source clearance verified; local life age drives geometry/material.'
 return o,{'actual_connected_skin_source_plan_sha256':plan_sha,'actual_connected_skin_derived_cache_sha256':cache_sha,'actual_connected_skin_strict_source_sha256':strict_sha,'actual_native_connected_skin_shape_keys':rows,'actual_native_connected_skin_chart_source_sha256':charts,'actual_native_connected_skin_vertices':len(m.vertices),'actual_native_connected_skin_faces':len(m.polygons)}
