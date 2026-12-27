"""Correct actual root-ring probe high crest after proximal collar arc
compaction. Keep young root collars low and naturally seated along bole,
mature original geometry exact from f263. Ordinary source only."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest','negative-root-probe':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
neg=json.loads(a.negative_root_probe.read_text());f115=next(x for x in neg if x['frame']==115);assert max(r['max_raise_m']for r in f115['root'])>f115['live_basal_bole_radius_m']*2
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text();old="""     lowering=release*outward*max(0.,exposed+.0018)
     # Future"""
new="""     lowering=release*outward*max(0.,exposed+.0018)
     # Real low root-collar crest should be comparable to the current
     # young bole, not the much taller adult source root anchor. Apply an
     # age-specific crest envelope to the complete physical ring after
     # longitudinal contraction, preserving its cross-sectional shape.
     relative=radial/max(.001,basal)
     crest=basal*.92*(1-smooth((relative-1.1)/2.4))
     lowering=max(lowering,release*max(0.,exposed-crest))
     # Future"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3g age-sized juvenile root collars','V268R3g1 low-crest age-sized juvenile root collars').replace('Young-V268R3g.blend','Young-V268R3g1.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),negative_root_probe_sha256=sha(a.negative_root_probe),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Source-only age-sized first ring and low collar crest. No native/optical approval.'),indent=2,sort_keys=True)+'\n')
