"""Render an unchanged A Flower Opens tree from the same moving lens as the continuation.
Open Winter Wood with -- <A Flower Opens studio> <output directory> <width> <height> <samples> <terminal|scar|axil|seam|cup|side|heart|whorl> <frames...>
No camera or lighting change is written back to either file. Readback records only camera settings and file digests.
"""
import bpy,sys,hashlib,json,runpy
from pathlib import Path
from mathutils import Matrix
parent,dest,width,height,samples,*frames=sys.argv[sys.argv.index('--')+1:]
source=Path(bpy.data.filepath).resolve();old=Path(parent).resolve();out=Path(dest).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert source!=old and sha(old)==bpy.context.scene['previous_hash']
assert sha(old)=='27a61105d71e2bead3035d611fe31ab5720b758c534f477b4db22efd50048d2d'
record=dict(sha256={p.name:sha(p)for p in (source,old)},measurements=[],size=[int(width),int(height)],samples=int(samples))
kind=frames.pop(0)
name={'terminal':'Yoshino | winter terminal','scar':'Yoshino | where a leaf was','axil':'Yoshino | axillary growth','seam':'Yoshino | a year boundary','cup':'Yoshino | one cup','side':'Yoshino | from below','heart':'Yoshino | anthers','whorl':'Yoshino | crossing','first':'Yoshino | the first cut','lower':'Yoshino | a low branch','larger':'Yoshino | a larger shoulder'}[kind]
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
(out/(kind+'-lens.json')).write_text(json.dumps(record,indent=2))
