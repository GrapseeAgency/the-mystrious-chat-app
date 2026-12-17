"""Save only the verified, isolated one-seed rig on the exact published Magnolia."""
from pathlib import Path
import bpy,sys,json,hashlib,shutil
W=Path(sys.argv[-1])
master=W/'Magnolia-A-Red-Seed-on-a-Thread.blend'
assert not master.exists() and shutil.disk_usage(W).free>850_000_000
for tag in ('01','04'):
 p=W/f'{tag}-seed-protected-readback.json'
 evidence=json.loads(p.read_text())
 assert any(a['one_seed_vertices']==81 for row in evidence for a in row['samples'].values())
visual=json.loads((W/'seed-visual-gate.json').read_text());assert visual['accepted'] is True
def h(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
author=W/'seed-pilot-protected.py'
pup=W/'seed-pilot-protected-geometry.json'
verified=h(pup)
exec(compile(author.read_text(),str(author),'exec'),{'__file__':str(author),'__name__':'__main__'})
assert verified==h(pup)
bl=bpy.data.texts.new('Magnolia | A red seed on a thread')
bl.write('One existing red seed on each authored ripe cone eases out of its original slit on a fine attached strand. Other seed surfaces, the old opening morph, the old sparse site clock, the whole fruit movement and its earned ground pose all remain. This is a tiny retained phase of the original seed, not a dispersal or germination simulator. Restore the three original donor outputs by disabling their separate seed-thread modifiers. Original historical scenes stay sealed.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.scene.frame_set(9539)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,check_existing=False)
(W/'seed-authoring.json').write_text(json.dumps(dict(source_commit='fadde8e7721ccdb5539ad62667614dfafbe3fe0c',source_tag='tree-magnolia-40-each-branch-keeps-its-years',source_sha256='4cd5ea7799fe8c13be9d73dad83ba3d7aea2a513acca784f4f3ec80b661f06ad',master_sha256=h(master),master_bytes=master.stat().st_size,blender=bpy.app.version_string,protected_rig=h(author),prior_ground_controls=h(W/'prior-ground-sample.json'),geometry_readback=verified,planting_pilot_checks={v:h(W/f'{v}-seed-protected-readback.json')for v in ('01','04')},visual_gate=h(W/'seed-visual-gate.json')),indent=2,ensure_ascii=False)+'\n')
