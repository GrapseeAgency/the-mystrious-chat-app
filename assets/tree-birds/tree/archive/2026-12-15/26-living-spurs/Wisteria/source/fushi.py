"""Continue the existing Nodo native vine, rounding the same old spur islands."""
from pathlib import Path
import os,hashlib,json
import bpy
D=bpy.data;s=bpy.context.scene
expected='41ad44ccc679e07ebb8103f3991e6566eac8794df982b0c8b61804b1c7fe5776'
root=Path(__file__).resolve().parent
dest=Path(os.environ['TARGET'])
assert not dest.exists() and s.name.startswith('Nodo •')
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
plan=Path(os.environ.get('NATIVE_PLAN',root/'seat-plan.json'));z=json.loads(plan.read_text())
assert z['old_master_sha256']==expected
exec(compile((root/'surface.py').read_text(),'surface.py','exec'),globals())
stage=get_surface_group(weathered_surface())
record={}
for name,q in z['selection'].items():
    o=D.objects[name];donor=D.objects[q['original_support']]
    assert o.data.users==1 and not o.modifiers and donor.parent==o.parent
    assert not o.data.shape_keys
    item=refine(o,q['pattern'],q['push_local_metres'],q['heel_radius_ratio'],q['witness'],stage)
    o['Fushi · original support']=donor.name
    record[name]=item
s.name='Fushi • Japanese wisteria'
review=next(o for o in D.scenes if o.name.startswith('Hibiki |'))
assert all(p.scene==s for p in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Fushi · prior SHA256']=expected
s['Fushi · previous publication']='3af1ef161bfc4861d2c0b581a1e665914477d507'
s['Fushi · edited wood islands']=len(record)
s['Fushi · scope']='Round and seat the native old twig surfaces; keep the living buds and original seasonal rhythm.'
D.texts.new('00 · Fushi | Wood to the bud').write("""The same Nodo trained Japanese wisteria. The native branches and shapes,
all seed actions and the original calendar remain. A native node modifier
works only on selected old wood, leaving the separate bud islands at their
exact original coordinates and animation. A slightly tucked heel and
uneven bark help keep leafless close views from reading like a squared rod.
The flower stalk and old dried fruit scar remain separate at the old site.
The animated Scene strips still all point to this one editable plant.
""")
for v in ('fushi.py','surface.py'):D.texts.new('Fushi • '+v).write((root/v).read_text())
s.frame_set(726);s.render.filepath='//renders/Fushi-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
Path(os.environ.get('AUTHOR_RECORD','fushi-author.json')).write_text(json.dumps(record,indent=2,ensure_ascii=False))
print('SAVED',dest.stat().st_size,len(record),record.get('Whip · arm2.side2.shoot1'),flush=True)
