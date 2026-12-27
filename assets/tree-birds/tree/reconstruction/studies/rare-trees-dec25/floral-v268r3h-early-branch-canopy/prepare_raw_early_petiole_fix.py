"""Tighten only four newly authored early shoot leaf seats with actual
raw-triangle exterior pivot holds, not old graph/clock changes. Ordinary
source; preserve both negative reports, require direct raw face re-audit."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','rhodo-hold','cam-hold','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
r=json.loads(a.rhodo_hold.read_text());c=json.loads(a.cam_hold.read_text())
assert {x['site']for x in r['raw_triangle_holds']}=={4666,4674} and {x['site']for x in c['raw_triangle_holds']}=={3787,3788}
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old="""    depth=min(.00135,r*.55) if s.get('ascending_lateral') else min(.00065,r*.35)
    inset="""
new="""    depth=min(.00135,r*.55) if s.get('ascending_lateral') else min(.00065,r*.35)
    # Actual raw triangle witnesses on four newly authored early leaf
    # seats, both possible quad diagonals. Their petiole pins receive a
    # deeper local insertion, bounded by 2.85 mm and 80% of the actual
    # host section radius. Every other existing owner remains unchanged.
    seq=s.get('real_leaf_sequence')
    if s.get('early_ramification') and seq in ((36,44) if slug.startswith('rho') else (36,37)):
     depth=min(.00285,r*.80)
    inset="""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3h1 actual bounded root face grade','V268R3h2 actual early petiole seat correction, bounded root face grade').replace('Young-V268R3h1.blend','Young-V268R3h2.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),actual_negative_raw_triangle_audits={a.rhodo_hold.name:sha(a.rhodo_hold),a.cam_hold.name:sha(a.cam_hold)},previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Ordinary source-only, four actual new petiole owners deeper. H1 root constraints preserved; direct raw ray gate pending.'),indent=2,sort_keys=True)+'\n')
