"""Independent actual native Jac reproductive stock. Re-execute archived
biological flower/fruit formula into read-only witness stubs; verify actual
all new real source station transforms and visibility clocks, original
flower and fruit donors/actions and retained prior native actor identity
routes. No native source mutation or final artistic acceptance."""
from pathlib import Path
import sys,json,hashlib,ast,math,random
from math import sin,cos,pi,exp
import numpy as np,bpy
from mathutils import Vector as V
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_jac_living_foliage_stage_v1 import bind_recipe
from author_actual_jac_living_reproductive_stage_v1 import routes,hs
from verify_actual_jac_living_foliage_stage_stock_v1 import co,hd
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(master,ms,rs,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_REPRODUCTIVE_STAGE_STOCK_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=master.parent/'actual-jac-living-reproductive-stage-author-receipt.json';assert sha(p)==rs;R=json.loads(p.read_bytes());A=json.loads(master.with_suffix('.author.json').read_bytes());assert R['actual_native_reproductive_stage_author_pass']and R['actual_saved_master_sha256']==ms==A['sha256']and R['actual_saved_author_sha256']==sha(master.with_suffix('.author.json'))
 base=D.parents[1];L,old,extra,axes,artist=bind_recipe(base,A['stable_axis_history']);H=json.loads(source.bound(base,source.PINS['jac']['author']).read_bytes());assert all(A[k]==H[k]for k in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'))and [len(A[k])for k in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')]==[6128,2644,320]
 prior=D/'actual-jac-living-foliage-stage-native-v1/Cerrado-Jacaranda-Living-Foliage-Stage-v1.author.json';O0=json.loads(prior.read_bytes());assert O0['sha256']==R['actual_native_parent_master_sha256']and O0['leaf_anchor_witnesses']==A['leaf_anchor_witnesses']and O0['stable_axis_history']==A['stable_axis_history']and O0['life_camera_rows']==A['life_camera_rows']
 q=D/'actual-jac-living-foliage-stage-native-stock-v1/actual-jac-living-foliage-stage-stock-receipt.json';assert sha(q)==R['actual_native_prior_foliage_stock_sha256']and json.loads(q.read_bytes())['actual_native_foliage_stage_stock_pass']
 orig=D/'actual-jac-original-native-organ-signatures-pure-v1.json';assert sha(orig)=='74a9d87a56d97ef5a2838307e699ce921896c7c6b4d0cdf76f1ad6417210918b';O=json.loads(orig.read_bytes());ipo={'CONSTANT':0,'LINEAR':1,'BEZIER':2};oldrepro=0
 for w in O['actual_original_native_donors']:
  if w['name'].startswith('Native twice-divided'):continue
  m=bpy.data.meshes[w['name']];assert m.shape_keys is None and len(m.vertices)==w['actual_vertices']and len(m.polygons)==w['actual_faces']and hd(co(m.vertices,'co',3))==w['positions']and hd(co(m.edges,'vertices',2,'i4'))==w['edges']and hd(co(m.loops,'vertex_index',1,'i4').reshape(-1))==w['corners'];off=np.r_[co(m.polygons,'loop_start',1,'i4').reshape(-1),len(m.loops)].astype('i4');assert hd(off)==w['offsets']and hd(co(m.polygons,'material_index',1,'i4').reshape(-1))==w['materials']and [x.name for x in m.materials]==w['material_names']
 for w in O['rows']:
  if w['kind']=='leaf':continue
  o=bpy.data.objects[w['actor']];assert o.data.name==w['native_donor']and (o.parent.name if o.parent else None)==w['parent'];parts=[]
  for f in o.animation_data.action.fcurves:
   pp=f.keyframe_points;xy=co(pp,'co',2);ip=np.array([ipo[k.interpolation]for k in pp],dtype='u1');parts.append([f.data_path,f.array_index,len(pp),hd(xy),hd(ip)])
  assert len(parts)==w['actual_native_action_channels']and hs(sorted(parts))==w['actual_complete_curve_coordinate_and_interpolation_sha256'];oldrepro+=1
 assert oldrepro==961
 class Fake(dict):
  def __init__(self,n,m,c):super().__init__();self.name=n;self.mesh=m;self.coll=c
 B=bpy.data;F=A['physical_pose_frames'];assert F==L.wind;CF=B.collections['Jacaranda V2 • clustered violet tubular panicles'];CP=B.collections['Jacaranda V2 • fruit cohorts'];created={};gates=set()
 def actual(n):o=B.objects.get(n);assert o is not None;return o
 def obj(n,m,c):return Fake(n,m,c)
 def animate(fake,rows):
  o=B.objects[fake.name];assert o.data==fake.mesh and o.parent is None and fake.coll in o.users_collection and len(o.animation_data.action.fcurves)==11 and len(rows)==55
  for k,v in fake.items():assert o.get(k)==v
  for path,col in (('location',1),('rotation_euler',2),('scale',3)):
   for j in range(3):
    f=o.animation_data.action.fcurves.find(path,index=j);want=np.asarray([[float(r[0]),float(r[col]if col==3 else r[col][j])]for r in rows],dtype='f4');assert np.array_equal(co(f.keyframe_points,'co',2),want)and all(x.interpolation=='LINEAR'for x in f.keyframe_points),(fake.name,path,j)
  created[fake.name]=fake
 def hide(fake,dates):
  o=B.objects[fake.name]
  for path in ('hide_render','hide_viewport'):
   f=o.animation_data.action.fcurves.find(path,index=0);want=np.asarray([[x,float(not y)]for x,y in dates],dtype='f4');assert np.array_equal(co(f.keyframe_points,'co',2),want)and all(x.interpolation=='CONSTANT'for x in f.keyframe_points),(fake.name,path)
  gates.add(fake.name)
 S0={'leaf_anchor_witnesses':list(O0['leaf_anchor_witnesses']),'flower_anchor_witnesses':list(O0['flower_anchor_witnesses']),'fruit_anchor_witnesses':list(O0['fruit_anchor_witnesses'])};n=ast.parse(artist.read_bytes()).body;assert n[85].lineno==171 and n[95].lineno==208 and n[104].lineno==236 and n[110].lineno==251
 tree=ast.Module(body=n[85:90]+n[95:104]+n[105:111],type_ignores=[]);ast.fix_missing_locations(tree);env={'A':S0,'D':B,'L':L,'old':old,'extra':extra,'axes':axes,'F':F,'CF':CF,'CP':CP,'actual':actual,'obj':obj,'animate':animate,'hide':hide,'random':random,'math':math,'sin':sin,'cos':cos,'pi':pi,'exp':exp,'W':2*pi,'V':V,'np':np};exec(compile(tree,str(artist),'exec'),env)
 assert env['flower_add']==1919==len(CF.objects)and env['fruit_add']==84==len(CP.objects)and set(created)==gates=={o.name for o in list(CF.objects)+list(CP.objects)}and len(created)==2003 and S0['flower_anchor_witnesses']==A['flower_anchor_witnesses']and S0['fruit_anchor_witnesses']==A['fruit_anchor_witnesses']
 for name,fake in created.items():
  o=B.objects[name]
  for k,v in fake.items():assert o.get(k)==v
 pigment=[]
 for name,color in [('Violet tube shaded base',(.177,.041,.355)),('Lilac open corolla',(.33,.101,.62)),('Outer blue violet petal margin',(.25,.059,.55))]:
  m=B.materials[name];count=0
  for node in m.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':v=node.inputs['Base Color'].default_value
   elif node.type=='BSDF_TRANSLUCENT':v=node.inputs[0].default_value
   else:continue
   assert np.array_equal(np.asarray(v,dtype='f4'),np.asarray((*color,1),dtype='f4'));count+=1
  assert count;pigment.append(dict(material=name,actual_source_nodes_checked=count))
 priorobjects=routes(o for o in bpy.context.scene.objects if o.name not in created);assert hs(priorobjects)==R['actual_all_old_native_actor_routes_sha256']and len(priorobjects)==R['actual_all_old_native_actor_count']
 result=dict(scope='Independent actual reopened native Jac reproduction: all 1,919 new terminal panicle,84 paired capsule native source pose/gate curves, original 961 reproductive actor actions/donors, actual source three violet pigment graphs and all previous native actor identity routes verified. Prior independent wood/foliage stock exact; ground/optics held.',actual_native_reproductive_stage_stock_pass=True,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_original_reproductive_actors_verified=oldrepro,actual_new_reproductive_source_pose_and_gates_verified=len(created),actual_new_flower_actors=1919,actual_new_fruit_actors=84,actual_native_original_actor_routes_verified=len(priorobjects),actual_violet_pigment_source_checks=pigment,actual_final_art_held=True)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':
 p,h,r,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,r,Path(o).resolve(),t)
