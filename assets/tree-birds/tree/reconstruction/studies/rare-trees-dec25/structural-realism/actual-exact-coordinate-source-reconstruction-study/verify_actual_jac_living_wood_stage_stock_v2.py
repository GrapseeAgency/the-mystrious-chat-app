"""Independent actual native Jac wood-only stage stock: all 802 native
absolute wood payloads exactly published source reconstruction, actual old
3783 organ actors and 17 donor geometry/slots/actions exactly preserved,
actual native wood material-age curves and original camera clock. No
foliage/reproduction stage or historical binary claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def co(c,p,n,dt='f4'):
 a=np.empty(len(c)*n,dtype=dt);c.foreach_get(p,a);return a.reshape(-1,n)
def main(master,ms,rs,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_WOOD_STAGE_STOCK_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 rec=master.parent/'actual-jac-living-wood-stage-author-receipt.json';assert sha(rec)==rs;R=json.loads(rec.read_bytes());A=json.loads(master.with_suffix('.author.json').read_bytes());assert R['actual_saved_master_sha256']==ms==A['sha256']and R['actual_saved_author_sha256']==sha(master.with_suffix('.author.json'))and R['actual_wood_stage_native_author_pass']
 base=D.parents[1];q=source.PINS['jac'];historical=json.loads(source.bound(base,q['author']).read_bytes());assert A['stable_axis_history']==historical['stable_axis_history']
 origp=D/'actual-original-source-reauthor-jac-v1/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend';origA=json.loads(origp.with_suffix('.author.json').read_bytes());assert sha(origp)==R['provenance']['actual_original_master_sha256']
 H=D/'actual-jac-original-native-organ-signatures-pure-v1.json';assert sha(H)=='74a9d87a56d97ef5a2838307e699ce921896c7c6b4d0cdf76f1ad6417210918b';org=json.loads(H.read_bytes());assert org['actual_original_master_sha256']==sha(origp)and org['actual_original_actor_count']==3783
 for k in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','real_leaf_traits','physical_pose_frames','life_camera_rows','full_profile_camera','native_macro_optics'):assert A[k]==origA[k]
 raw=D/'actual-stock-mathutils-recipe-coordinate-full-jac-v1/reconstructed-original-coordinate-arrays.npz';assert sha(raw)=='3a90241427b189fde12f43c9c9b321691753b0c858cbb6ee2772ac549108ab0f'
 expected=json.loads(source.bound(base,q['receipt']).read_bytes())['axes'];L,_=source.source_modules(base,'jac');assert len(A['stable_axis_history'])==len(expected)==len(L.axes)==802
 S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==origA['full_profile_camera']and len([o for o in S.objects if o.type=='CAMERA'])==6 and not bpy.data.libraries
 n=0;colors=0;wood=[]
 with np.load(raw,allow_pickle=False)as z:
  assert len(z.files)==802*2
  for i,w in enumerate(A['stable_axis_history']):
   assert i==w['id']==expected[i]['axis'];o=bpy.data.objects[w['native_object']];k=f'axis_{i:04d}';d=z[k+'_dates'];v=z[k+'_rings']
   assert hd(v)==expected[i]['exact_old_coordinate_bytes_sha256']and hd(d)==expected[i]['date_bytes_sha256']
   assert int(o['Parent axis ID'])==(w['parent']if w['parent']is not None else -1)and abs(float(o['Fixed parent material station'])-float(w['parent_station']))<2.e-7 and int(o['First emergence native frame'])==w['born']
   key=o.data.shape_keys;assert key and not key.use_relative and len(key.key_blocks)==len(v)and not o.modifiers
   for f,b,a in zip(d,key.key_blocks,v):
    assert b.name==('Persistent topology • seed frame'if f==1 else f'Native continuity | {int(f):03d}')and b.interpolation=='KEY_LINEAR'and np.array_equal(co(b.data,'co',3).reshape(a.shape),a);n+=1
   assert np.array_equal(co(o.data.vertices,'co',3).reshape(v[0].shape),v[0])
   fc=key.animation_data.action.fcurves.find('eval_time');assert np.array_equal(co(fc.keyframe_points,'co',2)[:,0],d)and all(x.interpolation=='LINEAR'for x in fc.keyframe_points)
   mat=o.data.materials[0];ar=L.axes[i]
   if i<593 and ar.depth<3:
    assert mat.name=='Jacaranda V2 • green-grey live shoot to pale mature bark';f=np.asarray([1,48,108,175,245,315,380,451,840],dtype='f4')
    for j in range(4):
     a=o.animation_data.action.fcurves.find('color',index=j);vals=np.asarray([L.ramp(L.age(int(t)),.075,.44)if j<3 else 1. for t in f],dtype='f4');assert a and np.array_equal(co(a.keyframe_points,'co',2),np.column_stack((f,vals)))and all(k.interpolation=='LINEAR'for k in a.keyframe_points);colors+=len(f)
   else:assert mat.name=='Native green-gray current twig'
   wood.append(dict(axis=i,actor=o.name,actual_native_key_count=len(v),actual_source_wood_key_sha256=hd(v),actual_material=mat.name))
 assert n==31427
 for d in org['actual_original_native_donors']:
  m=bpy.data.meshes[d['name']];assert len(m.vertices)==d['actual_vertices']and len(m.polygons)==d['actual_faces']and m.shape_keys is None
  assert hd(co(m.vertices,'co',3))==d['positions']and hd(co(m.edges,'vertices',2,'i4'))==d['edges']and hd(co(m.loops,'vertex_index',1,'i4').reshape(-1))==d['corners']
  off=np.r_[co(m.polygons,'loop_start',1,'i4').reshape(-1),len(m.loops)].astype('i4');assert hd(off)==d['offsets']and hd(co(m.polygons,'material_index',1,'i4').reshape(-1))==d['materials']and [x.name for x in m.materials]==d['material_names']
 count=0;ipo={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
 for r in org['rows']:
  o=bpy.data.objects[r['actor']];assert o.data.name==r['native_donor']and (o.parent.name if o.parent else None)==r['parent'];parts=[]
  for f in o.animation_data.action.fcurves:
   p=f.keyframe_points;xy=co(p,'co',2);ip=np.array([ipo[k.interpolation]for k in p],dtype='u1');parts.append([f.data_path,f.array_index,len(p),hd(xy),hd(ip)])
  assert len(parts)==r['actual_native_action_channels']and hs(sorted(parts))==r['actual_complete_curve_coordinate_and_interpolation_sha256'];count+=1
 assert count==3783
 result=dict(scope='Actual native wood-only Jac living source independent stock. Exact all802 wood axes31,427 source keys, original3783 organ native full co/interpolation signatures and17 donor geometry/slots unchanged, actual native original camera clock and new wood maturation. Foliage and reproduction stages still not applied; old native historical binary/art acceptance not claimed.',species='jac',actual_wood_stage_native_stock_pass=True,actual_native_wood_stage_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_raw_source_sha256=sha(raw),actual_original_organ_signature_receipt_sha256=sha(H),actual_native_wood_axes=len(wood),actual_native_source_keys=n,actual_actual_native_bark_age_action_knots=colors,actual_original_organ_actors_exact=count,actual_original_donors_exact=len(org['actual_original_native_donors']),actual_native_wood_rows=wood)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='actual_native_wood_rows'}))
if __name__=='__main__':
 p,h,r,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,r,Path(o).resolve(),t)
