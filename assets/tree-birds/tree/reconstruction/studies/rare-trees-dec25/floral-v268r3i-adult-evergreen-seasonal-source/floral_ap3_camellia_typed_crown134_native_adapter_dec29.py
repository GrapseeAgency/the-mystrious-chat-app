"""Root-coordinated editable native f188 static diagnostic adapter.
No Blender process launch, no save or render in this module. Caller
supplies original AP material slots/habitat scene and root-only guard.
Reconstructed typed data are temporary, never a GitHub binary dependency.
This is 28/134 verified rooted source, not complete whole lifecycle."""
import json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from floral_ap3_camellia_typed_main_leader_original_foliage_dec29 import source as upper_source
from floral_ap3_camellia_typed_crown_native_fields_dec29 import fields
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
 p=D/'floral-ap3-camellia-typed-rooted-crown-f188-dec29-proof.json';a=D/'floral-ap3-camellia-typed-crown-native-fields-dec29-proof.json';b=D/'floral-ap3-camellia-typed-crown134-native-donor-material-dec29-proof.json'
 assert hfile(p)=='859aa85663f4f82e1820dfdf81686f318c1839a6f214236fa4c715764336f27d' and hfile(a)=='77abf0aac37379296f7be3040199e2f224dfbc08736ddebc552af61bb3cfea55' and hfile(b)=='68c33aae2f84747225e2acac1cd57dccbb8bc1f354199b4307a9a9bdbe7f3993'
 P=json.load(open(p));A=json.load(open(a));B=json.load(open(b));assert P['pass_local'];old=pack.D;pack.D=Path(pack_dir)
 try:
  V,F,groups,old,new,detail,skin=upper_source();base=np.asarray(skin.positions(188));groups['main_leader20']=dict(actors=new)
  U=D/'floral-ap3-camellia-typed-main-leader-original-foliage-dec29-proof.json';assert hfile(U)=='0dc17598c62635956a0139e085e85999bbdb5640089c940f3ce0678a3095d83c';u=json.load(open(U));assert u['pass_local'] and all(phash(new[x['name']]['points'])==x['world_sha256'] and fhash(new[x['name']]['faces'])==x['faces_sha256'] for x in u['actual_actors'])
 finally:pack.D=old
 assert phash(V)==P['world_sha256']and raw64(V)==P['actual_source']['actual_candidate_world_float64_sha256']and fhash(F)==P['faces_sha256'];cfg,axes,sites,skin,att,detail=fields(V,F,base);assert detail==A['actual_detail']
 for n,x in att.items():assert sha(x.tobytes())==A['actual_fields'][n]['sha256']
 actors={n:x for v in groups.values()for n,x in v['actors'].items()};rows={x['name']:x for x in B['actual_actors']};assert len(actors)==len(rows)==134 and set(actors)==set(rows) and all(phash(x['points'])==rows[n]['world_sha256']and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in actors.items())
 return V,F,att,actors,rows,P,A,B
def build(scene,bpy,materials,M,wood_collection,leaf_collection,pack_dir):
 V,F,att,actors,rows,P,A,B=prepare(pack_dir);assert scene.name
 scene.frame_start=scene.frame_end=188;scene.frame_set(188);scene['actual_source_frame']=188;scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True;scene['actual_verified_original_branch_count']=28;scene['actual_verified_original_foliage_actor_count']=134;scene['actual_remaining_original_visible_leaf_actor_count']=174;scene['actual_remaining_original_visible_nonleaf_actor_count']=1;scene['actual_scope']='Rooted 28/134 diagnostic: remaining legacy source and visual lifecycle held'
 me=bpy.data.meshes.new('Exact f188 source 28 original rooted branch patches');me.from_pydata(V,[],F);me.update();me.materials.append(materials[M['cam_bark']]);me.polygons.foreach_set('use_smooth',[True]*len(F));fh={n:native_points_field(me,n,x)for n,x in att.items()}
 core=bpy.data.objects.new('Exact f188 typed rooted cambial source',me);wood_collection.objects.link(core);v,f=read_mesh(core);assert phash(v)==P['world_sha256']and fhash(f)==P['faces_sha256'];core['actual_source_raw_sha256']=P['world_sha256']
 cfg,axes,sites,skin,_,org,rotation=make_context();reverse={v:k for k,v in M.items()};native=[]
 for n,x in actors.items():
  row=rows[n];i=row['original_site'];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k==row['kind']and w==row['actual_source_scale']and fhash(g.f)==fhash(x['faces']);mat_names=[reverse[j]for j in g.mi];assert sha(json.dumps(mat_names,separators=(',',':')).encode())==row['actual_source_material_names_sha256']
  g.v=[tuple(q)for q in x['points']];mesh=g.mesh(bpy,'Exact f188 original donor '+n,materials);o=bpy.data.objects.new('Exact f188 source '+n,mesh);leaf_collection.objects.link(o);o.color=row['actual_leaf_source_state'];o['source_site_id']=i;o['source_parent_axis_id']=row['original_axis'];o['source_original_birth']=row['original_birth'];o['source_original_station']=row['original_station'];o['actual_static_source_geometry']=True
  pp,ff=read_mesh(o);assert phash(pp)==row['world_sha256']and fhash(ff)==row['faces_sha256'];assert list(mesh.polygons[i].material_index for i in range(len(mesh.polygons)))==g.mi
  for field in ('cam_leaf_metres','cam_leaf_uv'):
   ar=np.empty(len(mesh.vertices)*3,dtype='<f4');mesh.attributes[field].data.foreach_get('vector',ar);assert sha(ar.tobytes())==row['actual_leaf_local_fields'][field]['native_float32_sha256']
  native.append(dict(name=n,actual_native_world_sha256=phash(pp),actual_native_faces_sha256=fhash(ff),original_material_names_sha256=row['actual_source_material_names_sha256']))
 assert len(native)==134;return dict(scope='Exact native mesh/field build only, no full optical or lifecycle acceptance',actual_native_wood_sha256=phash(v),actual_native_faces_sha256=fhash(f),actual_native_wood_fields=fh,actual_native_donors=native)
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
