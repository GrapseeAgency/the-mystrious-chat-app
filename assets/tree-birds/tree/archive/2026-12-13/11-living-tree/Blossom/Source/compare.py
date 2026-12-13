"""Render an unchanged Orchard Years tree from the same moving lens as the continuation.
Open Two Summers with -- <Orchard Years studio> <output directory> <width> <height> <samples> [fork] <frames...>
No camera or lighting change is written back to either file. Readback records only camera settings and file digests.
"""
import bpy,sys,hashlib,json,runpy
from pathlib import Path
from mathutils import Matrix
parent,dest,width,height,samples,*frames=sys.argv[sys.argv.index('--')+1:]
source=Path(bpy.data.filepath).resolve();old=Path(parent).resolve();out=Path(dest).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert source!=old and sha(old)==bpy.context.scene['previous_hash']
assert sha(old)=='71af2a4e01f629b84bb21af652ed8929c3a4ada924ad6caeb5ac00f91b63c99c'
record=dict(sha256={p.name:sha(p)for p in (source,old)},measurements=[],size=[int(width),int(height)],samples=int(samples))
kind='tip'
if frames[0]=='fork':kind=frames.pop(0)
name={'tip':'Yoshino | two summers','fork':'Yoshino | spur at the fork'}[kind]
for f in frames:
 scene=bpy.context.scene;scene.frame_set(int(f));bpy.context.view_layer.update()
 lens=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
 optics=lens.data;dof=optics.dof
 record['measurements'].append(dict(frame=int(f),matrix=[list(x)for x in lens.matrix_world],optics={k:getattr(optics,k)for k in ['lens','sensor_fit','sensor_width','sensor_height','clip_start','clip_end','shift_x','shift_y']},dof={k:getattr(dof,k)for k in ['use_dof','focus_distance','aperture_fstop','aperture_blades','aperture_ratio','aperture_rotation']}))
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert name not in bpy.data.objects
temp=bpy.data.objects.new(name,bpy.data.cameras.new(name));bpy.context.scene.collection.objects.link(temp)
script=str(Path(__file__).with_name('expose.py'))
for row in record['measurements']:
 temp.matrix_world=Matrix(row['matrix'])
 for k,x in row['optics'].items():setattr(temp.data,k,x)
 for k,x in row['dof'].items():setattr(temp.data.dof,k,x)
 bpy.context.scene.frame_set(row['frame']);bpy.context.view_layer.update()
 row['matrix_max_abs_delta']=max(abs(a-b)for x,y in zip(row['matrix'],temp.matrix_world)for a,b in zip(x,y))
 assert row['matrix_max_abs_delta']<1.e-6
 sys.argv=[script,'--',str(out),kind,width,height,samples,str(row['frame'])]
 runpy.run_path(script,run_name='__main__')
assert all(record['sha256'][p.name]==sha(p)for p in (source,old))
(out/('Lens.json'if kind=='tip'else'Fork-lens.json')).write_text(json.dumps(record,indent=2))
