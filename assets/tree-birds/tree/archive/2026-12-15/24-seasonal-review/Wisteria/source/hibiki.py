"""Keep the established Blended vine. Add native editable material controls
and a second, linked review calendar. Never author back into a release."""
import bpy,hashlib,os
from pathlib import Path
D=bpy.data;s=bpy.context.scene
src='c31d468afcd42dbfe55fc70ba56ba14fbe9a19e8fab102890eb8c56e60a2299a'
dest=Path(os.environ['TARGET']).resolve()
assert s.name.startswith('Clasp')and not dest.exists()
with Path(D.filepath).open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==src
root=Path(__file__).resolve().parent
files=['hibiki.py','rhythm.py','tissue.py']
for name in files[1:]:
 q=root/name; exec(compile(q.read_text(),name,'exec'),globals())
for prefix,kind in (('06 · ','leaf'),('06B · ','leaf'),('10 · ','petal'),('11 · ','petal'),('12 · ','petal'),('Kioku • sap through silvered grain','bark'),('Fuyume • sap through silvered grain','bark'),('Fuyume • tender cane aging into wood','bark')):
 m=next(x for x in D.materials if x.name.startswith(prefix))
 weather(m,kind);print('FINISH',m.name,kind,flush=True)
s.name='Hibiki • Japanese wisteria'
s['Hibiki · previous SHA256']=src
s['Hibiki · previous ref']='3b4da809796da1c7e155734aaeae08d10cba4a00'
s['Hibiki · old scene range']='1–1092 unchanged'
review=calendar(s)
s['Hibiki · review calendar']=review.name
D.texts.new('00 · Hibiki | Another year').write("""Hibiki | Japanese wisteria
The original 1,092-frame scene remains the editable plant. Nothing was
rebuilt or re-baked. Its cuticle, petals and wood now carry local varying
roughness derived from the plant's earlier material and tissue fields.
Camera 81 at 820 and 902 still studies the same leaflet.

Choose 'Hibiki | Cutting and three turns' from the scene picker to see the
optional review calendar in the Video Sequencer. Its three Scene strips
use the same editable plant and the fixed whole-vine lens. After the
cutting and first cycle, two match cuts return to the established adult
source. This is a repeatable seasonal review, not new years of biological
growth or an automatic time simulation. No render has been baked into this file.
Edit the original scene, or adjust the trim of the named review strips.
""")
for name in files:D.texts.new('Hibiki • '+name).write((root/name).read_text())
s.frame_set(726);s.render.filepath='//renders/Hibiki-'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('SAVED',dest.stat().st_size,review.frame_end,flush=True)
