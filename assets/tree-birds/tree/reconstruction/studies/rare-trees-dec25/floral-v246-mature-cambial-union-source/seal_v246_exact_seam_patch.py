"""Seal exact readable optimized source seam patch after actual-stock-bound
source quality proof, avoiding expensive DP in future native author.
No native/Blender launch, no opaque native binary or source mutation."""
import hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'floral-pair-engine-v2.3-root-ribs'))
from plant_graph import graph
from vascular_skin_final import Skin
from cambial_union_zipper_v246 import SkinV246,TARGETS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=D/'v246-mature-union-source-candidate-proof.json';assert sha(p)=='3809e018c02d151cdc3915529178abcc43451c1275a621153d359fccb9a9eecb'
prior=json.loads(p.read_text())
result=[]
for sr in prior['species']:
 slug=sr['species'];cfg,axes,sites=graph(slug);old=Skin(cfg,axes,slug);new=SkinV246(cfg,axes,slug)
 assert old.descriptors==new.descriptors and new.proof==sr['new_source_topology'] and old.proof==sr['old_source_topology'] and new.v246_seam_rows==sr['candidate_source_zipper_roster']
 # A face is serialized by original immutable metric vertex descriptor,
 # not any opaque native mesh or absolute machine path.
 patches={}
 for f in new.faces:
  ds=[new.descriptors[i]for i in f];ids={x[0]for x in ds}
  if len(ids)!=2:continue
  child=next((i for i in ids if i in new.enabled and new.holes[i][0]in ids),None)
  if child is not None:patches.setdefault(child,[]).append(ds)
 assert set(patches)==set(TARGETS[slug])
 result.append(dict(species=slug,source_old_topology=old.proof,source_optimized_topology=new.proof,source_target_seams=sorted(patches),exact_source_faces_by_target={str(i):fs for i,fs in sorted(patches.items())},source_original_same_descriptors=True))
 print('sealed source',slug,len(patches),flush=True)
out=D/'v246-exact-readable-seam-patches.json';assert not out.exists()
out.write_text(json.dumps(dict(scope='Exact source-only geometry patch of optimized oriented mature root/primary seam faces by original metric descriptor coordinates. No opaque Blender material. Reproduce the previously pure-proved same-coordinate candidate cheaply in future native author; no native run.',source_prior_actual_metric_candidate_proof_sha256=sha(p),source_optimizer_sha256=sha(D/'cambial_union_zipper_v246.py'),species=result),indent=1)+'\n')
print(out.name,out.stat().st_size,sha(out))
