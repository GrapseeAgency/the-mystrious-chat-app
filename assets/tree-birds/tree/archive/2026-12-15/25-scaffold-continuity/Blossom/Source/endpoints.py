"""Non-saving test of resolved terminal geometry on the original last three branch rings.
blender -b NEW.blend --disable-autoexec -t 3 --python-exit-code 7 -P endpoints.py -- OLD.blend Endpoints.json
"""
from pathlib import Path
import bpy,numpy as np,hashlib,json,sys
src=Path(bpy.data.filepath)
prev,out=[Path(k).resolve()for k in sys.argv[sys.argv.index('--')+1:]]
names=[f'B{i:02d}'for i in range(1,9)]
times=[1,127,337,442,547,652,862,1072,1282,1327,1382,1456,1522,1567,1623,1702]
label='Audit_only_distal_support_do_not_save'
def read():
 D=bpy.data;S=bpy.context.scene
 for n in names:
  o=D.objects[n];m=o.data
  keep=np.zeros(len(m.vertices),'f')
  keep[30:48]=1. # The last three complete old cage rings only.
  m.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',keep)
 rows={}
 for t in times:
  S.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  rows[t]={}
  for n in names:
   o=D.objects[n].evaluated_get(dg);m=o.data
   a=m.attributes[label];w=np.empty(len(a.data),'f');a.data.foreach_get('value',w)
   v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
   use=w>.9999
   assert int(use.sum())>30
   rows[t][n]=(use,v.reshape(-1,3)[use])
 return rows
new=read()
bpy.ops.wm.open_mainfile(filepath=str(prev),use_scripts=False,load_ui=False)
before=read()
rows=[]
for t,x in new.items():
 for n,(use,p) in x.items():
  b,q=before[t][n]
  assert np.array_equal(use,b),(t,n)
  err=np.linalg.norm(p-q,axis=1)*1000
  rv=dict(frame=t,branch=n,terminal_surface_positions=len(p),max_distance_mm=float(err.max(initial=0)))
  rows.append(rv)
  print('ENDPOINT',t,n,len(p),rv['max_distance_mm'],flush=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out.write_text(json.dumps(dict(source={src.name:H(src),prev.name:H(prev)},observations=rows,
    scope='A temporary control label marks the final three original raw cage rings. The evaluated point selection requires every contributor to come from those distal rings. The labels and geometric tests are never saved into the two Blender scenes.'),ensure_ascii=False,indent=2))
print('PASS',len(rows),'distal pose checks; max mm',max(rv['max_distance_mm']for rv in rows),flush=True)
