"""Carry the exact published Fushi Japanese wisteria into a better spring close-up."""
from pathlib import Path
import bpy,hashlib,json,os
from mathutils import Matrix,Euler,Vector as V,Quaternion
D=bpy.data;s=bpy.context.scene
dest=Path(os.environ['TARGET']);base=Path(D.filepath)
parent='53346a2e9086add610a6493340f6eb020f14b1bbcaab4e668bbebd8ee18ace92'
assert s.name.startswith('Fushi •')and not dest.exists()
with base.open('rb')as p:assert hashlib.file_digest(p,'sha256').hexdigest()==parent
q=Path(__file__).resolve().parent
plan=json.loads((q/'collar-plan.json').read_text());assert plan['parent_sha256']==parent
exec(D.texts['Grain • matrix.py'].as_string(),globals())
exec(compile((q/'collar.py').read_text(),'collar.py','exec'),globals())
geo=group_for_collars(fresh_material())
rows={}
for name,r in plan['chosen'].items():
    o=D.objects[name];wood=D.objects[r['host']];assert o.parent==wood.parent
    rows[name]=nudge(o,r,geo)
assert HERO in rows
sight(s)
s.name='Musubi • Japanese wisteria'
review=next(p for p in D.scenes if p.name.startswith('Hibiki |'))
assert all(strip.scene==s for strip in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Musubi · prior SHA256']=parent
s['Musubi · prior main']='1dcacee75dd9a7fb67bf5aaa13dfaf9b77f7e6d2'
s['Musubi · seated racemes']=len(rows)
s['Musubi · scope']='The first fifteen native points of selected flower axes, their true older support, and a less abrupt tissue transition.'
D.texts.new('00 · Musubi | Where the flowers start').write("""The exact trained Fushi vine. The dry fruit mark remains on the older
wood. Separate living tissue leaves the same neighborhood to become the
hanging axis. The modifier only reshapes three small basal rings; all
other stalk sections, floral animation, leaves, fruit and woody actions
keep their original poses. The underlying original mesh is still there.
Lens 84 follows the site between early swelling and renewed bloom, and
the same existing lens 83 lets you compare the spring return in Fushi.
The linked review still uses this one authored scene, not other years.
""")
for v in ('musubi.py','collar.py'):D.texts.new('Musubi • '+v).write((q/v).read_text())
s.frame_set(726);s.render.filepath='//renders/Musubi-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
Path(os.environ['AUTHOR_RECORD']).write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print('SAVED',dest.stat().st_size,len(rows),rows[HERO],flush=True)
