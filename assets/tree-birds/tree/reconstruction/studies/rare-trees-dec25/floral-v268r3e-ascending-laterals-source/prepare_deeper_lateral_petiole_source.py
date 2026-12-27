"""Local source correction from actual raw-triangle hold, no old donor edits.
New ascending lateral donor petiole pivots slightly deeper in small branch
wood, capped at 1.35mm or 55% of ring radius. Scope source only."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--negative-proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
n=json.loads(a.negative_proof.read_text());assert n['species']=='rhododendron-arboreum' and any(x['new_lateral'] for x in n['raw_triangle_holds'])
a.output.mkdir(exist_ok=False)
for name in m['prepared_source_sha256']:shutil.copyfile(a.previous/name,a.output/name)
f=a.output/'plant_graph.py';s=f.read_text();old='''    inset=max(0.,r-min(.00065,r*.35))'''
new='''    # Original mature/upper petiole seating remains exact. The actual
    # new lateral raw triangle at f305 showed a shallow exterior pivot
    # despite its interpolated complete ring fit. Permit a slightly deeper
    # tissue insertion only for these ten newly authored leaflet owners.
    depth=min(.00135,r*.55) if s.get('ascending_lateral') else min(.00065,r*.35)
    inset=max(0.,r-depth)'''
assert s.count(old)==1;s=s.replace(old,new);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3e1 exposed-ring','V268R3e2 deeper new petiole source, exposed-ring').replace('Young-V268R3e1.blend','Young-V268R3e2.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),actual_negative_raw_triangle_proof_sha256=sha(a.negative_proof),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={name:sha(a.output/name)for name in m['prepared_source_sha256']},scope='Only new laterals petiole seat depth changed. Source-only; direct raw triangle audit required.'),indent=2,sort_keys=True)+'\n')
