"""Independent stock of meaningful actual Jac foliage stage. Reopen native
and replay exact frozen source opposite leaf artist formula into read-only
witness stubs, compare every actual 3,306 new leaf pose FCurve, all existing
old native donor/actor local source plus exact published living opening
changes, original flowers/fruit and all prior independent wood keys.
No extra native geometry authored, no visual acceptance."""
from pathlib import Path
import sys,json,hashlib,ast,array,math,random
from math import sin,cos,pi,exp
import numpy as np,bpy
from mathutils import Vector as V
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_jac_living_foliage_stage_v1 import bind_recipe
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from derive_actual_jac_young_true_leaf_emergence_v1 import old_living_scale
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def co(c,p,n,dt='f4'):
 a=np.empty(len(c)*n,dtype=dt);c.foreach_get(p,a);return a.reshape(-1,n)
def main(master,ms,rs,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_FOLIAGE_STAGE_STOCK_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=master.parent/'actual-jac-living-foliage-stage-author-receipt.json';assert sha(p)==rs;R=json.loads(p.read_bytes());A=json.loads(master.with_suffix('.author.json').read_bytes());assert R['actual_native_foliage_author_pass']and R['actual_saved_master_sha256']==ms==A['sha256']and R['actual_saved_author_sha256']==sha(master.with_suffix('.author.json'))
 base=D.parents[1];H=json.loads(source.bound(base,source.PINS['jac']['author']).read_bytes());assert A['stable_axis_history']==H['stable_axis_history']and A['leaf_anchor_witnesses']==H['leaf_anchor_witnesses']and len(A['leaf_anchor_witnesses'])==6128
 origp=D/'actual-original-source-reauthor-jac-v1/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend';origA=json.loads(origp.with_suffix('.author.json').read_bytes());assert A['flower_anchor_witnesses']==origA['flower_anchor_witnesses']and A['fruit_anchor_witnesses']==origA['fruit_anchor_witnesses']and A['physical_pose_frames']==origA['physical_pose_frames']and A['life_camera_rows']==origA['life_camera_rows']
 raw=D/'actual-stock-mathutils-recipe-coordinate-full-jac-v1/reconstructed-original-coordinate-arrays.npz';assert sha(raw)=='3a90241427b189fde12f43c9c9b321691753b0c858cbb6ee2772ac549108ab0f';total=0
 with np.load(raw,allow_pickle=False)as z:
  for i,w in enumerate(A['stable_axis_history']):
   o=bpy.data.objects[w['native_object']];k=f'axis_{i:04d}';d=z[k+'_dates'];v=z[k+'_rings'];key=o.data.shape_keys;assert key and not key.use_relative and len(key.key_blocks)==len(v)
   for b,x in zip(key.key_blocks,v):assert np.array_equal(co(b.data,'co',3).reshape(x.shape),x);total+=1
   assert np.array_equal(co(key.animation_data.action.fcurves.find('eval_time').keyframe_points,'co',2)[:,0],d)
 assert total==31427
 ep=D/'actual-jac-early-original-leaf-source-actions-pure-v3/actual-jac-early-original-leaf-source-actions-receipt-v3.json';assert sha(ep)=='644d7c4c55d1a67097029245471ebcb75096f28bbef365e0bfa5e2927aeb1a83';E=json.loads(ep.read_bytes());en=ep.parent/'actual-jac-early-original-leaf-source-actions-v3.npz';assert sha(en)==E['actual_numeric_archive_sha256']and len(E['donors'])==7
 orig=D/'actual-jac-original-native-organ-signatures-pure-v1.json';assert sha(orig)=='74a9d87a56d97ef5a2838307e699ce921896c7c6b4d0cdf76f1ad6417210918b';O=json.loads(orig.read_bytes());ec={x['actor']:x for x in E['rows']};don={x['donor']:x for x in E['donors']};ipo={'CONSTANT':0,'LINEAR':1,'BEZIER':2};oldleaves=oldrepro=changed=0
 with np.load(en,allow_pickle=False)as z:
  for r in O['actual_original_native_donors']:
   m=bpy.data.meshes[r['name']];assert len(m.vertices)==r['actual_vertices']and len(m.polygons)==r['actual_faces']and m.shape_keys is None
   if r['name']in don:
    x=don[r['name']];assert np.array_equal(co(m.vertices,'co',3),z[x['archive_tag']+'_living_v2'])and hd(co(m.vertices,'co',3))==x['actual_exact_living_v2_recipe_xy_position_sha256']
   else:assert hd(co(m.vertices,'co',3))==r['positions']
   assert hd(co(m.edges,'vertices',2,'i4'))==r['edges']and hd(co(m.loops,'vertex_index',1,'i4').reshape(-1))==r['corners'];off=np.r_[co(m.polygons,'loop_start',1,'i4').reshape(-1),len(m.loops)].astype('i4');assert hd(off)==r['offsets']and hd(co(m.polygons,'material_index',1,'i4').reshape(-1))==r['materials']and [x.name for x in m.materials]==r['material_names']
  for r in O['rows']:
   o=bpy.data.objects[r['actor']];assert o.data.name==r['native_donor']and (o.parent.name if o.parent else None)==r['parent'];parts=[]
   if r['kind']=='leaf':oldleaves+=1
   else:oldrepro+=1
   e=ec.get(r['actor']);mod=e is not None and e['axis']==0 and e['original_first']<=55
   if mod:
    changed+=1;assert len(o.animation_data.action.fcurves)==9
    for f in o.animation_data.action.fcurves:
     k=f'{f.data_path}:{f.array_index}';C=e['actual_native_curves'][k];v=z[C['array']];assert hd(v)==C['sha256']
     if f.data_path=='scale':v=old_living_scale(v,e['original_first'],e['original_station'],0)
     assert np.array_equal(co(f.keyframe_points,'co',2),v)and all(p.interpolation=='LINEAR'for p in f.keyframe_points),r['actor']
   else:
    for f in o.animation_data.action.fcurves:
     pp=f.keyframe_points;xy=co(pp,'co',2);ip=np.array([ipo[k.interpolation]for k in pp],dtype='u1');parts.append([f.data_path,f.array_index,len(pp),hd(xy),hd(ip)])
    assert len(parts)==r['actual_native_action_channels']and hs(sorted(parts))==r['actual_complete_curve_coordinate_and_interpolation_sha256'],r['actor']
 assert oldleaves==2822 and oldrepro==961 and changed==7
 L,old,extra,axes,artist=bind_recipe(base,A['stable_axis_history']);F=A['physical_pose_frames'];assert F==L.wind
 # Read-only actor witness stub; original exact source loop assigns custom
 # biological metadata here, not to actual Blender objects.
 class Fake(dict):
  def __init__(self,n,m):super().__init__();self.name=n;self.mesh=m
 created=[]
 def obj(n,m,c):return Fake(n,m)
 def animate(fake,rows):
  o=bpy.data.objects[fake.name];assert o.data==fake.mesh and o.parent is None and len(o.animation_data.action.fcurves)==9 and len(rows)==55
  for k,v in fake.items():assert o.get(k)==v
  for path,col in (('location',1),('rotation_euler',2),('scale',3)):
   for j in range(3):
    f=o.animation_data.action.fcurves.find(path,index=j);want=np.asarray([[float(r[0]),float(r[col]if col==3 else r[col][j])]for r in rows],dtype='f4');assert np.array_equal(co(f.keyframe_points,'co',2),want)and all(x.interpolation=='LINEAR'for x in f.keyframe_points),(fake.name,path,j)
  created.append(fake.name)
 source0={'leaf_anchor_witnesses':list(origA['leaf_anchor_witnesses']),'flower_anchor_witnesses':list(origA['flower_anchor_witnesses']),'fruit_anchor_witnesses':list(origA['fruit_anchor_witnesses'])}
 LM=[bpy.data.meshes[f'Native twice-divided compound leaf • {j:02d}']for j in range(7)]
 nodes=ast.parse(artist.read_bytes()).body;assert nodes[85].lineno==171 and nodes[94].lineno==204
 tree=ast.Module(body=nodes[85:95],type_ignores=[]);ast.fix_missing_locations(tree)
 env={'A':source0,'L':L,'old':old,'extra':extra,'axes':axes,'F':F,'LM':LM,'CL':None,'obj':obj,'animate':animate,'random':random,'math':math,'sin':sin,'cos':cos,'pi':pi,'exp':exp,'W':2*pi,'V':V,'np':np}
 exec(compile(tree,str(artist),'exec'),env);assert env['leaf_add']==len(created)==3306 and source0['leaf_anchor_witnesses']==A['leaf_anchor_witnesses'];CL=bpy.data.collections['Jacaranda V2 • real additional compound foliage'];assert set(created)=={o.name for o in CL.objects}
 result=dict(scope='Actual native living foliage milestone independent stock: actual 3,306 new opposite-paired leaf actors every original exact source FCurve, all old2,822 leaf actor actions except seven exact published first growth changes, all seven actual donor XY source payloads exact. Native all31,427 prior wood source keys unchanged and all961 original flower/fruit local action signatures unchanged. Camera and terrain prior unchanged; reproduction and structural later, no final art.',actual_native_foliage_stage_stock_pass=True,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_prior_wood_source_keys_exact=total,actual_original_leaf_actor_rows_verified=oldleaves,actual_original_flower_fruit_actor_rows_verified=oldrepro,actual_original_first_leaf_actor_source_changes_exact=changed,actual_new_opposite_foliage_pose_rows_exact=len(created),actual_total_leaf_actors=len(A['leaf_anchor_witnesses']),actual_full_geometry_donor_count_exact=len(O['actual_original_native_donors']),actual_source_new_leaf_actor_names=created)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='actual_source_new_leaf_actor_names'}))
if __name__=='__main__':
 p,h,r,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,r,Path(o).resolve(),t)
