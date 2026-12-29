"""Root-coordinated editable native f188 static diagnostic adapter.
No Blender process launch, no save or render in this module. Caller
supplies original AP material slots/habitat scene and root-only guard.
Reconstructed typed data are temporary, never a GitHub binary dependency.
This is 33/239 verified rooted source, not complete whole lifecycle."""
import json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from floral_ap3_camellia_rooted33_239_compact_v2_dec29 import source,material
from floral_ap3_camellia_rooted33_native_fields_dec29 import fields
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import make_context,donor
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
import floral_ap3_camellia_typed_lossless_source_pack_dec29 as pack
def sha(b):return hashlib.sha256(b).hexdigest()
def hfile(p):return sha(p.read_bytes())
def read_mesh(o):
 me=o.data;P=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',P);return P.reshape((-1,3)),[tuple(p.vertices)for p in me.polygons]
def native_points_field(me,name,data):
 if data.dtype.kind=='i':
  a=me.attributes.new(name,'INT','POINT');v=np.asarray(data,dtype='<i4');a.data.foreach_set('value',v);out=np.empty(v.shape,dtype='<i4');a.data.foreach_get('value',out)
 elif data.ndim==2:
  a=me.attributes.new(name,'FLOAT_VECTOR','POINT');v=np.asarray(data,dtype='<f4').ravel();a.data.foreach_set('vector',v);out=np.empty(v.shape,dtype='<f4');a.data.foreach_get('vector',out)
 else:
  a=me.attributes.new(name,'FLOAT','POINT');v=np.asarray(data,dtype='<f4');a.data.foreach_set('value',v);out=np.empty(v.shape,dtype='<f4');a.data.foreach_get('value',out)
 assert np.array_equal(v,out),name;return sha(out.tobytes())
def prepare(pack_dir):
 P0=D/'floral-ap3-camellia-rooted33-239-compact-v2-dec29-proof.json';F0=D/'floral-ap3-camellia-rooted33-native-fields-dec29-proof.json'
 assert hfile(P0)=='9ef3c66d5802b6135cb138d63b3228283914a919b33e4eecad73ff07c77f374b' and hfile(F0)=='4192a562fbe084050e0fe26860677cc682f95472ff023214c3fb8bb1ab4d265a'
 P=json.load(open(P0));A=json.load(open(F0));old=pack.D;pack.D=Path(pack_dir)
 try:
  V,F,actors,held,meta,notes=source();att,detail=fields(V,F,meta,notes);B=material(actors)
 finally:pack.D=old
 assert phash(V)==P['world_sha256']==A['world_sha256']and raw64(V)==A['actual_wood_world_float64_sha256']and fhash(F)==P['faces_sha256']==A['faces_sha256'];assert detail==A['actual_detail']
 for n,x in att.items():assert sha(x.tobytes())==A['actual_fields'][n]['sha256']
 B.update(world_sha256=phash(V),faces_sha256=fhash(F));b=(json.dumps(B,sort_keys=True,indent=2)+'\n').encode();assert len(b)==P['actual_generated_material_bytes']and sha(b)==P['actual_generated_material_sha256']
 rows={x['name']:x for x in B['actual_actors']};proof={x['name']:x for x in P['actual_actors']};assert len(actors)==len(rows)==len(proof)==239 and set(actors)==set(rows)==set(proof) and len(held)==10
 for n,x in actors.items():
  r=proof[n];assert raw64(x['points'])==r['actual_world_float64_sha256']and phash(x['points'])==r['world_sha256']==rows[n]['world_sha256']and fhash(x['faces'])==r['faces_sha256']==rows[n]['faces_sha256'] and sha(json.dumps(rows[n],sort_keys=True,separators=(',',':')).encode())==r['actual_material_row_sha256']
 return V,F,att,actors,rows,P,A,B
def build(scene,bpy,materials,M,wood_collection,leaf_collection,pack_dir):
 V,F,att,actors,rows,P,A,B=prepare(pack_dir);assert scene.name
 scene.frame_start=scene.frame_end=188;scene.frame_set(188);scene['actual_source_frame']=188;scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True;scene['actual_verified_original_branch_count']=33;scene['actual_verified_original_foliage_actor_count']=239;scene['actual_remaining_original_visible_leaf_actor_count']=69;scene['actual_remaining_original_visible_nonleaf_actor_count']=1;scene['actual_scope']='Rooted 33/239 diagnostic: remaining legacy source and visual lifecycle held'
 me=bpy.data.meshes.new('Exact f188 source 33 original rooted branch patches');me.from_pydata(V,[],F);me.update();me.materials.append(materials[M['cam_bark']]);me.polygons.foreach_set('use_smooth',[True]*len(F));fh={n:native_points_field(me,n,x)for n,x in att.items()}
 core=bpy.data.objects.new('Exact f188 typed rooted cambial source',me);wood_collection.objects.link(core);v,f=read_mesh(core);assert phash(v)==P['world_sha256']and fhash(f)==P['faces_sha256'];core['actual_source_raw_sha256']=P['world_sha256']
 cfg,axes,sites,skin,_,org,rotation=make_context();reverse={v:k for k,v in M.items()};native=[]
 for n,x in actors.items():
  row=rows[n];i=row['original_site'];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k==row['kind']and w==row['actual_source_scale']and fhash(g.f)==fhash(x['faces']);mat_names=[reverse[j]for j in g.mi];assert sha(json.dumps(mat_names,separators=(',',':')).encode())==row['actual_source_material_names_sha256']
  g.v=[tuple(q)for q in x['points']];mesh=g.mesh(bpy,'Exact f188 original donor '+n,materials);o=bpy.data.objects.new('Exact f188 source '+n,mesh);leaf_collection.objects.link(o);o.color=row['actual_leaf_source_state'];o['source_site_id']=i;o['source_parent_axis_id']=row['original_axis'];o['source_original_birth']=row['original_birth'];o['source_original_station']=row['original_station'];o['actual_static_source_geometry']=True
  pp,ff=read_mesh(o);assert phash(pp)==row['world_sha256']and fhash(ff)==row['faces_sha256'];assert list(mesh.polygons[i].material_index for i in range(len(mesh.polygons)))==g.mi
  for field in ('cam_leaf_metres','cam_leaf_uv'):
   ar=np.empty(len(mesh.vertices)*3,dtype='<f4');mesh.attributes[field].data.foreach_get('vector',ar);assert sha(ar.tobytes())==row['actual_leaf_local_fields'][field]['native_float32_sha256']
  native.append(dict(name=n,actual_native_world_sha256=phash(pp),actual_native_faces_sha256=fhash(ff),original_material_names_sha256=row['actual_source_material_names_sha256']))
 assert len(native)==239;return dict(scope='Exact native mesh/field build only, no full optical or lifecycle acceptance',actual_native_wood_sha256=phash(v),actual_native_faces_sha256=fhash(f),actual_native_wood_fields=fh,actual_native_donors=native)
def verify_existing(scene,pack_dir):
 V,F,att,actors,rows,P,A,B=prepare(pack_dir);assert scene.frame_current==188 and scene['not_whole_tree_master']and scene['not_animated_lifecycle'];core=scene.objects['Exact f188 typed rooted cambial source'];v,f=read_mesh(core);assert phash(v)==P['world_sha256']and fhash(f)==P['faces_sha256'];native=[]
 for n,x in att.items():
  dtype='<i4' if x.dtype.kind=='i' else '<f4';prop='vector' if x.ndim==2 else 'value';expected=np.asarray(x,dtype=dtype).ravel();actual=np.empty(expected.shape,dtype=dtype);core.data.attributes[n].data.foreach_get(prop,actual);assert np.array_equal(actual,expected),n

 for n,row in rows.items():
  o=scene.objects['Exact f188 source '+n];v,f=read_mesh(o);assert phash(v)==row['world_sha256']and fhash(f)==row['faces_sha256'];assert np.array_equal(np.asarray(o.color,dtype='<f4'),np.asarray(row['actual_leaf_source_state'],dtype='<f4'));actual_names=[o.data.materials[p.material_index].name for p in o.data.polygons];assert sha(json.dumps(actual_names,separators=(',',':')).encode())==row['actual_source_material_names_sha256']
  for field in ('cam_leaf_metres','cam_leaf_uv'):
   ar=np.empty(len(o.data.vertices)*3,dtype='<f4');o.data.attributes[field].data.foreach_get('vector',ar);assert sha(ar.tobytes())==row['actual_leaf_local_fields'][field]['native_float32_sha256']
  native.append(dict(name=n,actual_native_world_sha256=phash(v),actual_native_faces_sha256=fhash(f)))
 return native
