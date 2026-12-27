"""Actual raw early f65 held at constant large juvenile separation.
Use each real branch's own advancing developmental front to smoothly move
from small birth collar to the directly observed clear developed spacing.
No adult/root geometry or source graph change. Ordinary source."""
import argparse,ast,hashlib,json,shutil,re
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old="""   live=max(.10,min(1.,2.3*(.78*dp+.22*dc)))"""
new="""   # Actual longitudinal branch development, not a scene-wide age
   # threshold, controls physical safe collar separation at emergence.
   front=fronts[i] if i in fronts else length_fraction(a,frame)
   progress=smooth((front-.18)/.57)
   live=max(.10,min(1.,(1+1.3*progress)*(.78*dp+.22*dc)))"""
assert old in s;s=s.replace(old,new,1)
old="""      factor=max(.68,branch_collar_factor(child)*1.40)"""
new="""      cf=fronts[child] if child in fronts else length_fraction(c,frame)
      opening_floor=.24+.44*smooth((cf-.18)/.57)
      factor=max(opening_floor,branch_collar_factor(child)*1.40)"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('Fresh V268R3j3 soft true upper leaf posture','Fresh '+a.revision+' individual developmental branch collar spacing, soft true upper leaf posture');s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual branch-specific age front spacing. Constant developed source scout clear but earlier source held; this gradual transition requires full actual source face audit. No native/optics.'),indent=2,sort_keys=True)+'\n')
