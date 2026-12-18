"""Write a standalone additive Magnolia native source only after exact pilot and approved visual gates."""
from pathlib import Path
import bpy,sys,hashlib,json,shutil
P=Path(sys.argv[-1]);BASE='650f209fdd3ebd73130647545c008f5fb8559c7f6b7895856ce880e32d6cee3f'
BASE_G='f2f81faea8b959cba54d63a1c2e81107a5a75a88'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==BASE
gate=P/'visual-approval.json';A=json.loads(gate.read_text());assert A['accepted']
O=P/'optics-pilot.json'; assert sha(O)==A['optics_pilot_sha256']
for k,v in A['pilot_photo_hashes'].items():
 if (P/k).exists():assert sha(P/k)==v
V=json.loads((P/'equality-test.json').read_text());assert V['01:test'][0]['vegetative']==2 and V['01:test'][1]['vegetative']>40
M=P/'Magnolia-Two-Winter-Buds.blend'
assert not M.exists() and not (P/'authoring.json').exists() and shutil.disk_usage(P).free>950_000_000
Q=P/'pilot.py';R=P/'pilot-geometry.json';old=sha(R)
exec(compile(Q.read_bytes(),str(Q),'exec'),{'__file__':str(Q),'__name__':'__main__'});assert sha(R)==old
n=bpy.data.texts.new('Magnolia | Two Winter Buds')
n.write('Leaf buds keep the same original hinge and live ring on the growing tree but carry fine short down and a pointed upper casing. The original silver flower casings, growth seats, foliage, soil and tepal/seed history remain. This is a species sign, not measured field rate. Each of the six instancers uses a separate copy so the published parent remains directly recoverable.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.scene.frame_set(9564)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(M),compress=True,check_existing=False)
O=dict(master=sha(M),master_sha256=sha(M),master_bytes=M.stat().st_size,parent=BASE,parent_Git=BASE_G,parent_tag='tree-magnolia-42-when-the-cup-leaves-the-tree',
 author_script_sha256=sha(Q),geometry_receipt=old,visual_approval_sha256=sha(gate),pilot_identity_sha256=sha(P/'equality-test.json'),
 native_build=bpy.app.build_hash.decode(),native_version=bpy.app.version_string)
(P/'authoring.json').write_text(json.dumps(O,indent=2)+'\n')
