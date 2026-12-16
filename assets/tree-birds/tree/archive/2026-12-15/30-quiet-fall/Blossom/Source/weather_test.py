"""In-session native A/B: these pixels can differ only because of litter weathering."""
from pathlib import Path
import bpy,hashlib,json,sys
D=bpy.data;S=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True)
name=Path(D.filepath)
before=hashlib.sha256(name.read_bytes()).hexdigest()
S.frame_set(1538);S.camera=D.objects['Yoshino | settling on grass']
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.resolution_x=488;S.render.resolution_y=366;S.render.resolution_percentage=100
S.render.threads_mode='FIXED';S.render.threads=4;S.cycles.samples=6
S.render.use_stamp=False
rows={}
for k in ('simulated-maturity','no-settled-leaf-toning'):
 if k=='no-settled-leaf-toning':
  n=0
  for m in D.materials:
   if not m.node_tree:continue
   for node in m.node_tree.nodes:
    if node.label!='Dry ochre in the grass, not a change to the canopy':continue
    inp=node.inputs[0];link=inp.links[0];m.node_tree.links.remove(link);inp.default_value=0.;n+=1
  assert n==20,n
 f=out/(k+'.png');S.render.filepath=str(f)
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 rows[k]=hashlib.sha256(f.read_bytes()).hexdigest()
assert before==hashlib.sha256(name.read_bytes()).hexdigest()
(out/'registered.json').write_text(json.dumps(dict(frame=1538,editable=name.name,source_sha256=before,iso_pixel_sha256=rows,
   difference='Only the settled-leaf-only weathering factor is temporarily disconnected in the second in-memory exposure. Scene positions, camera, lights and sampling are unchanged. Neither state is saved.'),indent=2))
