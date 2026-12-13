"""Reopen the optional assembled portrait. Confirm both source hashes and render the profile camera."""
import bpy,sys,hashlib,json
from pathlib import Path
D=bpy.data;S=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True,parents=True)
src=Path(D.filepath)
before=hashlib.sha256(src.read_bytes()).hexdigest()
assert not D.libraries and S['field_members']==1527 and S.camera.name=='Profile | 390 × 844'
assert S['grass_source_sha256']=='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
labels=[o for o in D.objects if o.name.startswith('Label |')]
assert len(labels)>=15 and all(x.type=='MESH' for x in labels)
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(780,1688,50)
data={'native':src.name,'sha256':before,'tree_sha256':S['study_scene_source_sha256'],'verge_sha256':S['grass_source_sha256'],'external_libraries':len(D.libraries),'labels':len(labels),'span':[S.frame_start,S.frame_end],'size':[390,844],'external_font_paths':[f.name for f in D.fonts if f.filepath and f.filepath!='<builtin>'and not f.packed_file],'external_images':[x.name for x in D.images if x.filepath and not x.packed_file]}
print('EDITOR CHECK',data,flush=True)
assert not data['external_font_paths']and not data['external_images']
for f in (580,440,514,111,625,681):
 S.frame_set(f);S.render.filepath=str(out/f'Frame-{f:03d}.png');bpy.ops.render.render(write_still=True)
(out/'Profile-readback.json').write_text(json.dumps(data,indent=2))
assert hashlib.sha256(src.read_bytes()).hexdigest()==before
