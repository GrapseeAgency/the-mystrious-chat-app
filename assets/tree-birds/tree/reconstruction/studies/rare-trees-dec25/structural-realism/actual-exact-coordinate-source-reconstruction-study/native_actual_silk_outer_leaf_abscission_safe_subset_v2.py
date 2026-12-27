"""Distinct native four source-safe adult Silk leaf abscission lifecycles.
Existing actor local motion stays exactly, visibility transfers exclusively
at actual whole leaf release instant, old source spring reflush preserved.
New physical falling copies share original donor meshes and source pose;
individual material senescence and persistent real ground landing. No full
crown optics or all-leaf author claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Quaternion
D=Path(__file__).resolve().parent
from author_reconstructed_supported_emergence_v1 import preserve_local,boolean_curves
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
PP=D/'actual-silk-outer-leaf-abscission-safe-subset-source-v2/actual-silk-outer-leaf-abscission-safe-subset-source-receipt.json';PN=PP.parent/'actual-silk-outer-leaf-abscission-safe-subset-v2.npz';CR=D/'actual-silk-outer-leaf-abscission-safe-subset-persistent-contacts-v2.json'
OLD=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';OLDN=OLD.parent/'actual-silk-existing-leaf-source-actions.npz'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def co(c,key,n):
 a=np.empty(len(c)*n,dtype='f4');c.foreach_get(key,a);return a.reshape(-1,n)
def curve(o,path,j=0):return o.animation_data.action.fcurves.find(path,index=j)
def payload(o,path,j,xy,mode,interp='LINEAR',replace=False):
 xy=np.asarray(xy,dtype='f4');assert np.all(np.diff(xy[:,0])>0)
 f=curve(o,path,j)
 if mode=='author':
  if replace:
   assert f
   while len(f.keyframe_points)>len(xy):f.keyframe_points.remove(f.keyframe_points[-1],fast=True)
   if len(f.keyframe_points)<len(xy):f.keyframe_points.add(len(xy)-len(f.keyframe_points))
  else:
   assert f is None;f=o.animation_data.action.fcurves.new(path,index=j);f.keyframe_points.add(len(xy))
  f.keyframe_points.foreach_set('co',xy.reshape(-1))
  for k in f.keyframe_points:k.interpolation=interp
  f.extrapolation='CONSTANT';f.update()
 assert f and np.array_equal(co(f.keyframe_points,'co',2),xy)and all(x.interpolation==interp for x in f.keyframe_points)and f.extrapolation=='CONSTANT'
 return hd(xy)
def material(old,mode):
 name='Fallen Silk compound donor | '+old.name;D0=bpy.data.materials
 if name in D0:
  m=D0[name];N=m.node_tree.nodes
  assert N['Actual individual fallen Silk leaf age'].attribute_name=='Actual_fallen_leaf_senescence'and N['Actual individual fallen Silk leaf age'].attribute_type=='OBJECT'
  assert any(n.name.startswith('Natural fallen Silk dry pigment')for n in N)
  return m
 assert mode=='author';m=old.copy();m.name=name;assert m.use_nodes;t=m.node_tree;N=t.nodes;L=t.links
 age=N.new('ShaderNodeAttribute');age.name='Actual individual fallen Silk leaf age';age.attribute_type='OBJECT';age.attribute_name='Actual_fallen_leaf_senescence'
 for n in [x for x in list(N)if x.bl_idname in ('ShaderNodeBsdfPrincipled','ShaderNodeBsdfTranslucent')]:
  sock=n.inputs['Base Color'if n.bl_idname=='ShaderNodeBsdfPrincipled'else'Color']
  value=tuple(sock.default_value);links=list(sock.links)
  assert len(links)<=1
  mix=N.new('ShaderNodeMixRGB');mix.name='Natural fallen Silk dry pigment | '+n.name;mix.blend_type='MIX';mix.inputs[1].default_value=value
  # Tawny faded leaf tissue, not a uniform golden blanket. Rachis and
  # underside retain separate pigment values and source shader components.
  c=(.205,.125,.045,1.)if 'Rachis' not in old.name else(.127,.082,.034,1.)
  if 'underside' in old.name.lower():c=(.235,.166,.079,1.)
  mix.inputs[2].default_value=c
  if links:L.new(links[0].from_socket,mix.inputs[1]);L.remove(links[0])
  L.new(age.outputs['Fac'],mix.inputs[0]);L.new(mix.outputs['Color'],sock)
 return m
def main(mode,master,ms,rs,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_ACTUAL_LEAF_ABSCISSION_'+mode.upper()+'_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 assert sha(PP)=='320763fc0b4c99f35baf506701876fab68dc3fe5f2df9c2d81a07968f07f7368'and sha(PN)=='6df1b7677df90d9226082f8179578b27c45bd9015717d804af9a69be3dbfca99'and sha(CR)=='78332382fffe2408d37ee4150af8637163dc5d8e9fdf71ec54c871bf93b1cf2d'
 assert sha(OLD)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(OLDN)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
 P=json.loads(PP.read_bytes());C=json.loads(CR.read_bytes());assert C['actual_source_plan_sha256']==sha(PP)and C['actual_halfdate_global_samples']==421 and not C['actual_held_candidate_actors'] and len(P['rows'])==4
 A=json.loads(OLD.read_bytes());oldrows={r['actor']:r for r in A['rows']};scene=bpy.context.scene;frame0=scene.frame_current;name='Actual settled outer Silk leaf autumn cohort | four real sources'
 if mode=='author':
  stock=D/'actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json';assert sha(stock)==rs;q0=json.loads(stock.read_bytes());assert q0['master_sha256']==ms and q0['actual_root_upper_diagnostic_stock_pass']
  assert name not in bpy.data.collections;c=bpy.data.collections.new(name);scene.collection.children.link(c)
 else:
  stock=master.parent/'actual-native-leaf-abscission-author-receipt.json';assert sha(stock)==rs;q0=json.loads(stock.read_bytes());assert q0['actual_saved_master_sha256']==ms and q0['actual_native_four_leaf_abscission_author_pass'];c=bpy.data.collections[name]
 support=json.loads((D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json').read_bytes());supportrows={r['actor']:r for r in support['organ_rows']};rows=[];new=[]
 with np.load(OLDN,allow_pickle=False)as old,np.load(PN,allow_pickle=False)as z:
  for i,r in enumerate(P['rows']):
   o=bpy.data.objects[r['actor']];rr=oldrows[o.name];m=o.data;assert m.name==r['donor']and m.shape_keys and abs(float(m.shape_keys.key_blocks[1].value))<1.e-8
   k=f'leaf_{i:02d}';d=z[k+'_dates'];q=z[k+'_location'];rot=z[k+'_quaternion_xyzw'];scale=z[k+'_scale'];assert hd(q)==r['actual_motion_location_sha256']and hd(rot)==r['actual_motion_quaternion_xyzw_sha256'];rel=float(d[0]);land=float(d[-1])
   path=rr['actual_native_curves']['hide_render:0'];g=old[path['array']];assert hd(g)==path['sha256']
   resume=g[(g[:,0]>rel)&(g[:,1]<.5),0];assert len(resume)==1;resume=float(resume[0])
   ng=np.concatenate([g[g[:,0]<rel],np.array([[rel,1.]],dtype='f4'),g[g[:,0]>=resume]],axis=0);assert g[0,1]==1.
   oldlocal=preserve_local(o);assert oldlocal==supportrows[o.name]['preserved_local_action_fingerprint']
   for key,vv in rr['actual_native_curves'].items():
    path0,j0=key.rsplit(':',1)
    if path0.startswith('hide'):continue
    assert hd(co(curve(o,path0,int(j0)).keyframe_points,'co',2))==vv['sha256']
   if mode=='author':
    assert np.array_equal(boolean_curves(o),g)
    scene.frame_set(int(rel));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();M=np.asarray(o.evaluated_get(dg).matrix_world,dtype='f8')
    qq=Quaternion(rot[0,[3,0,1,2]].tolist());qq.normalize();want=np.eye(4);want[:3,:3]=np.asarray(qq.to_matrix())*scale[None];want[:3,3]=q[0]
    assert not o.hide_render and np.max(np.abs(M-want))<2.e-6
   for path in ('hide_render','hide_viewport'):payload(o,path,0,ng,mode,'CONSTANT',replace=True)
   assert preserve_local(o)==oldlocal
   nm='Actual detached fallen compound frond | '+o.name
   if mode=='author':
    assert nm not in bpy.data.objects;f=bpy.data.objects.new(nm,m);c.objects.link(f);f.rotation_mode='QUATERNION';f.animation_data_create();f.animation_data.action=bpy.data.actions.new(nm+' source physical flight and landing');f['Actual_fallen_leaf_senescence']=0.;f.color=o.color
    for j,slot in enumerate(f.material_slots):
     mm=material(m.materials[j],mode);slot.link='OBJECT';slot.material=mm
   else:f=bpy.data.objects[nm]
   assert f.data==m and f.parent is None and f.rotation_mode=='QUATERNION'and all(sl.link=='OBJECT'and sl.material==material(m.materials[j],mode)for j,sl in enumerate(f.material_slots))
   h=[]
   for path,arr in [('location',q),('rotation_quaternion',rot[:,[3,0,1,2]])]:
    for j in range(arr.shape[1]):h.append(payload(f,path,j,np.column_stack((d,arr[:,j])),mode))
   for j in range(3):h.append(payload(f,'scale',j,np.array([[1.,scale[j]],[840.,scale[j]]],dtype='f4'),mode))
   hide=np.array([[1.,1.],[rel,0.]],dtype='f4')
   for path in ('hide_render','hide_viewport'):h.append(payload(f,path,0,hide,mode,'CONSTANT'))
   h.append(payload(f,'["Actual_fallen_leaf_senescence"]',0,np.asarray([[1.,0.],[rel,0.],[land,.80],[738,1.]],dtype='f4'),mode))
   rows.append(dict(old_actor=o.name,new_actor=f.name,actual_original_donor=m.name,actual_release_date=rel,actual_settle_date=land,actual_original_spring_resume=resume,actual_old_local_action_preserved=True,actual_old_new_exclusive_gate_hash=hd(ng),actual_new_curve_hashes=h));new.append((o,f,r,d,q,rot,scale,resume))
 assert len(c.objects)==4
 sample0=frame0;checks=[]
 dates=sorted({x for o,f,r,d,q,rot,s,res in new for x in (float(d[0]),float(d[0])+.5,float(d[(len(d)-1)//2]),float(d[-1]),738.,float(res),840.)})
 for t in dates:
  scene.frame_set(int(t),subframe=t-int(t));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for o,f,r,d,q,rot,sc,res in new:
   alive=t>=float(d[0]);hidden=float(d[0])<=t<res;assert bool(f.hide_render)==bool(f.hide_viewport)==(not alive)
   if hidden:assert o.hide_render and o.hide_viewport
   if not alive:continue
   j=min(int(round((t-float(d[0]))*2)),len(d)-1);qq=Quaternion(rot[j,[3,0,1,2]].tolist());qq.normalize();want=np.eye(4);want[:3,:3]=np.asarray(qq.to_matrix())*sc[None];want[:3,3]=q[j];M=np.asarray(f.evaluated_get(dg).matrix_world,dtype='f8');err=float(np.max(np.abs(M-want)));assert err<2e-6,(f.name,t,err)
   checks.append(dict(actor=f.name,frame=t,actual_new_world_pose_error_m=err,actual_original_actor_hidden_when_same_annual_leaf_detached=hidden))
 scene.frame_set(sample0)
 selected={r['actor']for r in P['rows']};preserved=0
 for w in support['organ_rows']:
  if w['actor']in selected:continue
  o=bpy.data.objects[w['actor']];assert preserve_local(o)==w['preserved_local_action_fingerprint']and o.data.name==w['mesh'];g=boolean_curves(o)
  if w['new_visibility_gate']:assert np.array_equal(g,np.asarray(w['new_visibility_gate'],dtype='f4'))
  else:assert hd(g)==w['old_visibility_float32_sha256']
  preserved+=1
 assert preserved==4603
 A=json.loads(master.with_suffix('.author.json').read_bytes());E=orig.binding(D.parents[1],'silk');woodkeys=0
 with np.load(E['arr'],allow_pickle=False)as z:
  for i,w in enumerate(A['stable_axis_history']):
   o=bpy.data.objects[w['native_object']];r=z[f'axis_{i:04d}_rings'];x=E['combined'].get(i,r)
   assert len(o.data.shape_keys.key_blocks)==len(x)
   for b,q in zip(o.data.shape_keys.key_blocks,x):assert np.array_equal(co(b.data,'co',3),q.reshape(-1,3));woodkeys+=1
 assert woodkeys==22731
 report=dict(scope='Four actual source-safe Silk leaves with native exclusive visible release and physical body source pose, original rest source next spring reflush preserved, old material copies individual senescence; no full crown/native optics claim.',actual_source_leaf_abscission_safe_plan_sha256=sha(PP),actual_source_full_contact_sha256=sha(CR),actual_original_source_actor_count=4,actual_unchanged_other_original_organ_actors=preserved,actual_original_physical_wood_keys_preserved=woodkeys,rows=rows,actual_sample_native_world_pose_rows=checks)
 if mode=='stock':
  assert rows==q0['rows'];out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_four_leaf_abscission_stock_pass=True),indent=2)+'\n');return
 a=json.loads(master.with_suffix('.author.json').read_bytes());a['distinct_actual_four_leaf_abscission']=report;a['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-native-leaf-abscission-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_native_four_leaf_abscission_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(o).resolve(),p)
