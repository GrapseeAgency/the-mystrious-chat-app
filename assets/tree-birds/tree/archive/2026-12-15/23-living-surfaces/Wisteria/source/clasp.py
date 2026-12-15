"""Continue the exact editable published Japanese wisteria; no reconstruction."""
from pathlib import Path
from mathutils import Matrix,Vector as V,Quaternion,Euler
import bpy,os,hashlib
D=bpy.data;s=bpy.context.scene
SRC='bd7b08f4c2648afdd4a71cb6226a8d8e893d3162859243cbcb4b5511216d4c09'
TARGET=Path(os.environ['TARGET']).resolve()
assert not TARGET.exists() and s.name.startswith('Grain')
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==SRC
root=Path(__file__).resolve().parent
files=['clasp.py','lamina.py','trim.py','shell_clearance.py','recoil.py','inspection_lens.py']
for n in files[1:]:exec(compile((root/n).read_text(),n,'exec'),globals())
# Reuse original world curve reader from the editable itself.
exec(D.texts['Grain • matrix.py'].as_string(),globals())
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
for name in ('Kioku','Fuyume'):cane_layer(D.materials[name+' • sap through silvered grain'],name=='Fuyume')
print('REFINED WOOD',flush=True)
print('REFINED LAMINA',[(k,i)for k,(_,i)in leaf_candidates(plant).items()],flush=True)
print('RELEASE PATHS',recoil_motion(s,plant),flush=True)
if os.environ.get('CLASP_LENS','1')=='1': inspect_leaf(plant,s)
s.name='Clasp • Japanese wisteria'
s['Previous archive']='22-native-continuity/Wisteria/Wisteria-Grain.blend'
s['Previous commit']='16368b9f502a13efe02846356c69d614e1578f05'
s['Previous exact SHA256']=SRC
D.texts.new('00 · Clasp | Between the valves').write("""Clasp | Japanese wisteria
The same six trained arms and the complete 1,092-frame calendar continue.
Grain's original branch, bud, leaf and flower control surfaces still move
on their own keys. The Clasp leaf modifier rounds only free blade tissue
on 566 previously unsmoothed leaf objects, retaining stalk and midrib.
The new shader stage follows the developing cane and its local pith.
Through camera 77 at 946–949, the flat seeds ride their pod's opening
lining before casting; camera 78 follows the lowest seed. The other
whole-plant cameras remain 20, 21 and 22. Camera 81 returns to one
compound leaf through late summer and gold. Flights are authored, not
a live physics solver. No add-ons or external libraries.
""")
for n in files:D.texts.new('Clasp • '+n).write((root/n).read_text())
s.frame_set(726);s.render.filepath='//renders/Clasp-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
print('Saved',TARGET.stat().st_size,flush=True)
