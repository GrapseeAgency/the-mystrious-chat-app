"""Correct the actually observed young f115 premature floral-bud leakage.
Preserve plant/organ geometry and all actor IDs, clock flower anthesis,
flower/fruit season, original stem and source. Ordinary source only."""
import argparse,ast,json,hashlib,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'animation_plan.py';s=f.read_text()
old=""" bud=[(1,.00001),(b+27,.00001),(first_start-25,.20),(first_start-8,.76),(first_start-2,1),(first_start+9,.55),(first_peak-5,.00001),(first_end+7,.00001),(585+shift,.08),(629+shift,.62),(return_start-3,1),(return_start+9,.52),(return_peak-5,.00001),(720,.00001)]"""
new=""" # The previous clock linked a tiny zero at b+27 all the way to the
 # first swollen bud at first_start-25. Smooth interpolation generated
 # prematurely visible tiny adult reproductive actors at juvenile f115.
 # A reproductive bud emerges only after its host has established, not
 # gradually across the entire juvenile timeline. Keep original swell,
 # opening, senescence and second bloom events exactly.
 onset=max(b+1,first_start-55)
 bud=[(1,.00001),(onset,.00001),(min(onset+10,first_start-26),.025),(first_start-25,.20),(first_start-8,.76),(first_start-2,1),(first_start+9,.55),(first_peak-5,.00001),(first_end+7,.00001),(565+shift,.00001),(585+shift,.08),(629+shift,.62),(return_start-3,1),(return_start+9,.52),(return_peak-5,.00001),(720,.00001)]"""
assert s.count(old)==1;s=s.replace(old,new);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3d1 exact shade query','V268R3d2 bounded reproductive bud formation, exact shade query').replace('Young-V268R3d1.blend','Young-V268R3d2.blend')
# Native source state receipt includes direct accepted zero young bud count.
old=''' if frame==180:assert sum(1 for f in pioneer_objects if f.scale.x>.45)>20'''
new=''' if frame<=180:assert all(o.hide_render for o in bud_objects),"premature visible reproductive bud at juvenile date"
 if frame==180:assert sum(1 for f in pioneer_objects if f.scale.x>.45)>20'''
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Source-only actual premature juvenile bud correction; no original branch, leaf, mature corolla or root geometry changed.'),indent=2,sort_keys=True)+'\n')
