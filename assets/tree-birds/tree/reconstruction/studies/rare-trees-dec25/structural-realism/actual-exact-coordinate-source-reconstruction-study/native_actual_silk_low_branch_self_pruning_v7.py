"""Root-only native distinct editable Silk actual low branch self-pruning.
Requires actual integrated bark master/stock and independently complete
source contact seal. Preserve the original four wood plus twenty leaf mesh
and actions as archived source actions, original nonchanged actors; actual
old source twig distal geometry rigidly detached and physically settles.
Two true host source material scars progressively mature. No final art."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Quaternion,Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import fingerprint,readfc,lookup,set_points,boolean_curves,preserve_local
from build_actual_silk_low_branch_scar_material_v6 import create as scar,verify_material,SOURCE as SCARPIN,MAT as SCARMAT
from author_actual_silk_cortical_bark_v2 import ATTR,MAT
from build_actual_silk_root_noncellular_cortical_grain_v4 import MAT as FINE
from actual_silk_artist_shader_signature_v1 import material_graph
from actual_silk_grass_litter_local_source_native_helper_v1 import author as grass_author,verify as grass_verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def sig(a):return {f'{f.data_path}:{f.array_index}':fingerprint(f)for f in a.fcurves}
def archived_name(o):return 'Original pruning source action | '+hashlib.sha256(o.name.encode()).hexdigest()[:24]
def copy_action(o):
 a=o.animation_data.action;name=archived_name(o);assert name not in bpy.data.actions and a.users==1
 # Retain exact original action on its own native datablock; new editable
 # action copy is used only for specific physically authorized channels.
 a.name=name;assert a.name==name;a.use_fake_user=True;b=a.copy();b.name='Actual pruning action | '+hashlib.sha256(o.name.encode()).hexdigest()[:24];b.use_fake_user=False;o.animation_data.action=b
 return a
def faces(n,k):
 r=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i)for j in range(n-1)for i in range(k)]
 r.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+i for i in range(k))]);return r
def fcurve(obj,path,index,vals,mode):
 a=obj.animation_data.action;f=a.fcurves.find(path,index=index)
 if f is None:f=a.fcurves.new(path,index=index)
 set_points(f,vals,mode);return f
def add_motion(obj,d,q,m,bark,release,landing):
 obj.rotation_mode='QUATERNION';obj.animation_data_create();obj.animation_data.action=bpy.data.actions.new('Actual rigid source fall | '+obj.name)
 for j in range(3):fcurve(obj,'location',j,np.column_stack((d,q[:,j])),'LINEAR')
 for j in range(4):fcurve(obj,'rotation_quaternion',j,np.column_stack((d,m[:,j])),'LINEAR')
 for path in ('hide_render','hide_viewport'):fcurve(obj,path,0,np.asarray([[1.,1.],[release,0.]],dtype='f4'),'CONSTANT')
 fcurve(obj,'color',0,np.asarray([[release,bark],[landing,bark],[landing+60.,1.],[840.,1.]],dtype='f4'),'LINEAR')
def main(mode,master,ms,rs,seal,sp,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_LOW_BRANCH_SELF_PRUNING_'+mode.upper()+'_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(seal)==sp and not out.exists()
 Z=json.loads(seal.read_bytes());assert Z['actual_grade_litter_source_composition_pass'];lo=D/'ACTUAL-SILK-LOW-BRANCH-LITTER-ECOLOGY-FULL-SOURCE-SEAL-v5.json';assert sha(lo)==Z['actual_litter_source_seal_sha256'];L=json.loads(lo.read_bytes());assert L['actual_complete_low_branch_litter_ecology_source_seal_pass']and L['actual_all_retained_wood_leaves_reproduction_ground_grass_minerals_source_pass']
 plan=D/'actual-silk-low-branch-shedding-source-v5/actual-silk-low-branch-shedding-source-receipt-v5.json';assert sha(plan)=='3dcbb59bdb906f18c8313694fe730fc4911399f7a906ceec8ec276b237229535';P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v5.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 at=D/'actual-silk-low-branch-detached-cortical-atlas-v1.json';assert sha(at)=='3759223ddd1618121292920d8d32992a3016b15ccd87c91a4268737e184c2e9d';A=json.loads(at.read_bytes())
 a=json.loads(master.with_suffix('.author.json').read_bytes());assert a['sha256']==ms;hist=a['stable_axis_history'];assert len(hist)==576
 if mode=='author':
  q=D/'actual-silk-root-physical-grade-native-stock-v7/actual-silk-root-physical-grade-stock-receipt.json';assert sha(q)==rs
  R=json.loads(q.read_bytes());assert R['actual_native_master_sha256']==ms and R['actual_native_grade_contact_stock_pass']and R['actual_source_delta_seal_sha256']==Z['actual_grade_delta_source_seal_sha256']
 else:
  q=master.parent/'actual-low-branch-self-pruning-author-receipt.json';assert sha(q)==rs
  R=json.loads(q.read_bytes());assert R['actual_saved_master_sha256']==ms and R['actual_native_low_branch_author_pass']
 S=bpy.context.scene;root=bpy.data.objects[hist[0]['native_object']];oldmat=bpy.data.materials[MAT];fine=bpy.data.materials[FINE]
 if mode=='author':
  assert root.data.materials[0]==fine and material_graph(fine)==R['actual_original_root_shape_clock_atlas_material']['actual_native_root_material_graph_sha256'];sc=scar(root);grass=grass_author()
 else:sc=root.data.materials[0];assert sc.name==SCARMAT and oldmat!=sc and fine!=sc and fine.use_fake_user;grass=grass_verify();assert grass==R['actual_local_ecological_grass_source']
 assert sc.node_tree.animation_data and sc.node_tree.animation_data.action and fine.use_fake_user;scar_channels=verify_material(root)
 if mode=='stock':assert material_graph(fine)==R['actual_archived_prior_root_fine_grain_graph_sha256']
 initial=dict((o.name,o.data.name if o.data else None)for o in S.objects)
 retained={};changed=[];new=[]
 for r,ar in zip(P['rows'],A['actual_detached_atlas_rows']):
  i=r['axis'];ii=r['secondary_axis'];release=r['actual_source_detach_frame'];landing=r['actual_source_ground_landing_frame'];assert [i,ii]==[ar['axis'],ar['secondary_axis']]
  for ax in (i,ii):
   o=bpy.data.objects[hist[ax]['native_object']]
   if mode=='author':old=copy_action(o)
   else:old=bpy.data.actions[archived_name(o)];assert old.use_fake_user and old!=o.animation_data.action
   G=readfc(old.fcurves.find('hide_render',index=0),'CONSTANT');assert np.array_equal(G,readfc(old.fcurves.find('hide_viewport',index=0),'CONSTANT'))
   want=np.concatenate([G[G[:,0]<release],np.asarray([[release,1.]],dtype='f4')])
   if mode=='author':
    for path in ('hide_render','hide_viewport'):set_points(lookup(o,path),want,'CONSTANT')
   assert np.array_equal(boolean_curves(o),want)
   oldsig=sig(old);now=sig(o.animation_data.action);assert {k:v for k,v in oldsig.items()if not k.startswith('hide_')}=={k:v for k,v in now.items()if not k.startswith('hide_')}
   retained[o.name]=oldsig;changed.append(o.name)
  for w in r['leaf_actor_source_rows']:
   o=bpy.data.objects[w['actor']]
   if mode=='author':old=copy_action(o)
   else:old=bpy.data.actions[archived_name(o)];assert old.use_fake_user and old!=o.animation_data.action
   oldsig=sig(old);assert {k:v for k,v in oldsig.items()if not k.startswith('hide_')}==w['actual_source_original_local_action_fingerprint']
   for j,vals in enumerate(w['actual_new_senescent_scale_xyz_curves']):
    z=np.asarray(vals,dtype='f4');assert np.all(z[z[:,0]>=451,1]==0.)
    if mode=='author':set_points(lookup(o,'scale',j),z,'LINEAR')
    assert np.array_equal(readfc(lookup(o,'scale',j),'LINEAR'),z)
   now=sig(o.animation_data.action);assert {k:v for k,v in oldsig.items()if not k.startswith('scale:')}=={k:v for k,v in now.items()if not k.startswith('scale:')}
   retained[o.name]=oldsig;changed.append(o.name)
 assert len(changed)==24 and len(retained)==24
 # Every unaffected original live donor action independently remains exact;
 # explicitly modified twenty stored originals are checked against the same
 # complete source action identity above, and their old gates still exact.
 sup=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';assert sha(sup)=='ffe4c91aa0e418a1d836eb089d86cddb5bab88e7fd919119a64f6b00eda5d9eb'
 source=json.loads(sup.read_bytes());count=0
 for w in source['organ_rows']:
  o=bpy.data.objects[w['actor']];assert o.data.name==w['mesh']
  if o.name not in changed:assert preserve_local(o)==w['preserved_local_action_fingerprint']
  else:assert {k:v for k,v in retained[o.name].items()if not k.startswith('hide_')}==w['preserved_local_action_fingerprint']
  g=boolean_curves(o)
  if w['new_visibility_gate']:assert np.array_equal(g,np.asarray(w['new_visibility_gate'],dtype='f4'))
  else:assert hd(g)==w['old_visibility_float32_sha256']
  count+=1
 assert count==4607
 with np.load(n,allow_pickle=False)as z:
  for j,(r,ar)in enumerate(zip(P['rows'],A['actual_detached_atlas_rows'])):
   k=f'branch_{j:02d}';d=z[k+'_dates'];q=z[k+'_location'];m=z[k+'_quaternion_xyzw'][:,[3,0,1,2]];c=z[k+'_center'];release=float(d[0]);landing=float(d[-1])
   for name,ax,vtag,bark in (('primary',r['axis'],'_primary_cut_world_vertices',ar['actual_primary_bark_age_at_release']),('secondary',r['secondary_axis'],'_secondary_world_vertices',ar['actual_secondary_bark_age_at_release'])):
    nm=f'Actual detached branch {r["axis"]} | {name} original distal twig';v=z[k+vtag];xyz=v.reshape(-1,3)-c;atlas=np.asarray(ar[f'actual_detached_{name}_rest_coords'],dtype='f4').reshape(-1,3);assert hd(atlas.reshape(v.shape))==ar[f'actual_detached_{name}_rest_coords_sha256'];ff=faces(*v.shape[:2])
    if mode=='author':
     assert nm not in bpy.data.objects
     mesh=bpy.data.meshes.new(nm);mesh.from_pydata(xyz.tolist(),[],ff);mesh.update();mesh.materials.append(oldmat)
     for f in mesh.polygons:f.use_smooth=True
     a0=mesh.attributes.new(ATTR,'FLOAT_VECTOR','POINT');a0.data.foreach_set('vector',atlas.reshape(-1))
     obj=bpy.data.objects.new(nm,mesh);S.collection.objects.link(obj);add_motion(obj,d,q,m,bark,release,landing)
    else:obj=bpy.data.objects[nm];mesh=obj.data
    assert obj.parent is None and mesh.name==nm and mesh.materials[0]==oldmat and np.array_equal(coords(mesh.vertices,'co',3),xyz)and [tuple(f.vertices)for f in mesh.polygons]==ff and np.array_equal(coords(mesh.attributes[ATTR].data,'vector',3),atlas)
    for i0 in range(3):assert np.array_equal(readfc(lookup(obj,'location',i0),'LINEAR'),np.column_stack((d,q[:,i0])))
    for i0 in range(4):assert np.array_equal(readfc(lookup(obj,'rotation_quaternion',i0),'LINEAR'),np.column_stack((d,m[:,i0])))
    assert np.array_equal(boolean_curves(obj),np.asarray([[1.,1.],[release,0.]],dtype='f4'))
    new.append((obj,d,q,m,xyz,r))
 frame0=S.frame_current;checks=[]
 for f in (1.,425.,451.,497.5,498.,498.5,516.,521.5,522.,522.5,542.,738.,840.):
  S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for obj,d,q,m,xyz,r in new:
   assert bool(obj.hide_render)==(f<d[0]) and bool(obj.hide_viewport)==(f<d[0])
   if f<d[0]:continue
   t=min(int(round((f-d[0])*2)),len(d)-1);M=Quaternion(m[t].tolist()).normalized().to_matrix();want=xyz.astype('f8')@np.asarray(M).T+q[t]
   actual=obj.evaluated_get(dg);A=np.asarray(actual.matrix_world,dtype='f8');got=xyz.astype('f8')@A[:3,:3].T+A[:3,3];err=float(np.max(np.abs(want-got)));assert err<5e-7
   checks.append(dict(frame=f,actor=obj.name,actual_source_pose_error_m=err))
  for r in P['rows']:
   for i in (r['axis'],r['secondary_axis']):
    obj=bpy.data.objects[hist[i]['native_object']];assert f<r['actual_source_detach_frame']or obj.hide_render and obj.hide_viewport
 S.frame_set(frame0)
 report=dict(scope='Actual editable Silk native low twig self-pruning, original source four woody actors and20 senescent leaves archived by original actions; true source cut geometry physically released and retained as two rigid twig pairs with preserved original cortical atlas. Two actual host skin scars age in place, original other geometry/actors not edited. Native/optical acceptance separate.',actual_source_seal_sha256=sp,actual_branch_plan_sha256=sha(plan),actual_scar_source_sha256=SCARPIN,actual_native_scar_source_animation_channels=scar_channels,actual_local_ecological_grass_source=grass,actual_archived_prior_root_fine_grain_graph_sha256=material_graph(fine),actual_detached_cortical_atlas_sha256=sha(at),actual_original_action_signatures=retained,actual_all_original_organ_local_and_gate_source_rows_checked=count,actual_changed_original_actors=changed,actual_new_detached_actors=[x[0].name for x in new],actual_native_source_samples=checks,actual_no_final_art_acceptance=True)
 if mode=='stock':
  assert retained==R['actual_original_action_signatures']and report['actual_new_detached_actors']==R['actual_new_detached_actors'];out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_low_branch_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_grade_litter_ecology_self_pruning_v7']=report;a['master']=out.name
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-low-branch-self-pruning-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_native_low_branch_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,s,sh,out,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(s).resolve(),sh,Path(out).resolve(),p)
