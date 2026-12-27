"""Independent reopened actual matrix check for one frame (bounded root-owned lane).
Run in native Blender on V4.1 only; does not save or render.
"""
import sys, argparse, hashlib,json,math
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def read(o,k):
 a=o.data.attributes[k];t=a.data_type;v=np.empty((len(a.data),3),np.float32)if t=='FLOAT_VECTOR'else np.empty(len(a.data),np.int32 if t=='INT'else np.float32)
 a.data.foreach_get('vector'if t=='FLOAT_VECTOR'else 'value',v.reshape(-1));return v
def arrsha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def smooth(x):x=min(1.,max(0.,x));return x*x*(3.-2.*x)
def expected(r,yr):
 f=min(1.,max(0.,(yr-r['release'])/r['duration']));u=smooth(f/.78);v=smooth((f-.78)/.22)
 origin=np.asarray(r['origin']);ground=np.asarray(r['ground']);h=max(.06,min(.42,.2*(origin[2]-ground[2])))
 pos=origin*(1.-u)+ground*u+[0.,0.,h*u*(1.-v)]
 if f<.78:pos[:2]+=np.asarray(r['early_lateral_arc_xy_m'])*math.sin(math.pi*u)**2
 kk=min(1.,max(0.,f/.24));pos+=np.asarray(r.get('source_outward_detachment_vector_m',[0.,0.,0.]))*6.75*kk*(1-kk)**2
 if f>=.78:rot=np.asarray(r['settled_euler'])
 else:
  w=math.sin(math.pi*u)*math.sin(12.*u+13.*r['phase']);rot=np.asarray(r['release_euler'])*(1.-u)+np.asarray(r['settled_euler'])*u+np.asarray([.42,.3,.5])*w
 from mathutils import Euler
 matrix=np.asarray(Euler(tuple(rot),'XYZ').to_matrix(),float)*r['scale']
 return pos,matrix
def main():
 import bpy
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--author-sha',required=True);p.add_argument('--frame',type=int,choices=(1,48,56,145,164,175,200,226,382),required=True);p.add_argument('--parent-stock',type=Path,required=True);p.add_argument('--parent-stock-sha',required=True);p.add_argument('--nursery-proof',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.out.exists()and sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.plan)=='5e6b6fb2be6f2b618138fa8712e0e7aec59cd037ec375aaa1a2d6118874a967c'and sha(a.parent_stock)==a.parent_stock_sha and sha(a.nursery_proof)=='dff9f98ab3bd548ab66b5e2e9e13a6c9c7c2dbd533ee9995f87bd023f307cc87','exact candidate and plan')
 receipt=json.loads(a.author.read_text());parent=json.loads(a.parent_stock.read_text());nursery=json.loads(a.nursery_proof.read_text());need(receipt['schema']=='anuxeve.ginkgo.native.first-autumn-v48-physical-soil-nursery-birth-author'and receipt['output_sha256']==a.master_sha and receipt['source_master_sha256']=='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c'and receipt['source_actual_physical_parent_sha256']==parent['actual_master_sha256']and receipt['source_actual_physical_parent_stock_sha256']==a.parent_stock_sha and ((parent['schema']=='anuxeve.ginkgo.v54.integrated-cortex-soil-independent-full-native-stock' and parent['actual_integrated_physical_soil_proof_sha256']=='9fc9afe1f70bedee22107669f461c8725013116f2a5e7865f0e7416f9098e02d' and parent['actual_original_mother_bark_age_and_geometry_retained'])or(parent['schema']=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-independent-full-stock' and parent['actual_original_mother_geometry_preserved']and parent['actual_evaluated_soil_age_field_matches_scene'])),'exact actual new physical soil parent and source author lineage')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);sc=bpy.context.scene;doc=json.loads(a.plan.read_text())
 sc.frame_set(a.frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();yr=float(sc['Season clock']);active=0;actual={}
 soil=sc.objects['Continuous textured near soil through far meadow'];wood=sc.objects['Original seed topology | anatomical rings and rooted flares'];need(len(soil.data.vertices)==73441 and len(soil.data.shape_keys.key_blocks)==20,'actual true physical soil shape topology retained')
 for k,h in zip(soil.data.shape_keys.key_blocks,parent.get('actual_integrated_soil_keys_sha256s',parent.get('actual_all_new_physical_soil_keys_sha256s'))):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(arrsha(v)==h,'actual exact original physical soil keys retained')
 # Independently actual evaluated soil grade at the requested native date,
 # not only the raw saved terrain keys. Actual growth-age field must match.
 ages=np.asarray([0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.]);age=float(sc['Growth age']);i=max(0,min(len(ages)-2,int(np.searchsorted(ages,age,side='right')-1)));u=float(np.clip((age-ages[i])/(ages[i+1]-ages[i]),0.,1.));s0=np.empty(len(soil.data.vertices)*3,np.float32);s1=np.empty_like(s0);soil.data.shape_keys.key_blocks[i].data.foreach_get('co',s0);soil.data.shape_keys.key_blocks[i+1].data.foreach_get('co',s1)
 se=soil.evaluated_get(d);sm=se.to_mesh()
 try:
  sv=np.empty(len(sm.vertices)*3,np.float32);sm.vertices.foreach_get('co',sv);sa=np.empty(len(sm.vertices),np.float32);sm.attributes['anuxeve_actual_ground_growth_age'].data.foreach_get('value',sa);soilerr=float(np.max(np.abs(sv-(s0*(1-u)+s1*u))));need(len(sm.vertices)==73441 and len(sm.polygons)==72900 and soilerr<.000035 and np.max(np.abs(sa-age))<.00002,'actual independent native current physical soil geometry and age')
 finally:se.to_mesh_clear()
 e=wood.evaluated_get(d);me=e.to_mesh()
 try:
  v=np.empty(len(me.vertices),np.float32);me.attributes['anuxeve_actual_evaluated_wood_growth_age'].data.foreach_get('value',v);need(np.max(np.abs(v-float(sc['Growth age'])))<.00002,'actual original mother repaired evaluated age retained')
 finally:e.to_mesh_clear()
 nursery_actual=None
 if a.frame in (1,48,56):
  sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'paired-nursery-live-growth-source-v1'));from apply_actual_pair_nursery_birth_unfolding_native import snapshot
  nursery_actual=snapshot(sc,wood,a.frame,nursery,False);need(nursery_actual['actual_nursery_count']=={1:0,48:5,56:10}[a.frame],'actual independent biological attached nursery counts')

 for inst in d.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  n=inst.parent.original.name
  if n.startswith('First autumn physical descent and winter '):actual.setdefault(n,[]).append(np.asarray(inst.matrix_world,float))
 checks=[]
 for actor in doc['actors']:
  old=bpy.data.objects[actor['name']];rows=actor['rows'];ids=np.asarray([r['stable_id']for r in rows],np.int32);oldids=read(old,'stable_organ_id')
  for n,h in actor['source_fields'].items():need(arrsha(read(old,n))==h,'actual unchanged old actor field '+n)
  need(np.array_equal(read(old,'first_autumn_replacement'),np.isin(oldids,ids).astype(np.float32)),'actual exact original visibility mask')
  if actor['mode']=='leaf':
   litter=bpy.data.objects[f"Own last-fall litter {actor['variant']}"];need(np.array_equal(read(litter,'first_autumn_replacement'),np.isin(read(litter,'stable_organ_id'),ids).astype(np.float32)),'actual old litter exact mask')
  name='First autumn physical descent and winter '+actor['name'];o=bpy.data.objects[name]
  need(np.array_equal(read(o,'first_early_arc'),np.asarray([r['early_lateral_arc_xy_m']+[0.]for r in rows],np.float32))and np.array_equal(read(o,'first_outward_nursery_kick'),np.asarray([r.get('source_outward_detachment_vector_m',[0.,0.,0.])for r in rows],np.float32)),'actual corrected early root and outward nursery detour fields')
  if actor['mode']=='nursery':need(np.array_equal(read(old,'anuxeve_actual_nursery_outward_yaw_delta'),np.asarray([next(q['actual_outward_yaw_delta_rad']for q in nursery['rows']if q['stable_id']==int(x))for x in oldids],np.float32)),'actual original attached nursery true outward yaw linked')
  need(np.array_equal(read(o,'first_stable_organ_id'),ids)and np.array_equal(read(o,'first_original_host'),np.asarray([r['host']for r in rows],np.int32)),'actual exact new source identity')
  for n,key in (('first_phase','phase'),('first_release','release'),('first_duration','duration'),('first_origin','origin'),('first_ground','ground'),('first_release_euler','release_euler'),('first_settled_euler','settled_euler'),('first_scale','scale')):
   need(np.array_equal(read(o,n),np.asarray([r[key]for r in rows],np.float32)),'actual stored first source '+n)
  dn=f"True ginkgo leaf {actor['variant']} | lamina and veins"
  donor=bpy.data.objects[f"First-autumn persistence donor {actor['mode']} {actor['variant']}"];orig=bpy.data.objects[dn]
  xyz0=np.empty(len(orig.data.vertices)*3,np.float32);orig.data.vertices.foreach_get('co',xyz0);xyz1=np.empty(len(donor.data.vertices)*3,np.float32);donor.data.vertices.foreach_get('co',xyz1)
  need(np.array_equal(xyz0,xyz1),'actual unchanged physical donor positions')
  for m in donor.data.materials:
   nt=m.node_tree.evaluated_get(d);node=next(n for n in nt.nodes if n.label=='First autumn persistence whole-shader opacity');a0=node.inputs[0].default_value
   original=next(n for n in m.node_tree.nodes if n.label=='First autumn persistence whole-shader opacity');dp=original.inputs[0].path_from_id('default_value');ds=[x for x in m.node_tree.animation_data.drivers if x.data_path==dp];need(len(ds)==1 and ds[0].driver.is_valid and ds[0].driver.variables[0].targets[0].id==sc,'actual source persistence driver valid Scene target')
   alpha=smooth((1.32-yr)/.185);need(abs(a0-alpha)<.00002,'actual persistence opacity curve')
  eligible=[r for r in rows if yr>=float(np.float32(r['release']))and yr<1.32]
  got=actual.get(name,[]);need(len(got)==len(eligible),'actual expected physical instances '+name)
  active+=len(eligible);er=0.;rr=0.
  if got:
   matrices=np.stack(got);positions=matrices[:,:3,3];available=set(range(len(got)))
   for r in eligible:
    pos,mat=expected(r,yr);dist=np.linalg.norm(positions-pos,axis=1);order=np.argsort(dist);k=next(int(i)for i in order if i in available);available.remove(k)
    er=max(er,float(dist[k]));rr=max(rr,float(np.max(np.abs(matrices[k,:3,:3]-mat))))
   need(er<.00015 and rr<.0002,'actual native position/rotation/scale differs from proved source '+name)
  checks.append({'actor':name,'original_source_rows':actor['source_row_count'],'actual_expected_instances':len(eligible),'actual_native_instances':len(got),'max_native_position_error_m':er,'max_native_matrix_error':rr})
 need(active==sum(map(len,actual.values()))and sha(a.master)==a.master_sha,'actual candidate not modified')
 if a.frame in (175,200):need(active==793,'all actual first autumn donors persist through winter')
 if a.frame in (1,48,56,145,226,382):need(active==0,'actual first autumn absent outside correct time')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.native-first-autumn-v48-physical-soil-nursery-independent-frame-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_frame':a.frame,'actual_year':yr,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_native_nursery_birth_snapshot':nursery_actual,'actual_instances':active,'actual_native_current_ground_geometry_sha256':arrsha(sv),'actual_native_current_ground_age_sha256':arrsha(sa),'actual_native_source_ground_position_max_error_m':soilerr,'actors':checks,'source_unchanged':True,'status':'one exact actual frame stock, not full early route collision or optics'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
