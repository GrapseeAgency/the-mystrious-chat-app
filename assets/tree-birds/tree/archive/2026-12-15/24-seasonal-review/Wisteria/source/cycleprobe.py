import bpy, json, os, numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
stage=next(c for c in D.collections if c.name.startswith('02  /  Photography'))
print('Version',bpy.app.version_string)
print('render source',s.render.engine,s.render.fps,s.render.fps_base,s.frame_start,s.frame_end,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)
print('cam',s.camera.name)
# Render geometry weighted by known repeated controls. The camera screen
# mask uses original mesh bounds; this is not a pixel occlusion check.
def plate(f):
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 stats={}
 for col,idx in (('03','leaves'),('04','racemes'),('05','flowers'),('09','cane'),('10','lianas'),('06','pods')):
  c=next(k for k in plant.children if k.name.startswith(col+' '))
  active=[o for o in c.all_objects if not o.hide_render]
  scales={o.name:sum(o.scale)/3. for o in active}
  stats[idx]=dict(visible=len(active),low=int(sum(q>.3 for q in scales.values())),full=int(sum(q>.77 for q in scales.values())),tot=sum(scales.values()))
  if col in ('03','05'):
   stats[idx]['positions']={o.name:tuple(np.round(o.evaluated_get(dg).matrix_world.translation,5))for k,o in enumerate(sorted(active,key=lambda p:p.name)) if k%18==0}
 return stats
frames=[610,620,625,633,646,655,666,678,684,690,696,701,706,712,717,722,728,734,741,755,825,883,925,958,970,978,988,1000,1011,1022,1033,1044,1054,1059,1064,1069,1074,1079,1084,1089,1092]
d={}
for f in frames:
 d[f]=plate(f)
 print(f,[(k,v['visible'],round(v['tot'],3),v['full'])for k,v in d[f].items()],flush=True)
seq=D.scenes.new('Probe')
e=seq.sequence_editor_create()
print('VSE',e.bl_rna.properties.keys(),flush=True)
new=e.sequences.new_scene('A test',s,1,1)
print('STRIP',new.bl_rna.properties.keys())
print('base',new.frame_start,new.frame_final_start,new.frame_final_end,new.scene_input)
Path(os.environ.get('PROBE','cycleprobe.json')).write_text(json.dumps(d))
