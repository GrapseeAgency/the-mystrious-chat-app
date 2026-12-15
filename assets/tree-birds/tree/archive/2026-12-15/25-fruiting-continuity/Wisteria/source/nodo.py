"""Continue the exact Hibiki editable, including its native linked calendar."""
import bpy,os,hashlib
from pathlib import Path
D=bpy.data;s=bpy.context.scene
expected='73b523db7446843929f5d027df9a4362681004899a0131e3ae9dfff839672c1b'
dest=Path(os.environ['TARGET']).resolve()
assert s.name.startswith('Hibiki •') and not dest.exists()
with Path(D.filepath).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
home=Path(__file__).resolve().parent
files=['nodo.py','shell_clearance.py','kernels.py','marks.py']
for n in files[1:]:exec(compile((home/n).read_text(),n,'exec'),globals())
exec(D.texts['Grain • matrix.py'].as_string(),globals())
fit=fit_kernels(s)
assert fit["fitted"]==fit["available"]==204
scar_lenses(s,retain_stalks(s))
s.name='Nodo • Japanese wisteria'
review=next(o for o in D.scenes if o.name.startswith('Hibiki |'))
assert all(p.scene==s for p in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Nodo · prior SHA256']=expected
s['Nodo · prior publication']='74bc5f5fab435c88480c44bfe48b255caff90a27'
s['Nodo · scope']='Seed thickness, seed fill and old fruit attachment scars. Original vine and calendars retained.'
D.texts.new('00 · Nodo | The old fruit seat').write("""Nodo | The old fruit seat
The existing Hibiki plant, native 1,092 frames and linked review remain.
The pods retain the exact old axes. Inside each valve, the seed now fills
on a short individual clock and has a flatter fitted profile. The seed
does not enlarge again when free; its orientation and contact heights
account for the same new profile. Native curves and not physics.
The dry shell eventually leaves its original stalk. An old end remains
seated on the same supporting branch and develops a shallow corked rim.
Select camera 82 to see the adjacent bark and woody collar and camera
83 to look in close, around 968–1086. Lenses 76, 77, 78 and 79 still
follow the same pod, shell opening, seed flight and floor contact.
The new scar is not a seedling, clone, model of a disease, or new wood.
""")
for n in files:D.texts.new('Nodo • '+n).write((home/n).read_text())
s.frame_set(726);s.render.filepath='//renders/Nodo-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
import json
Path(os.environ.get('FIT_RECORD','fit-authoring.json')).write_text(json.dumps(fit,indent=2,ensure_ascii=False))
print('SAVED',dest.stat().st_size,flush=True)
