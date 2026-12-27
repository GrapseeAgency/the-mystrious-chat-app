"""Exact native ground-clod/grass attachment source on actual current
triangulated physical terrain. Original whole mother/source geometry left
unchanged; all20 actual soil keys and source detail positions hash verified.
Real source palette and rooted physical grass/earth geometry, no native
launch. Source positive root/contact terrain & clod clearance required."""
import json,math,hashlib,sys
from pathlib import Path
import numpy as np
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def heights(u,Z,x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);ix=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2);iy=np.clip(np.searchsorted(u,y,side='right')-1,0,len(u)-2);s=(x-u[ix])/(u[ix+1]-u[ix]);t=(y-u[iy])/(u[iy+1]-u[iy]);a=Z[iy,ix];b=Z[iy,ix+1];c=Z[iy+1,ix+1];d=Z[iy+1,ix];h0=np.where(s>=t,(1-s)*a+(s-t)*b+t*c,(1-t)*a+s*c+(t-s)*d);h1=np.where(s+t<=1,(1-s-t)*a+s*b+t*d,(1-t)*b+(s+t-1)*c+(1-s)*d);return np.minimum(h0,h1),np.maximum(h0,h1)
def positions(u,Z,age,objrows):
 out=[]
 for r in objrows:
  P=np.asarray(r['xy']);ph=r['phase']
  if r['type']=='clod':
   A=ph+np.arange(7)*math.tau/7;dir=np.c_[np.cos(A),np.sin(A)];rad=r['radius_m']*np.asarray(r['edge_radius_variation']);lo=P+dir*rad[:,None];up=P+dir*.66*rad[:,None];l0,l1=heights(u,Z,lo[:,0],lo[:,1]);z0,z1=heights(u,Z,up[:,0],up[:,1]);h=r['height_m'];V=np.vstack((np.c_[lo,l0-.0012],np.c_[up,z1+h*(.46+.18*np.sin(A*2.+ph))],np.r_[P,heights(u,Z,P[0],P[1])[1]+h]));out.extend(V)
  else:
   for j in range(r['blade_count']):
    a0=ph+j*2.399963229;d=np.array([math.cos(a0),math.sin(a0)]);side=np.array([-d[1],d[0]]);c=P+d*r['tuft_radius_m']*.43;wid=.0021+.0022*(.5+.5*math.sin(a0*1.3));h=r['height_m']*(.76+.24*math.sin(a0*2.1))*(.78+.22*float(np.clip(age/.35,0,1)));lean=r['lean_m'];xy0=c+side*wid;xy1=c-side*wid;z0=heights(u,Z,xy0[0],xy0[1])[1];z1=heights(u,Z,xy1[0],xy1[1])[1];zt=heights(u,Z,c[0],c[1])[1];out.extend((np.r_[xy0,z0-.0003],np.r_[xy1,z1-.0003],np.r_[c-side*wid*.48+d*lean*.34,zt+h*.65],np.r_[c+side*wid*.48+d*lean*.34,zt+h*.65],np.r_[c+d*lean,zt+h]))
 return np.asarray(out,np.float32)
def srgb(c):
 def f(x):a=x/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
 return tuple(f(x)for x in c)+(1.,)
def build(soil,scene,stage,species,planfile,plan_sha,proof_file,proof_sha,soil_proof_file,soil_sha):
 import bpy
 for f,h in ((planfile,plan_sha),(proof_file,proof_sha),(soil_proof_file,soil_sha)):need(sha(f)==h,'actual exact source detail and physical soil proof '+f.name)
 plan=json.loads(planfile.read_text());proof=json.loads(proof_file.read_text());sp=json.loads(soil_proof_file.read_text());need(proof['actual_plan_sha256']==plan_sha and plan['actual_soil_source_sha256']==soil_sha and not sp['held_new_possible_floating_or_unburied_tips']and proof['actual_max_base_above_terrain_m']<=0 and proof['actual_min_crown_above_terrain_m']>0,'actual positive exact source physical ground/detail support')
 need(len(soil.data.vertices)==73441 and len(soil.data.polygons)==72900 and len(soil.data.shape_keys.key_blocks)==20 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)),'actual exact native refined physical terrain')
 sys.path.insert(0,str(stage));need(sha(stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','actual exact original age field builder');from botanical_nodes import prop_driver,AGE,G
 u=makegrid();rows=plan['actual_source_object_rows'];P=[];out=[]
 for i,(k,r,s)in enumerate(zip(soil.data.shape_keys.key_blocks,plan['actual_source_shape_key_rows'],sp['actual_new_soil_shape_keys'])):
  V=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',V);need(digest(V)==s['actual_new_soil_xyz_sha256']and r['age']==s['age'],'actual exact current physical terrain source key');Z=V.reshape(len(u),len(u),3)[:,:,2].astype(float);Q=positions(u,Z,r['age'],rows);need(digest(Q)==r['actual_ground_detail_shape_sha256'],'actual exact source physical loam crumb / grass geometry positions');P.append(Q);out.append({'age':r['age'],'actual_native_soil_key_sha256':digest(V),'actual_native_ground_detail_key_sha256':digest(Q)})
 name=f'Actual root-side loam crumbs and rooted meadow blades | {species}';need(name not in bpy.data.objects,'fresh actual source physical ground detail object')
 me=bpy.data.meshes.new(name);me.from_pydata(P[0].tolist(),[],plan['actual_faces']);me.update();o=bpy.data.objects.new(name,me);bpy.data.collections['03 | Rooted natural meadow and daylight'].objects.link(o)
 for i,(c,r)in enumerate(zip(plan['actual_artist_material_palette_srgb'],plan['actual_artist_material_roughness'])):
  m=bpy.data.materials.new(f'Actual {species} loam/grass physical detail {i}');m.use_nodes=True;bs=next(x for x in m.node_tree.nodes if x.bl_idname=='ShaderNodeBsdfPrincipled');bs.inputs['Base Color'].default_value=srgb(c);bs.inputs['Roughness'].default_value=r;bs.inputs['Specular IOR Level'].default_value=.22 if i<5 else .28;me.materials.append(m)
 ix=np.asarray(plan['actual_material_indices'],np.int32);need(len(ix)==len(me.polygons),'actual source exact clod/grass face material roles');me.polygons.foreach_set('material_index',ix)
 # Clods intentionally irregular faceted micro geometry; blades retain
 # source surface faces. No fake spherical pebbles or painted tufts.
 for f in me.polygons:f.use_smooth=f.material_index>=5
 o.shape_key_add(name='Basis | true rooted ground source')
 ages=[r['age']for r in out]
 for i,b in enumerate(ages[1:],1):
  q=o.shape_key_add(name=f'Age {i:02d} | rooted real soil details');q.data.foreach_set('co',P[i].reshape(-1));l=ages[i-1];n=ages[i+1]if i+1<len(ages)else 1.;expr=f'max(0,min(1,(v-{l:.7f})/{b-l:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))';prop_driver(q,'value',scene,AGE,expr)
 gg=G('Actual evaluated soil age | rooted real ground details',True);store=gg.node('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='anuxeve_actual_ground_detail_growth_age';gg.set(store.inputs['Geometry'],gg.a.outputs['Geometry']);v=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled);gg.set(v,gg.a.outputs[AGE]);gg.finish(o,scene,store.outputs['Geometry'])
 return o,{'actual_ground_detail_plan_source_sha256':plan_sha,'actual_ground_detail_point_source_proof_sha256':proof_sha,'actual_native_ground_detail_shape_keys':out,'actual_native_ground_detail_vertices':len(me.vertices),'actual_native_ground_detail_faces':len(me.polygons),'actual_native_source_ground_detail_face_roles_sha256':digest(ix)}
