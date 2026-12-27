"""Native distinct physical root-soil grade mesh candidate after actual V44
full-stocked contact pigment. No native run here. Original mother wood,
materials, soil object transform, age field and outside original stations
retained. Newly refined actual soil keys grow irregular shallow banks.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
from sweetgum_v221_rounded_root_variable_contact_soil_source import actual_bank
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from root_taper_source import setup,transform,digest,sha,need
PROOF='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
AUDIT='21576fa2a5ff5d6cbef6de9aac5ca1a05ecb44fe533a064a631908e6e12c6091'
AGE='anuxeve_actual_ground_growth_age'
ORIGINAL='4c9ae827affb6054442a1b6626462917890a527244bbaa5467080ae95ce97fdd'
def generate(cache,audit,proof):
 roots,ages,keys,used,tri,role,fids,rings=setup(cache);need(roots==audit['root_plan']and not proof['held_new_possible_floating_or_unburied_tips'],'actual exact source root and developed soil proof')
 tr,trids,_=domains(cache,roots,used);u=makegrid();X,Y,z=gradegrid(u);base=np.stack((X,Y,z),-1).astype(np.float32);out=[]
 for age,V,row in zip(ages,keys,proof['actual_new_soil_shape_keys']):
  W=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(W)==row['actual_new_rounded_wood_source_sha256'],'exact actual V41 mother source')
  h,_,_=actual_bank(u,roots,rings,W[used],age);a=base.copy();a[:,:,2]=(z+h).astype(np.float32);need(digest(a)==row['actual_new_soil_xyz_sha256'],'exact actual new physical grade key')
  out.append(a.reshape(-1,3))
 n=len(u);f=np.asarray([(y*n+x,y*n+x+1,(y+1)*n+x+1,(y+1)*n+x)for y in range(n-1)for x in range(n-1)],np.int32)
 return ages,out,f
def expected(age,ages,keys):
 lo=max(0,min(len(ages)-2,int(np.searchsorted(ages,age,side='right')-1)));f=np.clip((age-ages[lo])/(ages[lo+1]-ages[lo]),0,1);return keys[lo]*(1-f)+keys[lo+1]*f
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','cache','audit','proof','stage','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.audit)==AUDIT and sha(a.proof)==PROOF and not a.output.exists()and not a.receipt.exists(),'exact actual parent source and fresh output')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());need(ar['schema']=='anuxeve.sweetgum.visible-root-taper-v22-after-repaired-age-bark-native-author'and st['schema']=='anuxeve.sweetgum.v22.rounded-root-evaluated-age-independent-full-stock'and ar['output_sha256']==st['actual_master_sha256']==a.master_sha and st['actual_author_sha256']==a.author_sha and st['source_unchanged']and st['actual_original_face_topology_and_roles_exact']and st['all_actual_evaluated_material_age_vertices_match_scene']and st['actual_rounded_root_source_sha256']=='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b','actual full-stocked V44 material/physical ground source')
 need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original geometry age control builder');sys.path.insert(0,str(a.stage));from botanical_nodes import prop_driver,G
 ages,keys,faces=generate(a.cache,json.loads(a.audit.read_text()),json.loads(a.proof.read_text()))
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;o=s.objects['Continuous textured near soil through far meadow'];old=o.data
 v=np.empty(len(old.vertices)*3,np.float32);old.vertices.foreach_get('co',v);need(digest(v)==ORIGINAL and len(old.vertices)==13456 and len(old.polygons)==13225 and len(old.materials)==1 and not old.shape_keys and len(o.modifiers)==0 and np.array_equal(np.asarray(o.matrix_world,float),np.eye(4)),'actual original V44 physical terrain and evaluated field')
 material=old.materials[0];old.use_fake_user=True;new=bpy.data.meshes.new('True fine near-root soil microterrain | V221');new.from_pydata(keys[0].tolist(),[],faces.tolist());new.update();new.materials.append(material)
 for p0 in new.polygons:p0.use_smooth=True
 o.data=new;gg=G('Actual evaluated growth age | physical root soil',True);store=gg.node('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=AGE;gg.set(store.inputs['Geometry'],gg.a.outputs['Geometry']);val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));gg.set(val,gg.a.outputs['Growth age']);gg.finish(o,s,store.outputs['Geometry']);o.shape_key_add(name='Basis | unchanged grade at original nursery')
 for i,b in enumerate(ages[1:],1):
  l=ages[i-1];n=ages[i+1]if i+1<len(ages)else 1.;q=o.shape_key_add(name=f'Actual grown shallow root bank {i:02d} | {b:.3f}');q.data.foreach_set('co',keys[i].reshape(-1))
  expr=f'max(0,min(1,(v-{l:.7f})/{b-l:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))';prop_driver(q,'value',s,'Growth age',expr)
 wood=s.objects['Original seed topology | anatomical rings and rooted flares'];checks=[]
 for r in st['actual_native_evaluated_geometry_and_age_frames']:
  f=r['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);w=wood.evaluated_get(d);me=e.to_mesh();wm=w.to_mesh()
  try:
   V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);g=np.empty(len(me.vertices),np.float32);me.attributes[AGE].data.foreach_get('value',g);age=float(s['Growth age']);delta=float(np.max(np.abs(V.reshape(-1,3)-expected(age,ages,keys))));need(len(me.vertices)==73441 and len(me.polygons)==72900 and delta<.000035 and np.max(np.abs(g-age))<.00002,'actual evaluated fine source terrain plus actual shader age field')
   z=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',z);need(digest(z)==r['actual_evaluated_root_geometry_sha256'],'actual original mother root/wood untouched')
   checks.append({'frame':f,'actual_growth_age':age,'actual_new_soil_geometry_sha256':digest(V),'actual_source_grade_max_error_m':delta,'actual_native_ground_age_sha256':digest(g),'actual_original_mother_geometry_sha256':digest(z)})
  finally:e.to_mesh_clear();w.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.v221.actual-physical-root-soil-microterrain-native-author','source_parent_sha256':a.master_sha,'source_parent_author_sha256':a.author_sha,'source_parent_full_stock_sha256':a.stock_sha,'actual_new_physical_grade_source_proof_sha256':PROOF,'actual_new_soil_vertices':73441,'actual_new_soil_quads':72900,'actual_exact_soil_key_sha256s':[digest(q)for q in keys],'actual_original_soil_geometry_retained_as_immutable_disconnected_data':True,'actual_native_evaluated_soil_wood_age_frames':checks,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual new authored physical terrain with independent full reopen, root/soil/seasonal landing/optics pending. Original parent native source and old ground data retained.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
