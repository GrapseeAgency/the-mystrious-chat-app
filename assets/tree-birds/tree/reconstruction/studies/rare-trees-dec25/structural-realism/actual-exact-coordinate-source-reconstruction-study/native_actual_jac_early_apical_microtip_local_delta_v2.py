"""Distinct actual Jac native early inherited latent tip correction using
two additive local source fields. Original active trunk rings/basal shape,
original stored source keys, old local organ/material/owner clocks exact.
Actual integrated native parent stock and exact source microtip seal needed.
No visible bud/final art claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_reauthored_v1_native_editable_stock_v1 import coords
from actual_jac_microtip_leaf0004_native_source_helper_v1 import author as seat_author,verify as seat_verify,read_source as seat_source,SOURCE as SEATPIN
from native_actual_silk_early_apical_bud_local_delta_v2 import graph
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
NAME='Actual Jac latent apex microtip | local source field'
def attribute_name(i):return f'Actual Jac latent microtip source offset {i:02d}'
def build(d):
 assert NAME not in bpy.data.node_groups;t=bpy.data.node_groups.new(NAME,'GeometryNodeTree');t.is_modifier=True
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=t.nodes;L=t.links
 def node(t,n):q=N.new(t);q.name=n;q.label=n;return q
 def math(op,n,a,b):
  q=node('ShaderNodeMath',n);q.operation=op
  for x,s in ((a,q.inputs[0]),(b,q.inputs[1])):
   if isinstance(x,(int,float)):s.default_value=x
   else:L.new(x,s)
  return q.outputs[0]
 def clamp(x,n):return math('MINIMUM',n+' hi',math('MAXIMUM',n+' lo',x,0.),1.)
 i=node('NodeGroupInput','Original integrated Jac root geometry');o=node('NodeGroupOutput','Only original latent tip correction');time=node('GeometryNodeInputSceneTime','Exact current lifecycle source frame').outputs['Frame'];terms=[]
 for j in range(len(d)-1):
  f=float(d[j]);after=float(d[j+1]);fall=clamp(math('DIVIDE',f'fall normalized {j}',math('SUBTRACT',f'fall time remaining {j}',after,time),after-f),f'fall clamp {j}')
  if j:
   bef=float(d[j-1]);rise=clamp(math('DIVIDE',f'rise normalized {j}',math('SUBTRACT',f'rise time elapsed {j}',time,bef),f-bef),f'rise clamp {j}');w=math('MINIMUM',f'Exact source hat {j}',rise,fall)
  else:w=fall
  a=node('GeometryNodeInputNamedAttribute',f'Exact latent offset field {j}');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=attribute_name(j);s=node('ShaderNodeVectorMath',f'Weighted actual latent delta {j}');s.operation='SCALE';L.new(a.outputs['Attribute'],s.inputs[0]);L.new(w,s.inputs['Scale']);terms.append(s.outputs['Vector'])
 q=node('ShaderNodeVectorMath','Two actual latent source offsets');q.operation='ADD';L.new(terms[0],q.inputs[0]);L.new(terms[1],q.inputs[1]);p=node('GeometryNodeSetPosition','Only exact latent upper offset');L.new(i.outputs['Geometry'],p.inputs['Geometry']);L.new(q.outputs['Vector'],p.inputs['Offset']);L.new(p.outputs['Geometry'],o.inputs['Geometry']);return t
def main(mode,master,ms,rs,seal,sp,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_JAC_EARLY_APICAL_MICROTIP_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and sha(seal)==sp and not out.exists()
 S0=json.loads(seal.read_bytes());assert S0['actual_new_microtip_full_source_pass']and S0['actual_inherited_original_contact_identities_resolved']==1073 and S0['actual_old_structural_other_leaf_actions_preserved']==50 and S0['actual_leaf0004_archived_location_only'] and S0['actual_local_leaf0004_source_sha256']==SEATPIN and S0['actual_new_source_subframes']==58
 p=D/'actual-jac-early-apical-latent-microtip-source-v3/actual-jac-early-apical-latent-microtip-source-v3.json';assert sha(p)==S0['actual_new_microtip_source_sha256']=='15edf84572b2671037501455cccf5bcbd9683300daa485942c7d0ac93fcfca6a';P=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-apical-latent-microtip-delta-v3.npz';assert sha(n)==P['actual_source_delta_archive_sha256']=='9d557755bd3e709533846abf14b14840cf2818eb5797d494aae035363ded2db2'
 z=np.load(n,allow_pickle=False);dates=z['dates'];delta=z['deltas'];assert hd(delta)==P['actual_source_delta_float32_sha256']and not delta[:,:22].any()and not delta[:,132:].any()and not delta[-1].any()
 base=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-arrays-v1.npz';assert sha(base)==P['actual_source_integrated_root_crown_sha256'];B=np.load(base);old=B['vertices'];dd=B['dates'];E=orig.binding(D.parents[1],'jac')
 a=json.loads(master.with_suffix('.author.json').read_bytes());assert a['sha256']==ms;hist=a['stable_axis_history'];root=bpy.data.objects[hist[0]['native_object']];m=root.data;assert len(m.vertices)==4225 and len(m.shape_keys.key_blocks)==58 and root.parent is None
 for k,v in zip(m.shape_keys.key_blocks,old):assert np.array_equal(coords(k.data,'co',3),v)
 assert np.array_equal(coords(m.vertices,'co',3),old[0])
 if mode=='author':
  q=D/'actual-jac-integrated-root-crown-all-age-native-stock-v1/actual-integrated-root-crown-all-age-stock-receipt.json';assert sha(q)==rs;Q=json.loads(q.read_bytes());assert Q['actual_native_master_sha256']==ms and Q['actual_integrated_root_crown_all_age_native_stock_pass'];assert not root.modifiers
  for j,x in enumerate(delta[:-1]):
   key=attribute_name(j);assert key not in m.attributes;at=m.attributes.new(key,'FLOAT_VECTOR','POINT');at.data.foreach_set('vector',x.reshape(-1))
  structural=seat_author(hist);t=build(dates);mod=root.modifiers.new(NAME,'NODES');mod.node_group=t
 else:
  q=master.parent/'actual-native-jac-early-apical-microtip-author-receipt.json';assert sha(q)==rs;Q=json.loads(q.read_bytes());assert Q['actual_saved_master_sha256']==ms and Q['actual_native_jac_early_microtip_author_pass'];mod=root.modifiers[NAME];t=mod.node_group;structural=seat_verify(hist);assert graph(t)==Q['actual_native_node_graph_sha256'] and structural==Q['actual_exact_native_structural_early_leaf_source_action_fingerprints']
 assert len(root.modifiers)==1 and mod.node_group==t and mod.show_render and mod.show_viewport
 for j,x in enumerate(delta[:-1]):
  at=m.attributes[attribute_name(j)];assert at.data_type=='FLOAT_VECTOR'and at.domain=='POINT'and np.array_equal(coords(at.data,'vector',3),x)
 S=bpy.context.scene;frame0=S.frame_current;rows=[]
 for f in (1.,4.5,8.,12.,15.,15.25,15.5,16.,22.,115.,474.,840.):
  S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=root.evaluated_get(dg);mesh=ev.to_mesh()
  try:
   got=coords(mesh.vertices,'co',3);prev=E['sample'](dd,old,f).astype('f4');delta0=E['sample'](dates,delta,f).astype('f4')if f<15.5 else np.zeros_like(prev);want=prev+delta0
   assert got.shape==want.shape and [tuple(x.vertices)for x in mesh.polygons]==[tuple(x.vertices)for x in m.polygons]
   err=float(np.max(np.abs(got.astype('f8')-want)));active=float(np.max(np.abs(got[:22].astype('f8')-prev[:22])));basal=float(np.max(np.abs(got[132:].astype('f8')-prev[132:])));assert max(err,active,basal)<5e-7
   if f>=15.5:assert np.max(np.abs(got.astype('f8')-prev))<5e-7
   rows.append(dict(frame=f,actual_native_source_max_error_m=err,actual_native_active_rings_exact_error_m=active,actual_native_basal_exact_error_m=basal))
  finally:ev.to_mesh_clear()
 S.frame_set(frame0)
 assert seat_verify(hist)==structural
 report=dict(scope='Actual native Jac early inherited latent microtip, original active rings and basal mesh original source exact, two local source GN attributes; all50 other actual original structural-reseated leaf local actions unchanged and Leaf0004 original full action archived, exact three local source translation curves only while scale/rotation/gate/donor/owner source unchanged. Source all1073 inherited identities resolved; no visible bud/final art claim.',actual_source_seal_sha256=sp,actual_source_delta_receipt_sha256=sha(p),actual_local_leaf0004_source_sha256=SEATPIN,actual_native_node_graph_sha256=graph(t),actual_original_source_shape_keys_exact=True,actual_original_other50_leaf_local_actions_exact=True,actual_leaf0004_original_full_action_archived=True,actual_exact_native_structural_early_leaf_source_action_fingerprints=structural,actual_native_source_samples=rows,actual_no_final_art_acceptance=True)
 if mode=='stock':out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_jac_early_microtip_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_jac_early_apical_microtip_source']=report;a['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-native-jac-early-apical-microtip-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_native_jac_early_microtip_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,s,sh,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(s).resolve(),sh,Path(o).resolve(),p)
