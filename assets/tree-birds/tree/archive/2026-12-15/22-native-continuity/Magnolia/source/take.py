"""Render selected storyboard chapters (or 'phone') with native Cycles CPU."""
from pathlib import Path
import sys,bpy,json,runpy,hashlib
d=Path(__file__).resolve().parents[1]
sets=json.loads((d/'storyboard.json').read_text())
which=sys.argv[sys.argv.index('--')+1:]
proof=json.loads((d/'first-year-control.json').read_text())
assert proof['editable_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
r=d/'renders'
shots=[]
for key in which:
 if key.startswith('phone'):
  for f in {'phone1':[989,1070,1326], 'phone2':[3516,9617],'phone3':[9721,9826,9904]}[key]:
   shots.append(('04','Seedbed',f,752,1482,str(f)+'-Trained',5))
 else:
  for q in sets[key]:
   shots.append(('01',q['camera'],q['at'],q['width'],q['width'],q['name'],q['samples']))
for samples in sorted(set(q[-1]for q in shots)):
 shotlist=[':'.join(map(str,q[:-1]))for q in shots if q[-1]==samples and not (r/(q[-2]+'.png')).exists()]
 if shotlist:
  sys.argv=sys.argv[:sys.argv.index('--')]+['--',str(r),str(samples)]+shotlist
  runpy.run_path(str(d/'source'/'render.py'),run_name='__main__')
