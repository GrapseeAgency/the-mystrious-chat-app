"""Combine exact optimized groundcover + corrected juvenile bud clock and
raw triangle-checked added Rhodo narrow laterals. Cam two old stem seats
near known collar unions reoriented away, with all graph IDs/clock retained.
Ordinary source only. Both species actual raw-triangle re-audit required."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'clock','clock-manifest','branch','branch-manifest','cam-negative-proof','output','manifest':p.add_argument('--'+n,required=True,type=Path)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cm=json.loads(a.clock_manifest.read_text());bm=json.loads(a.branch_manifest.read_text());assert all(sha(a.clock/n)==h for n,h in cm['prepared_source_sha256'].items()) and all(sha(a.branch/n)==h for n,h in bm['prepared_source_sha256'].items())
neg=json.loads(a.cam_negative_proof.read_text());assert neg['species']=='camellia-japonica' and {x['site']for x in neg['raw_triangle_holds']}=={3761,3765}
a.output.mkdir(exist_ok=False)
for n in cm['prepared_source_sha256']:shutil.copyfile(a.clock/n,a.output/n)
f=a.output/'plant_graph.py';s=(a.branch/'plant_graph.py').read_text();old="""   phi=(k*2.399963229728653+.16*math.sin(k*3.13+cfg['seed']))%TAU
   drop="""
new="""   phi=(k*2.399963229728653+.16*math.sin(k*3.13+cfg['seed']))%TAU
   # Actual old Cam collar raw triangle audit held two trunk petiole
   # seats. Keep exact original axial station, sequence, graph ID and
   # lifetime; alter only individual leaf phyllotaxis angle to the
   # unobstructed cambial side, clear of the real adjacent branch ridge.
   if not rho and host.id==0:
    phi=(phi+({10:-.72,14:1.10}.get(k,0.)))%TAU
   drop="""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3d2 bounded reproductive bud formation','V268R3f clear early lateral anatomies and bounded reproductive bud formation').replace('Young-V268R3d2.blend','Young-V268R3f.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(clock_manifest_sha256=sha(a.clock_manifest),branch_manifest_sha256=sha(a.branch_manifest),actual_cam_negative_proof_sha256=sha(a.cam_negative_proof),prepared_source_sha256={n:sha(a.output/n)for n in cm['prepared_source_sha256']},scope='Exact two independent source improvements combined; Cam two old individual leaf azimuths corrected from actual raw face hold; no prior graph IDs/dates removed. Native and raw candidate audit pending.'),indent=2,sort_keys=True)+'\n')
