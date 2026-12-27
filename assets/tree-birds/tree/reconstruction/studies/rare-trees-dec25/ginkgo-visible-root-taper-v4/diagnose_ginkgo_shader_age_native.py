"""Read-only actual scene/material shader age driver diagnostic.
No save, render, predicate waiver or geometry changes."""
import argparse,hashlib,json,sys
from pathlib import Path
MASTER={'v3':'62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c','v41':'fcb8cf276cd48ea659dd2414b65479e8b55bb3b79ada74dba274bbffe627cc14'}
LABEL='Actual original woody tissue age'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 import bpy
 p=argparse.ArgumentParser();p.add_argument('--candidate',choices=MASTER,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==MASTER[a.candidate] and not a.out.exists(),'exact immutable native diagnostic')
 # Explicit same no-autoexec factory state used by actual stock/optics.
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];rows=[]
 def get(f):
  try:return f()
  except Exception as ex:return {'diagnostic_unavailable':type(ex).__name__+': '+str(ex)}
 def nt_record(nt,d,frame):
  if nt is None:return {'missing':True}
  n=[x for x in nt.nodes if x.label==LABEL]
  if len(n)!=1:return {'age_node_count':len(n)}
  n=n[0];sock=n.outputs[0];path=sock.path_from_id('default_value');out={'node_tree_name':nt.name,'node_tree_is_evaluated':bool(nt.is_evaluated),'age_socket_value':float(sock.default_value),'actual_path':path,'path_resolved_value':get(lambda:float(nt.path_resolve(path)))}
  ad=nt.animation_data
  dr=[] if ad is None else [x for x in ad.drivers if x.data_path==path]
  out['matching_driver_count']=len(dr);out['driver_info']=[]
  for f in dr:
   q=f.driver;vars=[]
   for v in q.variables:
    tt=[]
    for t in v.targets:
     id=t.id;row={'id_type':t.id_type,'id_name':id.name if id else None,'data_path':t.data_path}
     if id:
      row['target_original_value']=get(lambda:float(id.path_resolve(t.data_path)))
      row['target_evaluated_value']=get(lambda:float(id.evaluated_get(d).path_resolve(t.data_path)))
     tt.append(row)
    vars.append({'name':v.name,'type':v.type,'targets':tt})
   out['driver_info'].append({'fcurve_valid':bool(f.is_valid),'driver_valid':bool(q.is_valid),'driver_type':q.type,'expression':q.expression,'fcurve_evaluate_value_not_driver_guarantee':get(lambda:float(f.evaluate(frame))),'variables':vars})
  return out
 for frame in (1,82,506,615):
  s.frame_set(frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();d.update();e=wood.evaluated_get(d)
  age=float(s['Growth age']);actual_age=float(s.evaluated_get(d)['Growth age'])
  curves=s.animation_data.action.fcurves;f0=next(x for x in curves if x.data_path=='["Growth age"]')
  rec={'frame':frame,'scene_original_growth_age':age,'scene_evaluated_growth_age':actual_age,'actual_scene_fcurve_evaluated_value':float(f0.evaluate(frame)),'autoexec_fail':get(lambda:bool(bpy.app.autoexec_fail)),'autoexec_fail_message':get(lambda:str(bpy.app.autoexec_fail_message)),'material_roles':[]}
  for i in (0,1):
   mat=wood.data.materials[i];mat_e=mat.evaluated_get(d);meshmat=e.data.materials[i]
   rec['material_roles'].append({'role':i,'original_material':nt_record(mat.node_tree,d,frame),'evaluated_material':nt_record(mat_e.node_tree,d,frame),'evaluated_mesh_material':nt_record(meshmat.node_tree,d,frame),'direct_evaluated_node_tree':get(lambda:nt_record(mat.node_tree.evaluated_get(d),d,frame)),'original_material_is_evaluated':bool(mat.is_evaluated),'material_evaluated_is_evaluated':bool(mat_e.is_evaluated)})
  # Actual evaluated geometry modifier input is independently observed, not
  # assumed to track scene by inspecting shader sockets.
  mod=wood.modifiers[0];iface=next(x for x in mod.node_group.interface.items_tree if x.name=='Growth age')
  rec['wood_gn_age_socket_identifier']=iface.identifier;rec['wood_gn_original_age_input']=get(lambda:float(mod[iface.identifier]));rec['wood_gn_evaluated_age_input']=get(lambda:float(e.modifiers[0][iface.identifier]));rows.append(rec)
 need(sha(a.master)==MASTER[a.candidate],'native diagnostic source unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.actual-shader-age-driver-readonly-diagnostic','candidate':a.candidate,'native_master_sha256':MASTER[a.candidate],'source_unchanged':True,'frames':rows,'scope':'Actual observed original/evaluated material and shader age driver values and scene/GN inputs. Diagnostic only; no stock acceptance or optic.'},sort_keys=True,indent=2)+'\n')
 print(json.dumps({'candidate':a.candidate,'frames':[{'frame':r['frame'],'scene':r['scene_original_growth_age'],'original_shader_age':[x['original_material'].get('age_socket_value')for x in r['material_roles']],'evaluated_shader_age':[x['evaluated_material'].get('age_socket_value')for x in r['material_roles']],'gn_evaluated':r['wood_gn_evaluated_age_input']}for r in rows]},sort_keys=True),flush=True)
if __name__=='__main__':main()
