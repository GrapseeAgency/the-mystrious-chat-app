"""Root-only actual young Silk safe apex + physical height owner field,
from actual stocked final grade V7/litter ecology original fine-grain root geometry. Original root keys,
all original wood/organ local data/actions/gates/ground and mature identity
from221 unchanged. Native independently sampled source, no final optic."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
from mathutils import Matrix,Euler,Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import fingerprint,readfc,set_points,preserve_local,boolean_curves
from native_actual_silk_early_apical_bud_local_delta_v3 import build as apex_group,graph,NAME as APEX,attribute_name
from build_actual_silk_young_height_owner_geometry_v1 import build_group,GN
from actual_silk_artist_shader_signature_v1 import material_graph
from build_actual_silk_low_branch_scar_material_v6 import MAT,verify_material as verify_scar_material
from native_actual_silk_low_branch_self_pruning_v7 import archived_name
from native_actual_silk_root_cortex_and_ground_ecology_v3 import obj_sig
NAME='Actual Silk biological young height owner'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def sig(o):
 a=o.animation_data.action if o.animation_data else None
 return {f'{f.data_path}:{f.array_index}':fingerprint(f)for f in a.fcurves}if a else {}
def full_organ(h):
 p=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';assert sha(p)=='ffe4c91aa0e418a1d836eb089d86cddb5bab88e7fd919119a64f6b00eda5d9eb';J=json.loads(p.read_bytes());rows={};plan=D/'actual-silk-low-branch-shedding-source-v5/actual-silk-low-branch-shedding-source-receipt-v5.json';assert sha(plan)=='3dcbb59bdb906f18c8313694fe730fc4911399f7a906ceec8ec276b237229535';Q=json.loads(plan.read_bytes());changes={w['actor']:w for r in Q['rows']for w in r['leaf_actor_source_rows']};assert len(changes)==20
 for r in J['organ_rows']:
  o=bpy.data.objects[r['actor']];assert o.data.name==r['mesh']and o.parent==bpy.data.objects[h[r['axis']]['native_object']];g=boolean_curves(o)
  if o.name in changes:
   w=changes[o.name];old=bpy.data.actions[archived_name(o)];assert old.use_fake_user and old!=o.animation_data.action;old_sig={f'{f.data_path}:{f.array_index}':fingerprint(f)for f in old.fcurves if not f.data_path.startswith('hide_')};assert old_sig==r['preserved_local_action_fingerprint']==w['actual_source_original_local_action_fingerprint'];assert {k:v for k,v in preserve_local(o).items()if not k.startswith('scale:')}=={k:v for k,v in old_sig.items()if not k.startswith('scale:')};
   for j,v0 in enumerate(w['actual_new_senescent_scale_xyz_curves']):assert np.array_equal(readfc(o.animation_data.action.fcurves.find('scale',index=j),'LINEAR'),np.asarray(v0,dtype='f4'))
  else:assert preserve_local(o)==r['preserved_local_action_fingerprint']
  if r['new_visibility_gate']:assert np.array_equal(g,np.asarray(r['new_visibility_gate'],dtype='f4'))
  else:assert hd(g)==r['old_visibility_float32_sha256']
  rows[o.name]=dict(parent=o.parent.name,mesh=o.data.name,local=sig(o))
 assert len(rows)==4607
 return rows

def main(mode,master,ms,rs,seal,sp,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_YOUNG_APEX_HEIGHT_'+mode.upper()+'_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(seal)==sp and not out.exists();J=json.loads(seal.read_bytes());assert J['actual_source_young_and_safe_apex_composition_pass']and J['actual_original_inherited_contact_identities_affected']==1081 and J['actual_all_early_source_halfdates']==441
 p=D/'actual-silk-young-vertical-growth-field-v1.json';assert sha(p)=='0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2';P=json.loads(p.read_bytes());clock=np.asarray(P['actual_positive_monotone_growth_clock'],dtype='f4');assert hd(clock)==P['actual_growth_clock_sha256'];plane=float(P['actual_fixed_initial_original_ground_plane_m']);rp=D/'actual-silk-early-apical-bud-local-delta-v2/actual-silk-early-apical-bud-local-delta-v2-receipt.json';zp=rp.parent/'actual-silk-early-apical-bud-local-delta-v2.npz';assert sha(rp)=='a7a6b8cd334cd40bbe49b2703f94f5a9661a1526d1b80388f9b62982941a6810'and sha(zp)=='6175073363cc205f897b275c482025048b66aa8821fd5505b00b530d64d46fd7';A0=np.load(zp);ad=A0['dates'];delta=A0['deltas'];assert not delta[:,132:].any()and not delta[-1].any();raw=D/'actual-silk-root-grade-contact-refinement-source-v7/actual-silk-root-grade-contact-refinement-all-age-v7.npz';bd=D/'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-arrays-v2.npz';assert sha(raw)=='4c8951b6fb627fbfaa692155c6613eb8ba992ac1191471add1da3bb9c0205277'and sha(bd)=='c09686963d964dc45d2adfc61a5eb43cfa4724cf3089db1b60cdde769facce01';Z=np.load(raw);B=np.load(bd);V=Z['vertices'];dates=Z['dates'];a=json.loads(master.with_suffix('.author.json').read_bytes());assert a['sha256']==ms;h=a['stable_axis_history'];assert len(h)==576;roots=[bpy.data.objects[x['native_object']]for x in h];root=roots[0];visible=[root]+roots[7:];m=root.data;assert len(visible)==570 and len(m.shape_keys.key_blocks)==58 and all(np.array_equal(coords(k.data,'co',3),v)for k,v in zip(m.shape_keys.key_blocks,V));assert np.array_equal(coords(m.vertices,'co',3),V[0]) and root.data.materials[0].name==MAT and all(x.parent is None for x in roots[1:7]);organ=full_organ(h);before={o.name:dict(mesh=o.data.name,action=sig(o))for o in visible};S=bpy.context.scene;outside={o.name:obj_sig(o)for o in S.objects if o not in visible and o.name!=NAME};assert verify_scar_material(root)==40
 if mode=='author':
  s=D/'actual-silk-grade-litter-self-pruning-native-stock-v7/actual-low-branch-self-pruning-stock-receipt.json';assert sha(s)==rs;R=json.loads(s.read_bytes());assert R['actual_native_low_branch_stock_pass']and R['actual_native_master_sha256']==ms and R['actual_source_seal_sha256']=='e5282369d3dd699645f5a47cf2f87ceea91608089a12136076384a9e7cf21410';assert NAME not in bpy.data.objects and GN not in bpy.data.node_groups and not root.modifiers and all(x.parent is None and not x.constraints for x in visible)
  for i,x in enumerate(delta[:-1]):
   k=attribute_name(i);assert k not in m.attributes;att=m.attributes.new(k,'FLOAT_VECTOR','POINT');att.data.foreach_set('vector',x.reshape(-1))
  t=apex_group(ad);mod=root.modifiers.new(APEX,'NODES');mod.node_group=t
  group=bpy.data.objects.new(NAME,None);group.empty_display_type='PLAIN_AXES';S.collection.objects.link(group);group.animation_data_create();group.animation_data.action=bpy.data.actions.new('Actual Silk positive young growth clock');ac=group.animation_data.action;f=ac.fcurves.new('scale',index=2);set_points(f,clock,'LINEAR');f=ac.fcurves.new('location',index=2);set_points(f,np.column_stack((clock[:,0],np.float32(plane)*(1.-clock[:,1]))),'LINEAR')
  for o in visible:o.parent=group;o.matrix_parent_inverse=Matrix.Identity(4)
  t2=build_group(clock,plane);mod2=root.modifiers.new(GN,'NODES');mod2.node_group=t2
 else:
  s=master.parent/'actual-silk-young-apex-height-author-receipt.json';assert sha(s)==rs;R=json.loads(s.read_bytes());assert R['actual_saved_master_sha256']==ms and R['actual_native_young_apex_height_author_pass'];group=bpy.data.objects[NAME];t=root.modifiers[APEX].node_group;t2=root.modifiers[GN].node_group;assert graph(t)==R['actual_native_apex_graph_sha256']and graph(t2)==R['actual_native_root_compensation_graph_sha256']and before==R['actual_original_wood_owner_action_and_mesh_signatures']and organ==R['actual_original_organ_parent_and_action_signatures'] and outside==R['actual_all_other_scene_actor_identity_routes']
 assert group.type=='EMPTY'and group.parent is None and len(group.children)==570 and all(x.parent==group and np.array_equal(np.asarray(x.matrix_parent_inverse,dtype='f8'),np.eye(4))for x in visible)and [x.name for x in root.modifiers]==[APEX,GN];ac=group.animation_data.action;assert len(ac.fcurves)==2 and np.array_equal(readfc(ac.fcurves.find('scale',index=2),'LINEAR'),clock)and np.array_equal(readfc(ac.fcurves.find('location',index=2),'LINEAR'),np.column_stack((clock[:,0],np.float32(plane)*(1.-clock[:,1]))))
 for i,x in enumerate(delta[:-1]):assert np.array_equal(coords(m.attributes[attribute_name(i)].data,'vector',3),x)
 E=orig.binding(D.parents[1],'silk');own=orig.owner_path(D.parents[1],'silk');assert sha(own)==orig.OWNER_PINS['silk']['owner_archive_sha'];W=np.load(own);frame=S.frame_current;rows=[];actorrows=[];early=D/'actual-silk-young-height-organ-affine-source-v1.json';assert sha(early)=='8827773317c4e948f6b5173623865705047cc3e2e705f3666e05a2e4c05f4cbf';earlyactors=[bpy.data.objects[x['actor']]for x in json.loads(early.read_bytes())['rows']]
 for f in (1.,8.,15.,21.5,22.,43.5,90.,115.,170.,220.5,221.,738.,840.):
  S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=root.evaluated_get(dg);me=ev.to_mesh();h0=float(np.interp(f,clock[:,0],clock[:,1]));G=np.eye(4);G[2,2]=h0;G[2,3]=plane*(1-h0)
  try:
   a=E['sample'](B['dates'],B['vertices'],f).astype('f8')if f<=22 else E['sample'](dates,V,f).astype('f8');want=a.copy();want[:,2]=plane+np.minimum(a[:,2]-plane,0.)+h0*np.maximum(a[:,2]-plane,0.);A=np.asarray(ev.matrix_world,dtype='f8');local=coords(me.vertices,'co',3).astype('f8');got=local@A[:3,:3].T+A[:3,3];err=float(np.max(np.abs(got-want)));assert got.shape==want.shape and err<5e-6 and np.max(np.abs(A-G))<5e-7;rows.append(dict(frame=f,actual_native_world_root_height_m=float(got[:,2].max()-plane),actual_source_root_world_max_error_m=err))
  finally:ev.to_mesh_clear()
  if f>221:continue
  for o in earlyactors:
   if o.hide_render or o.hide_viewport:continue
   i=int(o.parent.get('Parent axis ID',-1));ax=next(k for k,x in enumerate(roots)if x==o.parent);e=o.evaluated_get(dg);l=np.asarray(e.scale,dtype='f8')
   if ax==0:owner=np.eye(4);sc=1.
   elif ax<7:continue
   else:
    k=f'axis_{ax:04d}';od=W[k+'_dates'];sc=float(np.interp(f,od,W[k+'_uniform_scale']));loc=np.asarray([np.interp(f,od,W[k+'_location'][:,j])for j in range(3)]);owner=np.eye(4);owner[:3,:3]*=sc;owner[:3,3]=loc
   if np.max(l)*sc<=1e-8:continue
   local=np.asarray(e.matrix_basis,dtype='f8');actual=np.asarray(e.matrix_world,dtype='f8');want=G@owner@local;err=float(np.max(np.abs(actual-want)));assert err<2e-5,(f,o.name,err);actorrows.append(dict(frame=f,actor=o.name,actual_source_owner_matrix_error_m=err))
 S.frame_set(frame);assert before=={o.name:dict(mesh=o.data.name,action=sig(o))for o in visible}and full_organ(h)==organ and outside=={o.name:obj_sig(o)for o in S.objects if o not in visible and o.name!=NAME} and verify_scar_material(root)==40
 report=dict(scope='Actual safe early Silk bud and common positive young physical aboveground height field, original root geometry keys, all original wood/organ local actions, gates and owners exact, old below-root geometry preserved and mature source identity from221. Native root/visible early organ matrix samples compared. Final optics held.',actual_young_source_seal_sha256=sp,actual_native_apex_graph_sha256=graph(t),actual_native_root_compensation_graph_sha256=graph(t2),actual_original_wood_owner_action_and_mesh_signatures=before,actual_original_organ_parent_and_action_signatures=organ,actual_all_other_scene_actor_identity_routes=outside,actual_prior_senescent_20_leaf_source_preserved=True,actual_root_grade_v7_and_litter_source_preserved=True,actual_native_source_root_world_samples=rows,actual_actual_early_organ_world_actor_samples=actorrows,actual_native_original_root_source_keys_exact=58,actual_mature_identity_from_frame=221,actual_final_art_held=True)
 if mode=='stock':out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_young_apex_height_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_young_apex_height_source']=report;a['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms;a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-silk-young-apex-height-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_native_young_apex_height_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,s,sh,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(s).resolve(),sh,Path(o).resolve(),p)
