"""Exact readable proved shape-optimized V246 seam topology, no native run.
Same existing original rooted graph and metric shape/rings/IDs. Uses only
the proved new mixed-face descriptor patches, not costly optimizer in the
bounded native author. Independently verify allowed original perimeter
identities and exact whole closed topology, no added points."""
import hashlib,json
from pathlib import Path
from vascular_skin_final import Skin
P=Path(__file__).with_name('v246-exact-readable-seam-patches.json')
SHA='b175f184839ba314b5d04cb9ada9340ddd740e7518064a48752289208f85c7a5'
def need(v,m):
 if not v:raise RuntimeError(m)
class SealedSkinV246(Skin):
 def __init__(self,cfg,axes,slug):
  need(hashlib.sha256(P.read_bytes()).hexdigest()==SHA,'exact source seam patch mismatch')
  doc=json.loads(P.read_text());need(doc['source_prior_actual_metric_candidate_proof_sha256']=='3809e018c02d151cdc3915529178abcc43451c1275a621153d359fccb9a9eecb','exact actual metric source proof binding')
  self.sealed=next(v for v in doc['species']if v['species']==slug)
  self.v246_patches={int(i):faces for i,faces in self.sealed['exact_source_faces_by_target'].items()};need(sorted(self.v246_patches)==self.sealed['source_target_seams'],'exact target seams')
  self.v246_used=[]
  super().__init__(cfg,axes,slug)
  need(self.proof==self.sealed['source_optimized_topology']and sorted(self.v246_used)==sorted(self.v246_patches),'exact proven candidate topology differs')
 def stitch(self,i):
  if i not in self.v246_patches:return super().stitch(i)
  parent,h=self.holes[i];perim=self.hole_boundary(parent,h)+self.rings[i][0];allowed=set(perim)
  seen=set()
  for f in self.v246_patches[i]:
   need(len(f)in (3,4)and {d[0]for d in f}=={parent,i},'sealed expected actual mixed branch seam face')
   v=tuple(self.rings[aid][k][j]for aid,k,j in f)
   need(set(v)<=allowed and len(set(v))==len(v),'sealed original boundary points only')
   self.face(v,i);seen.update(v)
  need(seen==allowed,'sealed seam must retain every original boundary point');self.v246_used.append(i)
