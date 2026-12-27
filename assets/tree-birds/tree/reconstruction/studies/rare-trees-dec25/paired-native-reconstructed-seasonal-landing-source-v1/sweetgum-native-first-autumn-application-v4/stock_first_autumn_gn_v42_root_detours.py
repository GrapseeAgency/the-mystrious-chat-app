"""Independent reopened actual matrix check for one frame (bounded root-owned lane).
Run in native Blender on V4.1 only; does not save or render.
"""
import sys, argparse, hashlib,json,math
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
 if f>=.78:rot=np.asarray(r['settled_euler'])
 else:
  w=math.sin(math.pi*u)*math.sin(12.*u+13.*r['phase']);rot=np.asarray(r['release_euler'])*(1.-u)+np.asarray(r['settled_euler'])*u+np.asarray([.42,.3,.5])*w
 from mathutils import Euler
 matrix=np.asarray(Euler(tuple(rot),'XYZ').to_matrix(),float)*r['scale']
 return pos,matrix
def main():
 import bpy
 p=argparse.ArgumentParser();p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--author-sha',required=True);p.add_argument('--frame',type=int,choices=(145,164,175,200,226,382),required=True);p.add_argument('--out',type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.out.exists()and sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.plan)=='f4d2942787a529da4d230ca49462527943c9b6fdffeb26e5d2ac06c20eb806f4','exact candidate and plan')
 receipt=json.loads(a.author.read_text());need(receipt['output_sha256']==a.master_sha and receipt['source_master_sha256']=='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8','exact actual new author lineage')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);sc=bpy.context.scene;doc=json.loads(a.plan.read_text())
 sc.frame_set(a.frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();yr=float(sc['Season clock']);active=0;actual={}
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
  need(np.array_equal(read(o,'first_early_arc'),np.asarray([r['early_lateral_arc_xy_m']+[0.]for r in rows],np.float32)),'actual corrected early root detour fields')
  need(np.array_equal(read(o,'first_stable_organ_id'),ids)and np.array_equal(read(o,'first_original_host'),np.asarray([r['host']for r in rows],np.int32)),'actual exact new source identity')
  for n,key in (('first_phase','phase'),('first_release','release'),('first_duration','duration'),('first_origin','origin'),('first_ground','ground'),('first_release_euler','release_euler'),('first_settled_euler','settled_euler'),('first_scale','scale')):
   need(np.array_equal(read(o,n),np.asarray([r[key]for r in rows],np.float32)),'actual stored first source '+n)
  dn=f"Nursery-only fewer shallow lobes | {actor['variant']}"if actor['mode']=='nursery'else f"True sweetgum leaf {actor['variant']} | lamina and veins"
  donor=bpy.data.objects[f"First-autumn persistence donor {actor['mode']} {actor['variant']}"];orig=bpy.data.objects[dn]
  xyz0=np.empty(len(orig.data.vertices)*3,np.float32);orig.data.vertices.foreach_get('co',xyz0);xyz1=np.empty(len(donor.data.vertices)*3,np.float32);donor.data.vertices.foreach_get('co',xyz1)
  need(np.array_equal(xyz0,xyz1),'actual unchanged physical donor positions')
  for m in donor.data.materials:
   a0=next(n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled').inputs['Alpha'].default_value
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
 if a.frame in (175,200):need(active==478,'all actual first autumn donors persist through winter')
 if a.frame in (145,226,382):need(active==0,'actual first autumn absent outside correct time')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.native-first-autumn-v42-independent-frame-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_frame':a.frame,'actual_year':yr,'actual_instances':active,'actors':checks,'source_unchanged':True,'status':'one exact actual frame stock, not full early route collision or optics'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
