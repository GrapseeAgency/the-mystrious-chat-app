"""Distinct actual integrated V5 crown bark/age author and reopen stock.
Correct previous stale material assumption from exact native material/color
inventory. 54 original wood bark actors had historical RGBA action curves:
replace only existing red age channel if visible, preserve three other
color channels and all old non-color actor actions; add red only to actual
twig actors. Old six roots and original trunk mesh archived unchanged.
Physical stable new 4,225 root atlas and exact original other axes."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_actual_silk_cortical_bark_v2 import build_material,ATTR,MAT
from author_reconstructed_supported_emergence_v1 import preserve_local,boolean_curves
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def hrows(z):return hashlib.sha256(json.dumps(sorted(z),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
ipo={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
def parts(o):
 c={};other=[]
 ac=o.animation_data.action
 for f in ac.fcurves:
  xy=coords(f.keyframe_points,'co',2);ip=np.asarray([ipo[k.interpolation]for k in f.keyframe_points],dtype='u1')
  if f.data_path=='color':c[str(f.array_index)]=(f,xy,ip)
  else:other.append([f.data_path,f.array_index,len(xy),hd(xy),hd(ip)])
 return c,hrows(other)
def verify_old(c,old,skip=None):
 assert set(c)-({skip}if skip else set())==set(old)-({skip}if skip else set())
 for j,r in old.items():
  if j==skip:continue
  _,a,i=c[j];assert hd(a)==r['actual_raw_curve_sha256']and hd(i)==r['actual_interpolation_sha256']and len(a)==r['actual_keys']
def main(mode,master,ms,rs,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_INTEGRATED_CORTICAL_BARK_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and not out.exists()
 inv=D/'actual-silk-physical-wood-material-color-native-inventory-pure-v1.json';assert sha(inv)=='4573fd705f93e6704db0034ca52244d03f3f3cb8b95d019ebe9b480a407585b6';I=json.loads(inv.read_bytes());assert I['actual_existing_red_color_axes']==54 and I['actual_existing_color_channels']==216 and I['actual_bark_source_material_counts']=={'Silk V3 • sappy cambium to mature bark':54,'Native green-gray current twig':522}
 aa=D/'actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-atlas-v1.npz';ar=D/'actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-source-receipt.json'
 ia=D/'actual-silk-integrated-crown-cortical-atlas-v1/actual-silk-integrated-crown-cortical-atlas-v1.npz';ir=ia.parent/'actual-silk-integrated-crown-cortical-atlas-receipt.json'
 assert sha(aa)=='858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494'and sha(ar)=='ecffd92f4c89b5d06673536f231bd169d486c4ef0bb5eb5f8dd367e63fe7972a'
 assert sha(ia)=='22459e3913922d4b2e14ec8f07bd7be63bab8dbaf58708d6139d51e815fa4bfd'and sha(ir)=='a1125b5219ede2cc97193c72659370aaa54c2ceb6220d7be7f532ec638aa32bd'
 A=json.loads(master.with_suffix('.author.json').read_bytes());assert A['sha256']==ms;W=A['stable_axis_history'];old=json.loads(ar.read_bytes());new=json.loads(ir.read_bytes())
 if mode=='author':
  s=D/'actual-silk-integrated-root-crown-all-age-native-stock-v5/actual-integrated-root-crown-all-age-stock-receipt.json';assert sha(s)==rs;S=json.loads(s.read_bytes());assert S['actual_native_master_sha256']==ms and S['actual_integrated_root_crown_all_age_native_stock_pass'];mat=build_material()
 else:
  s=master.parent/'actual-integrated-cortical-bark-author-receipt.json';assert sha(s)==rs;S=json.loads(s.read_bytes());assert S['actual_saved_master_sha256']==ms and S['actual_integrated_cortical_bark_author_pass'];mat=bpy.data.materials[MAT]
 # Core actual physical bark shader source. Mature smooth gray-brown and
 # fine raised lenticels rather than old 18mm noise bump.
 N=mat.node_tree.nodes;L=mat.node_tree.links;assert N['Persistent seam-free woody ring material coordinates'].attribute_name==ATTR
 assert abs(N['Fine smooth skin micrograin'].inputs['Distance'].default_value-.00016)<1e-8 and abs(N['Raised cork lenticel skin only'].inputs['Distance'].default_value-.00060)<1e-8
 links={(x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name)for x in L};assert ('Actual native age key color channel','Color','Actual native cortical age','Color')in links and ('Raised cork lenticel skin only','Normal','Principled BSDF','Normal')in links
 rows=[];replaced=added=0
 with np.load(aa,allow_pickle=False)as at,np.load(ia,allow_pickle=False)as nt:
  for i,(w,r,sr)in enumerate(zip(W,I['rows'],old['rows'])):
   assert i==w['id']==r['axis']==sr['axis'];o=bpy.data.objects[w['native_object']];c,other=parts(o);assert other==r['actual_existing_noncolor_action_co_and_interpolation_sha256'];oc=r['actual_existing_color_channels']
   if 1<=i<=6:
    verify_old(c,oc);assert o.data.materials[0].name==r['actual_native_material'];continue
   if mode=='author':
    verify_old(c,oc);assert o.data.materials[0].name==r['actual_native_material'] and ATTR not in o.data.attributes
   else:
    verify_old(c,oc,skip='0');assert o.data.materials[0]==mat
   k=f'axis_{i:04d}'
   if i==0:p=nt['root0_coords'];d=nt['root0_dates'];g=nt['root0_age'];assert hd(p)==new['actual_integrated_root0_cortical_coord_sha256']and hd(np.column_stack((d,g)).astype('f4'))==new['actual_original_root0_age_curve_sha256']
   else:p=at[k+'_coord'].reshape(-1,3);d=at[k+'_frame'];g=at[k+'_age'];assert hd(p)==sr['source_mature_stable_material_coordinate_sha256']and hd(np.column_stack((d,g)).astype('f4'))==sr['actual_age_curve_sha256']
   assert len(p)==len(o.data.vertices)and np.all(np.diff(g)>=0.)
   x=np.column_stack((d,g)).astype('f4');mask=np.ones(len(d),bool);mask[1:-1]=~((g[:-2]==g[1:-1])&(g[1:-1]==g[2:]));xy=x[mask];assert np.array_equal(np.interp(d,xy[:,0],xy[:,1]).astype('f4'),g)
   if mode=='author':
    o.data.materials[0].use_fake_user=True;o.data.materials[0]=mat;attr=o.data.attributes.new(ATTR,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',p.reshape(-1))
    if '0'in c:
     f=c['0'][0];replaced+=1
     while len(f.keyframe_points):f.keyframe_points.remove(f.keyframe_points[-1],fast=True)
    else:f=o.animation_data.action.fcurves.new('color',index=0);added+=1
    f.keyframe_points.add(len(xy));f.keyframe_points.foreach_set('co',xy.reshape(-1))
    for t in f.keyframe_points:t.interpolation='LINEAR'
    f.extrapolation='CONSTANT';f.update()
   else:
    attr=o.data.attributes[ATTR];f=c['0'][0]
    if '0'in oc:replaced+=1
    else:added+=1
   assert attr.data_type=='FLOAT_VECTOR'and attr.domain=='POINT'and np.array_equal(coords(attr.data,'vector',3),p)and np.array_equal(coords(f.keyframe_points,'co',2),xy)and all(t.interpolation=='LINEAR'for t in f.keyframe_points)
   cc,oh=parts(o);verify_old(cc,oc,skip='0');assert oh==other
   rows.append(dict(axis=i,actor=o.name,actual_original_material=r['actual_native_material'],actual_native_coord_sha256=hd(p),actual_native_age_action_sha256=hd(xy),actual_native_red_channel_replacement='0'in oc))
 assert len(rows)==570 and replaced==48 and added==522
 # All original old shape data and actual new root source geometry exact.
 Vp=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(Vp)==new['actual_integrated_source_numeric_sha256'];E=orig.binding(D.parents[1],'silk');oldroot=bpy.data.meshes['Wood taper | 000'];assert oldroot.use_fake_user and oldroot.materials[0].name=='Silk V3 • sappy cambium to mature bark'
 n=0
 with np.load(E['arr'],allow_pickle=False)as z,np.load(Vp,allow_pickle=False)as v:
  for i,w in enumerate(W):
   k=f'axis_{i:04d}';o=bpy.data.objects[w['native_object']];m=oldroot if i==0 else o.data;x=E['combined'].get(i,z[k+'_rings'])
   assert len(m.shape_keys.key_blocks)==len(x)and np.array_equal(coords(m.vertices,'co',3),x[0].reshape(-1,3))
   for b,q in zip(m.shape_keys.key_blocks,x):assert np.array_equal(coords(b.data,'co',3),q.reshape(-1,3));n+=1
   if i==0:
    assert len(o.data.shape_keys.key_blocks)==len(v['vertices'])and np.array_equal(coords(o.data.vertices,'co',3),v['vertices'][0])
    for b,q in zip(o.data.shape_keys.key_blocks,v['vertices']):assert np.array_equal(coords(b.data,'co',3),q)
 assert n==22731
 support=json.loads((D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json').read_bytes());organs=0
 for r in support['organ_rows']:
  o=bpy.data.objects[r['actor']];assert preserve_local(o)==r['preserved_local_action_fingerprint']and o.data.name==r['mesh'];g=boolean_curves(o)
  if r['new_visibility_gate']:assert np.array_equal(g,np.asarray(r['new_visibility_gate'],dtype='f4'))
  else:assert hd(g)==r['old_visibility_float32_sha256']
  organs+=1
 assert organs==4607
 scene=bpy.context.scene;frame0=scene.frame_current;checks=0;mx=0.
 for f in(1,115,231,451,738,840):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for r in rows:
   o=bpy.data.objects[r['actor']];fc=o.animation_data.action.fcurves.find('color',index=0)
   if not o.hide_viewport:
    e=abs(float(o.evaluated_get(dg).color[0])-float(fc.evaluate(f)));assert e<1e-6;mx=max(mx,e);checks+=1
 scene.frame_set(frame0)
 report=dict(scope='Actual species-specific integrated V5 Silk bark source, stable 4,225-point root crown material stations and exact old nonroot coordinates, age-only cortex transitions. Old archived roots and original stem mesh untouched; geometry/old organ stock preserved. Actual artistic optics separate.',actual_original_native_material_inventory_sha256=sha(inv),actual_integrated_atlas_receipt_sha256=sha(ir),actual_original_cortical_atlas_receipt_sha256=sha(ar),actual_visible_wood_actors=len(rows),actual_historical_red_color_channels_replaced=replaced,actual_new_red_color_channels_added=added,actual_original_noncolor_action_preserved=True,actual_archived_old_native_wood_keys_preserved=n,actual_original_organ_actions_preserved=organs,actual_native_visible_age_color_checks=checks,actual_max_native_age_color_residual=mx,rows=rows)
 if mode=='stock':
  assert rows==S['rows'];out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_author_receipt_sha256=rs,actual_integrated_cortical_bark_stock_pass=True),indent=2)+'\n');return
 A['distinct_integrated_cortical_bark']=report;A['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms;A['sha256']=sha(out);A['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-integrated-cortical-bark-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_parent_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_integrated_cortical_bark_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,o,p=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(o).resolve(),p)
