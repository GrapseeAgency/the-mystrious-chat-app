"""Root-only distinct editable actual Jac integrated basal crown all ages.
Preserve all original root0 prior mesh data/keys, six original root objects
and all old actors/actions; six old root shells archived hidden and replaced
by one welded source mesh on original trunk actor. Original upper source
geometry exact. Requires complete source proof seal and actual mature optic
receipt; no final art claim. Independent author/stock modes."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import preserve_local,boolean_curves,lookup,readfc
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
COLL='Retained six original root axes | hidden crown'
MESH='Actual welded six-root crown | original upper trunk V1'
assert max(len(COLL.encode()),len(MESH.encode()))<=63
def main(mode,master,ms,rs,seal,sp,opt,op,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_JAC_INTEGRATED_ROOT_CROWN_ALL_AGE_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and not out.exists()
 assert sha(seal)==sp and sha(opt)==op
 F=json.loads(seal.read_bytes());O=json.loads(opt.read_bytes())
 assert F['actual_new_integrated_crown_full_source_seal_pass']and F['actual_full_halfdate_distal_and_low_branch_seating_pass']and F['actual_full_halfdate_other_wood_pass']and F['actual_old_inherited_latent_apical_contact_count']==1073 and O['actual_new_mature_source_sha256']=='495d7d2d640d3a9c933121d8af3720d97b19d54ca4418ad4859054889553c10b'and O['actual_no_saved_native_source']and O['mode']=='candidate'
 if mode=='author':assert O['actual_parent_master_sha256']==ms

 p=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-source-v1.json';zpath=p.parent/'actual-jac-integrated-root-crown-all-age-arrays-v1.npz'
 assert sha(p)=='a05b347e83ec036702e958e24c03c148ea8e4f189a328269866d9192f2185397'and sha(zpath)=='e1b932ef7afed49ea677aded877215fba1f7e519010b79728a43fde6e99c7f0e'
 with np.load(zpath,allow_pickle=False)as z:dates=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];faces=[flat[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 a=json.loads(master.with_suffix('.author.json').read_bytes());hist=a['stable_axis_history'];assert a['sha256']==ms and len(hist)==802
 E=orig.binding(D.parents[1],'jac');assert sha(E['arr'])==orig.RING_PINS['jac']['expected_ring_archive'];S=bpy.context.scene
 roots=[bpy.data.objects[hist[i]['native_object']]for i in range(7)];root=roots[0];old_root_mesh_name='Wood taper | 000';old_root_mesh=bpy.data.meshes[old_root_mesh_name]
 s0=D/'actual-rebuilt-supported-emergence-jac-v1/actual-distinct-supported-emergence-author-receipt.json';s=json.loads(s0.read_bytes())
 assert not any(r['axis']in range(1,7)for r in s['organ_rows'])and not any(w['parent']in range(1,7)for w in hist if w['parent']is not None)
 if mode=='author':
  q=D/'actual-jac-grounded-root-upper-host-native-stock-v1/actual-jac-grounded-root-upper-host-stock-receipt.json';assert sha(q)==rs;oldstock=json.loads(q.read_bytes());assert oldstock['master_sha256']==ms and oldstock['actual_grounded_root_upper_host_native_stock_pass']
  assert root.data==old_root_mesh and COLL not in bpy.data.collections and MESH not in bpy.data.meshes
 else:
  q=master.parent/'actual-integrated-root-crown-all-age-author-receipt.json';assert sha(q)==rs;oldstock=json.loads(q.read_bytes());assert oldstock['actual_saved_master_sha256']==ms and oldstock['actual_all_age_native_author_pass']
  assert root.data.name==MESH and old_root_mesh.use_fake_user
 # All 31,427 actual previous physical source keys retained even when old
 # root0 source mesh is archived as data rather than the active object.
 total=0;old_curves=[]
 m=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(m)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(E['arr'],allow_pickle=False)as z,np.load(m,allow_pickle=False)as M:
  for i,w in enumerate(hist):
   o=bpy.data.objects[w['native_object']];raw=z[f'axis_{i:04d}_rings'];t=M[f'axis_{i:04d}_rings']if f'axis_{i:04d}_rings'in M else raw;d=z[f'axis_{i:04d}_dates'];m=old_root_mesh if i==0 else o.data
   k=m.shape_keys;assert k and not k.use_relative and len(k.key_blocks)==len(t) and np.array_equal(coords(m.vertices,'co',3),t[0].reshape(-1,3))
   for b,x in zip(k.key_blocks,t):assert np.array_equal(coords(b.data,'co',3),x.reshape(-1,3));total+=1
   fc=k.animation_data.action.fcurves.find('eval_time');assert np.array_equal(coords(fc.keyframe_points,'co',2)[:,0],d)
   old_curves.append(hd(coords(fc.keyframe_points,'co',2)))
 assert total==31427
 organs=0
 for w in s['organ_rows']:
  o=bpy.data.objects[w['actor']];assert preserve_local(o)==w['preserved_local_action_fingerprint'] and o.data.name==w['mesh'];gates=boolean_curves(o)
  if w['new_visibility_gate']:assert np.array_equal(gates,np.asarray(w['new_visibility_gate'],dtype='f4'))
  else:assert hd(gates)==w['old_visibility_float32_sha256']
  organs+=1
 assert organs==9092
 if mode=='author':
  archive=bpy.data.collections.new(COLL);S.collection.children.link(archive);archive.hide_render=True;archive.hide_viewport=True
  for o in roots[1:]:
   assert o.data.name==f'Wood taper | {hist.index(next(w for w in hist if w["native_object"]==o.name)):03d}' and o.parent is None
   old=list(o.users_collection);archive.objects.link(o)
   for c in old:c.objects.unlink(o)
  old_root_mesh.use_fake_user=True
  m=bpy.data.meshes.new(MESH);m.from_pydata(V[0].tolist(),[],faces);m.update();m.materials.append(old_root_mesh.materials[0]);assert np.array_equal(coords(m.vertices,'co',3),V[0])and [tuple(f.vertices)for f in m.polygons]==[tuple(f)for f in faces]
  for f in m.polygons:f.use_smooth=True
  root.data=m
  for j,v in enumerate(V):
   k=root.shape_key_add(name=f'Actual integrated root crown | source date {int(dates[j]):03d}',from_mix=False);k.interpolation='KEY_LINEAR';k.data.foreach_set('co',v.reshape(-1));assert np.array_equal(coords(k.data,'co',3),v)
   if j==0:m.shape_keys.use_relative=False
  k=m.shape_keys;fx=np.asarray([b.frame for b in k.key_blocks],dtype='f4');assert np.all(np.diff(fx)>0)
  for f,x in zip(dates,fx):k.eval_time=float(x);k.keyframe_insert(data_path='eval_time',frame=float(f))
  fc=k.animation_data.action.fcurves.find('eval_time')
  for t in fc.keyframe_points:t.interpolation='LINEAR'
  fc.update()
 else:archive=bpy.data.collections[COLL];m=root.data;k=m.shape_keys
 assert archive.hide_viewport and archive.hide_render and len(archive.objects)==6 and set(o.name for o in archive.objects)==set(o.name for o in roots[1:])and all(list(o.users_collection)==[archive]for o in roots[1:])
 assert m.name==MESH and len(m.materials)==1 and m.materials[0]==old_root_mesh.materials[0]and not k.use_relative
 assert len(m.vertices)==4225 and len(m.polygons)==4357 and len(k.key_blocks)==58 and np.array_equal(coords(m.vertices,'co',3),V[0])and [tuple(f.vertices)for f in m.polygons]==[tuple(f)for f in faces]
 for b,x in zip(k.key_blocks,V):assert np.array_equal(coords(b.data,'co',3),x)
 fc=k.animation_data.action.fcurves.find('eval_time');fx=np.asarray([b.frame for b in k.key_blocks],dtype='f4');assert np.array_equal(coords(fc.keyframe_points,'co',2),np.column_stack((dates,fx)))and all(t.interpolation=='LINEAR'for t in fc.keyframe_points)
 frame0=S.frame_current;checks=[]
 for f in (1.,43.,114.5,115.,220.5,221.,338.,450.5,451.,474.,840.):
  S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=root.evaluated_get(dg);mesh=ev.to_mesh()
  try:
   want=E['sample'](dates,V,f);got=coords(mesh.vertices,'co',3);err=float(np.max(np.abs(got.astype('f8')-want)))
   assert got.shape==want.shape and err<5e-7 and [tuple(f.vertices)for f in mesh.polygons]==[tuple(f)for f in faces]
   checks.append(dict(frame=f,actual_native_source_max_coordinate_error_m=err,actual_native_vertex_count=len(got),actual_native_polygon_count=len(mesh.polygons)))
  finally:ev.to_mesh_clear()
 S.frame_set(frame0)
 report=dict(scope='Actual editable integrated six-root crown all-age native author/readback. Old root0 original data and all six root objects archived untouched, old 31,427 original keys and all9,092 organ local/gates exact, source new58 keys and source sampled native positions. No final artistic acceptance.',actual_source_all_age_receipt_sha256=sha(p),actual_source_full_contact_seal_sha256=sp,actual_native_mature_optic_receipt_sha256=op,actual_historical_old_native_wood_keys_preserved=total,actual_old_shape_time_64hash_sha256=hs(old_curves),actual_original_organ_action_rows_preserved=organs,actual_new_native_shape_keys=len(k.key_blocks),actual_new_native_vertices=len(m.vertices),actual_new_native_faces=len(m.polygons),actual_old_mesh_archived=old_root_mesh.name,actual_old_root_actors_hidden_archived=[x.name for x in roots[1:]],actual_native_source_samples=checks,actual_native_full_artistic_acceptance_held=True)
 if mode=='stock':
  assert report['actual_old_shape_time_64hash_sha256']==oldstock['actual_old_shape_time_64hash_sha256'];out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_integrated_root_crown_all_age_native_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_integrated_root_crown_all_age_v1']=report;a['master']=out.name
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-integrated-root-crown-all-age-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_all_age_native_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,s,sh,o,oh,out,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(s).resolve(),sh,Path(o).resolve(),oh,Path(out).resolve(),p)
