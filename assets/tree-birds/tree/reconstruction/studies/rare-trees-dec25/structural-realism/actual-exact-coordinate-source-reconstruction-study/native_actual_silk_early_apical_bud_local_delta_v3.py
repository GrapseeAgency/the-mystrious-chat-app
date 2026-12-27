"""Distinct actual native early living bud additive local source Geometry
Nodes on stocked integrated V5 trunk. Original absolute root crown mesh and
all basal roof points remain exact, original early source inherited contact
corrected by actual source-safe 6 temporal offsets. No other actors edited.
Independent stock with actual native sampled evaluated source geometry."""
from pathlib import Path
import sys,json,hashlib
import bpy,numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_reauthored_v1_native_editable_stock_v1 import coords
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
NAME='Actual young Silk living apex bud | local temporal field'
def attribute_name(i):return f'Actual apical bud local source offset {i:02d}'
def build(d):
 assert NAME not in bpy.data.node_groups
 t=bpy.data.node_groups.new(NAME,'GeometryNodeTree');t.is_modifier=True
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 N=t.nodes;L=t.links
 def node(typ,name):n=N.new(typ);n.name=name;n.label=name;return n
 i=node('NodeGroupInput','Original integrated root mesh');o=node('NodeGroupOutput','Source local early apex only');time=node('GeometryNodeInputSceneTime','Actual source frame').outputs['Frame']
 def math(op,name,a,b):
  n=node('ShaderNodeMath',name);n.operation=op
  for x,s in ((a,n.inputs[0]),(b,n.inputs[1])):
   if isinstance(x,(float,int)):s.default_value=float(x)
   else:L.new(x,s)
  return n.outputs[0]
 def clamp(x,label):return math('MINIMUM',label+' upper',math('MAXIMUM',label+' lower',x,0.),1.)
 terms=[]
 for j in range(len(d)-1):
  f=float(d[j]);after=float(d[j+1]);fall=clamp(math('DIVIDE',f'fall normalized {j}',math('SUBTRACT',f'fall remaining {j}',after,time),after-f),f'fall clamp {j}')
  if j:
   bef=float(d[j-1]);rise=clamp(math('DIVIDE',f'rise normalized {j}',math('SUBTRACT',f'rise elapsed {j}',time,bef),f-bef),f'rise clamp {j}')
   w=math('MINIMUM',f'exact local hat weight {j}',rise,fall)
  else:w=fall
  a=node('GeometryNodeInputNamedAttribute',f'Exact source delta {j}');a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=attribute_name(j)
  s=node('ShaderNodeVectorMath',f'Weighted actual apex delta {j}');s.operation='SCALE';L.new(a.outputs['Attribute'],s.inputs[0]);L.new(w,s.inputs['Scale']);terms.append(s.outputs['Vector'])
 v=terms[0]
 for j,u in enumerate(terms[1:],1):
  a=node('ShaderNodeVectorMath',f'Sum actual local apex offsets {j}');a.operation='ADD';L.new(v,a.inputs[0]);L.new(u,a.inputs[1]);v=a.outputs['Vector']
 p=node('GeometryNodeSetPosition','Only exact source upper apex offset');L.new(i.outputs['Geometry'],p.inputs['Geometry']);L.new(v,p.inputs['Offset']);L.new(p.outputs['Geometry'],o.inputs['Geometry'])
 return t
def graph(t):
 rows=[]
 for n in t.nodes:
  vv=[]
  for s in n.inputs:
   if not hasattr(s,'default_value'):continue
   v=s.default_value
   try:v=tuple(v)
   except TypeError:pass
   if isinstance(v,(str,int,float,bool,tuple)):vv.append((s.identifier,v))
  rows.append((n.name,n.bl_idname,getattr(n,'operation',None),getattr(n,'data_type',None),vv))
 return hs([sorted(rows),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links)])
def main(mode,master,ms,rs,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_ACTUAL_EARLY_APEX_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and not out.exists()
 rp=D/'actual-silk-early-apical-bud-local-delta-v2/actual-silk-early-apical-bud-local-delta-v2-receipt.json';zp=rp.parent/'actual-silk-early-apical-bud-local-delta-v2.npz';assert sha(rp)=='a7a6b8cd334cd40bbe49b2703f94f5a9661a1526d1b80388f9b62982941a6810'and sha(zp)=='6175073363cc205f897b275c482025048b66aa8821fd5505b00b530d64d46fd7'
 r=json.loads(rp.read_bytes());z=np.load(zp,allow_pickle=False);dates=z['dates'];delta=z['deltas'];assert hd(delta)==r['actual_source_deltas_sha256']and not np.any(delta[:,132:])and not np.any(delta[-1])
 b=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';s=D/'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-arrays-v2.npz'
 assert sha(b)==r['actual_v5_source_numeric_sha256']and sha(s)==r['actual_v2_safe_apex_source_numeric_sha256']
 B=np.load(b,allow_pickle=False);S0=np.load(s,allow_pickle=False);old=B['vertices'];new=S0['vertices'];oldD=B['dates'];newD=S0['dates'];E=orig.binding(D.parents[1],'silk')
 a=json.loads(master.with_suffix('.author.json').read_bytes());root=bpy.data.objects[a['stable_axis_history'][0]['native_object']];m=root.data;assert len(m.vertices)==4225 and len(m.shape_keys.key_blocks)==58
 for k,v in zip(m.shape_keys.key_blocks,old):assert np.array_equal(coords(k.data,'co',3),v)
 assert np.array_equal(coords(m.vertices,'co',3),old[0])
 if mode=='author':
  stock=D/'actual-silk-integrated-root-crown-all-age-native-stock-v5/actual-integrated-root-crown-all-age-stock-receipt.json';assert sha(stock)==rs;q=json.loads(stock.read_bytes());assert q['actual_native_master_sha256']==ms and q['actual_integrated_root_crown_all_age_native_stock_pass'];assert not root.modifiers
  for j,x in enumerate(delta[:-1]):
   n=attribute_name(j);assert n not in m.attributes;att=m.attributes.new(n,'FLOAT_VECTOR','POINT');att.data.foreach_set('vector',x.reshape(-1))
  t=build(dates);mod=root.modifiers.new(NAME,'NODES');mod.node_group=t
 else:
  stock=master.parent/'actual-native-early-apex-author-receipt.json';assert sha(stock)==rs;q=json.loads(stock.read_bytes());assert q['actual_saved_master_sha256']==ms and q['actual_early_apex_native_author_pass'];mod=root.modifiers[NAME];t=mod.node_group;assert graph(t)==q['actual_native_node_graph_sha256']
 assert len(root.modifiers)==1 and mod.node_group==t and mod.show_render and mod.show_viewport
 for j,x in enumerate(delta[:-1]):
  att=m.attributes[attribute_name(j)];assert att.data_type=='FLOAT_VECTOR'and att.domain=='POINT'and np.array_equal(coords(att.data,'vector',3),x)
 scene=bpy.context.scene;frame0=scene.frame_current;rows=[]
 for f in(1.,8.,15.,16.,17.,18.,19.,20.,21.,21.5,22.,23.,115.,738.):
  scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=root.evaluated_get(dg);mesh=ev.to_mesh()
  try:
   got=coords(mesh.vertices,'co',3);prev=E['sample'](oldD,old,f).astype('f4');want=E['sample'](newD,new,f).astype('f4')if f<=22. else prev
   assert got.shape==want.shape and [tuple(x.vertices)for x in mesh.polygons]==[tuple(x.vertices)for x in m.polygons]
   err=float(np.max(np.abs(got.astype('f8')-want)));baseerr=float(np.max(np.abs(got[132:].astype('f8')-prev[132:])))
   assert err<5e-7 and baseerr<5e-7,(f,err,baseerr)
   if f>=22.:assert err<5e-7
   rows.append(dict(frame=f,actual_native_source_max_error_m=err,actual_native_basal_unchanged_error_m=baseerr,actual_native_changed_source_points=int(np.count_nonzero(np.any(np.abs(got.astype('f8')-prev)>5e-7,axis=1)))))
  finally:ev.to_mesh_clear()
 scene.frame_set(frame0)
 report=dict(scope='Actual native local early apex source Geometry Nodes five additive source fields and frozen integrated root body. Original root source keys unchanged, new early source-safe apex exact visible sample, no final optic.',actual_source_delta_receipt_sha256=sha(rp),actual_native_node_graph_sha256=graph(t),actual_source_zero_delta_on_all_basal_root_vertices=True,actual_original_v5_source_shape_keys_exact=True,actual_native_sample_rows=rows)
 if mode=='stock':
  out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_early_apex_native_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_early_apex_bud_source']=report;a['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-native-early-apex-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_parent_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_early_apex_native_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,s,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,s,Path(o).resolve(),p)
