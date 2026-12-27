"""Actual young Silk leaf actor native author/reopen. Nine planned proximal
petiole stem-surface seats with individual growth/decline and original real
compound nursery donor. No ancestral actor/action edits, no optics claim."""
from pathlib import Path
import json,sys,hashlib
import bpy,numpy as np
from mathutils import Quaternion
D=Path(__file__).resolve().parent
HFILE=D.parent/'actual-temporal-periderm-source-study/author_temporal_periderm_material_only.py'
PP=D/'actual-silk-upper-juvenile-leaf-source-v3/actual-silk-upper-juvenile-leaf-source-receipt.json';PN=PP.parent/'actual-silk-upper-juvenile-leaf-source-v1.npz'
QP=D/'actual-silk-upper-juvenile-leaf-source-quaternion-v1/actual-quaternion-source-receipt.json';QN=QP.parent/'actual-silk-upper-juvenile-native-quaternion-v1.npz'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def co(c,key,n):
 a=np.empty(len(c)*n,dtype='f4');c.foreach_get(key,a);return a.reshape(-1,n)
def snapshot(H,new):
 s=bpy.context.scene;rows={}
 def nm(x):return x.name if x else None
 for o in s.objects:
  if o.name in new:continue
  rows[o.name]=(o.type,nm(o.data),nm(o.parent),o.parent_type,tuple(tuple(x)for x in o.matrix_parent_inverse),o.rotation_mode,H['native_actions'](o),tuple((m.name,m.type)for m in o.modifiers),tuple((c.name,c.type)for c in o.constraints),tuple(sorted(c.name for c in o.users_collection)),tuple((v.link,nm(v.material))for v in o.material_slots))
 meshes={o.data.name:o.data for o in s.objects if o.type=='MESH'and o.name not in new}
 return dict(actor_count=len(rows),actual_original_actor_data_and_action_sha256=hs(rows),actual_original_mesh_count=len(meshes),actual_original_mesh_stock_sha256=hs({n:H['skin'](m)for n,m in meshes.items()}),actual_original_camera=s.camera.name,actual_original_world=s.world.name,actual_original_clock=[s.frame_start,s.frame_end,s.render.fps,s.frame_current])
def payload(o,path,j,xy,mode,interp='LINEAR'):
 ac=o.animation_data.action;f=ac.fcurves.find(path,index=j)
 if mode=='author':
  assert f is None;f=ac.fcurves.new(path,index=j);f.keyframe_points.add(len(xy));f.keyframe_points.foreach_set('co',xy.reshape(-1))
  for k in f.keyframe_points:k.interpolation=interp
  f.extrapolation='CONSTANT';f.update()
 assert f and np.array_equal(co(f.keyframe_points,'co',2),xy)and f.extrapolation=='CONSTANT'and all(k.interpolation==interp for k in f.keyframe_points)
 return hd(xy)
def main(mode,master,ms,rs,sealsha,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_ACTUAL_YOUNG_LEAF_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and not out.exists()
 assert sha(PP)=='7a373ecfb032719811520efa03d07e95409b58bdf3e81b0179064f87a71693ea'and sha(PN)=='4186909d7a8499d205f025f64a6eb840ebd108489341a92f7a22e242203295e7'and sha(QP)=='d49e718d06918f8eb7c3afaeb4af2e734439992cb9b155f26b369e284b2f3c0b'and sha(QN)=='d425804dc30e582fa5a7bc140bb45318725ca0a84a65d4cecf39be1c0fb085fa'
 seal=D/'ACTUAL-SILK-UPPER-JUVENILE-LEAF-SAFE-SUBSET-FULL-HALFDATE-FINAL-v4.json';assert sha(seal)==sealsha;z=json.loads(seal.read_bytes());assert z['actual_source_total_integer_and_interstitial_dates']==501 and z['actual_source_all_wood_and_original_leaf_daylit_halfdates_pass']
 p=json.loads(PP.read_bytes());q=json.loads(QP.read_bytes());assert len(p['rows'])==len(q['rows'])==9
 assert sha(HFILE)=='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665';H={'__name__':'exact_native_snapshot'};exec(compile(HFILE.read_bytes(),HFILE.name,'exec'),H)
 scene=bpy.context.scene;frame0=scene.frame_current;new={r['actor']for r in p['rows']}
 before=snapshot(H,new);cname='Actual extra juvenile upper stem compound leaves'
 if mode=='author':
  sr=D/'actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json';assert sha(sr)==rs;q0=json.loads(sr.read_bytes());assert q0['master_sha256']==ms and q0['actual_root_upper_diagnostic_stock_pass']
  assert not any(x in bpy.data.objects for x in new)and cname not in bpy.data.collections;coll=bpy.data.collections.new(cname);scene.collection.children.link(coll)
 else:
  sr=master.parent/'actual-native-young-leaf-author-receipt.json';assert sha(sr)==rs;q0=json.loads(sr.read_bytes());assert q0['actual_saved_master_sha256']==ms and q0['actual_native_young_leaf_author_pass']and q0['before']==before;coll=bpy.data.collections[cname];assert {x.name for x in coll.objects}==new
 rows=[];expected={}
 with np.load(PN,allow_pickle=False)as n,np.load(QN,allow_pickle=False)as k:
  for i,(r,t)in enumerate(zip(p['rows'],q['rows'])):
   assert r['actor']==t['actor'];tag=f'leaf_{i:02d}';loc=n[tag+'_location'];scale=n[tag+'_scale'].reshape(-1);rot=k[tag+'_rotation_quaternion_wxyz'];mat=n[tag+'_rotation_matrix']
   assert hd(loc)==r['actual_location_sha256']and hd(scale)==r['actual_scale_sha256']and hd(mat)==r['actual_rotation_matrix_sha256']and hd(rot)==t['actual_quaternion_sha256']
   m=bpy.data.meshes[r['actual_source_donor']];assert hd(co(m.vertices,'co',3))==r['actual_source_donor_position_sha256']and hd(co(m.shape_keys.key_blocks[1].data,'co',3))==r['actual_source_donor_fold_sha256']
   if mode=='author':
    o=bpy.data.objects.new(r['actor'],m);coll.objects.link(o);o.rotation_mode='QUATERNION';o.animation_data_create();o.animation_data.action=bpy.data.actions.new(o.name+' material stem seat and growth')
   else:o=bpy.data.objects[r['actor']]
   assert o.data==m and o.parent is None and o.rotation_mode=='QUATERNION'and not o.modifiers and not o.constraints
   f=np.arange(1,841,dtype='f4');h=[]
   for path,a in [('location',loc),('rotation_quaternion',rot),('scale',np.broadcast_to(scale[:,None],(840,3)))]:
    for j in range(a.shape[1]):h.append(payload(o,path,j,np.column_stack((f,a[:,j])).astype('f4'),mode))
   g=np.array([[1,1],[r['actual_birth_scale_zero'],0],[r['actual_decline_zero'],1]],dtype='f4')
   assert scale[int(g[1,0])-1]==scale[int(g[2,0])-1]==0.
   for path in ('hide_render','hide_viewport'):h.append(payload(o,path,0,g,mode,'CONSTANT'))
   assert len(o.animation_data.action.fcurves)==12
   rows.append(dict(actor=o.name,donor=m.name,actual_native_source_curve_hashes=h));expected[o.name]=(r,loc,rot,scale)
 checks=[]
 for f in (115.,132.5,154.,175.5,198.,220.5,245.,270.5,290.,315.5,338.,360.5,365.):
  scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for name,(r,loc,rot,sc)in expected.items():
   i=int(f)-1;frac=f-int(f);u=loc[i].astype('f8')*(1-frac)+loc[i+1].astype('f8')*frac;v=float(sc[i])*(1-frac)+float(sc[i+1])*frac
   quat=Quaternion((rot[i].astype('f8')*(1-frac)+rot[i+1].astype('f8')*frac).tolist());quat.normalize();rot0=np.asarray(quat.to_matrix(),dtype='f8')
   o=bpy.data.objects[name];vis=r['actual_birth_scale_zero']<=f<r['actual_decline_zero'];assert bool(o.hide_render)==bool(o.hide_viewport)==(not vis)
   if not vis:continue
   ev=o.evaluated_get(dg);M=np.asarray(ev.matrix_world,dtype='f8');err=float(max(np.max(np.abs(M[:3,3]-u)),np.max(np.abs(M[:3,:3]-rot0*v))))
   assert err<2e-6,(name,f,err);checks.append(dict(actor=name,frame=f,actual_matrix_source_residual=err))
 scene.frame_set(frame0);bpy.context.view_layer.update();assert snapshot(H,new)==before
 if mode=='stock':
  assert rows==q0['rows'];out.write_text(json.dumps(dict(scope='Actual independent native reopen nine root-seated new young leaf actors and original preserved actors/meshes; selected visible native integer/interstitial matrix source checks. No optics.',actual_native_young_leaf_stock_pass=True,actual_native_master_sha256=ms,actual_author_receipt_sha256=rs,actual_source_full_halfdate_seal_sha256=sealsha,rows=rows,visible_native_sample_checks=checks,before=before),indent=2)+'\n');return
 a=json.loads(master.with_suffix('.author.json').read_bytes());bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);assert sha(master)==ms;a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-native-young-leaf-author-receipt.json').write_text(json.dumps(dict(scope='Additive native nine juvenile stem surface leaves; source actual all halfdates sample collision gates passed, no optics.',actual_native_young_leaf_author_pass=True,actual_native_parent_sha256=ms,actual_parent_stock_sha256=rs,actual_source_full_halfdate_seal_sha256=sealsha,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),before=before,rows=rows,visible_native_sample_checks=checks),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,z,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,s,z,Path(o).resolve(),p)
