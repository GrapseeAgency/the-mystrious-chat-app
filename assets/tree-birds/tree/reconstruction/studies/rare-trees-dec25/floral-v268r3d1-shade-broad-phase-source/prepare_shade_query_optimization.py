"""Exact broad-phase root corridor boolean queries. Preserve all real blade/
root/source positions and author caps. Ordinary source only."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'surface_floor.py';s=f.read_text()
s=s.replace('def shade_blade_rows(cfg,axes,grade,rho):','''def root_corridor_clear(x,y,cylinders,margin):
 # A point farther than the expanded projected capsule AABB cannot violate
 # the margin. For potential contacts use the same point-segment projection
 # and hypot as original exact distance. No change to accepted candidate.
 for (px,py),(qx,qy),r in cylinders:
  bound=r+margin
  if x<min(px,qx)-bound or x>max(px,qx)+bound or y<min(py,qy)-bound or y>max(py,qy)+bound:continue
  dx,dy=qx-px,qy-py;den=dx*dx+dy*dy
  t=max(0.,min(1.,((x-px)*dx+(y-py)*dy)/max(1e-12,den)))
  if math.hypot(x-px-t*dx,y-py-t*dy)-r<margin:return False
 return True

def shade_blade_rows(cfg,axes,grade,rho):''',1)
s=s.replace('if root_corridor_distance(x,y,cylinders)<b*.11:continue','if not root_corridor_clear(x,y,cylinders,b*.11):continue',1).replace('if min(root_corridor_distance(v[0],v[1],cylinders) for v in pp)<.002:continue','if not all(root_corridor_clear(v[0],v[1],cylinders,.002) for v in pp):continue',1)
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3d woodland','V268R3d1 exact shade query, woodland').replace('Young-V268R3d.blend','Young-V268R3d1.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n) for n in m['prepared_source_sha256']},scope='Source-only exact acceleration of root capsule threshold query. Original geometry unchanged if independent equality audit passes.'),indent=2,sort_keys=True)+'\n')
