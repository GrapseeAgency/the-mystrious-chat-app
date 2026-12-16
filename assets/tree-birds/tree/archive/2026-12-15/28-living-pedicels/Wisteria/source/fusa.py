"""Continue the exact sealed Musubi editable; no app assets are authored."""
import bpy,json,hashlib,os
from pathlib import Path
D=bpy.data;s=bpy.context.scene;root=Path(__file__).resolve().parent
target=Path(os.environ['TARGET']);src=Path(D.filepath)
expected='bbcf1b26f9d49a11f4a0aeac9ba9fb5b95ae613bf4a44c7b26ae806c8f3be0c6'
with src.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
assert s.name.startswith('Musubi •') and not target.exists()
tree=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
roster=set(tree.all_objects)
plan=json.loads((root/'pedicel-plan.json').read_text());assert plan['parent_sha256']==expected
code=(root/'round-stems.py').read_text()
exec(compile(code,'round-stems.py','exec'),globals())
print('AUTHORING STEM GROUPS',len(plan['chosen']),flush=True)
design=groups(s)
for d in plan['chosen']:
    ob=D.objects[d['name']];assert ob in roster and ob.parent is not None and ob.parent.name==d['axis']
    apply_stem(ob,d,design)
s.name='Fusa • Japanese wisteria'
review=next(q for q in D.scenes if q.name.startswith('Hibiki |'))
assert all(q.scene==s for q in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Fusa · exact parent SHA256']=expected
s['Fusa · pedicels fitted']=len(plan['chosen'])
s['Fusa · scope']='Rounded only the old flower stalks between their exact existing cluster and calyx contacts.'
D.texts.new('00 · Fusa | The little stalk between').write("""The exact trained Musubi vine and its linked native calendar.
The previous crown, leaves, pods, woody seats and fitted flower bases remain.
Selected little flower stalks gain a smoothly tapered curved transition between their original
four-point root and calyx rings. The petals, actor poses and flowering
clocks are not replaced. Disable the Fusa Geometry Nodes modifier to
see the original editable cage. Camera 84 follows this detail through
the earlier and later bloom on the same older branch.
""")
for v in ('fusa.py','round-stems.py'):D.texts.new('Fusa • '+v).write((root/v).read_text())
assert s.frame_current==726
s.render.filepath='//renders/Fusa-'
print('SAVING NATIVE',len(plan['chosen']),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('SAVED',target.stat().st_size,len(plan['chosen']),flush=True)
