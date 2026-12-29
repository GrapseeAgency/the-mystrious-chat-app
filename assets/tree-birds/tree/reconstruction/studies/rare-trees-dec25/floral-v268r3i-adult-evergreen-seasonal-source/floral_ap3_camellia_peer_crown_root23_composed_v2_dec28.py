"""Compose actual qualified latest peer-limited crown and true root2/3
local physical source. Preserve all 56 original actor arrays; no native
or artwork claim. All original non-root coordinates from latest crown.
New real root/parent geometry from independent qualified compact source."""
import numpy as np,hashlib,json
from pathlib import Path
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import expected,phash,fhash
from floral_ap3_camellia_root23_compact_aperture_dec28 import compose
from floral_ap3_camellia_root23_true_section_grade_dec28 import lower_sections
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def reconstruct(E,skin,raw,tracks,sites,M):
 from plant_graph import depth_fraction
 p=D/'floral-ap3-camellia-peer-limited-crown-composed-dec28-proof.json';assert sha(p)=='dd0a925d16fe0c430c43cf3beccc3632238e97b4498d64f40d2cc4eeb5f76f97'
 m=D/'floral-ap3-camellia-upper-leader-peer-limited-moved-organs-dec28-proof.json';assert sha(m)=='256cd5b6425fb00dcfa14f11c793347e8cd887b55b1a3a4c779ea471e179a59c';prior,old,actors,moves,cap=expected(E,skin,raw,tracks,sites,M,m);assert phash(old.points)==json.loads(p.read_text())['actual_raw_sha256'] and fhash(old.faces)==json.loads(p.read_text())['actual_faces_sha256']
 S,C,patch=compose(skin,115,skin.cfg['base_radius']*depth_fraction(skin.axes[0],115));base=phash(C.points);q=D/'floral-ap3-camellia-root23-true-section-grade-dec28-proof.json';assert sha(q)=='87c12975c3a5315a1294361b27e82e7e4f0bdcbd75f8d89d40b312559b35f0ee' and json.loads(q.read_text())['pass_local']
 P,meta=lower_sections(S,C.points,115);assert phash(P)==json.loads(q.read_text())['actual_raw_sha256']
 # Same exact original indices; use latest crown non-root world source.
 # Root2/3 actual Grade translation deliberately unchanged.
 oldP=np.asarray(old.points);newP=np.asarray(P);changed=[]
 for j,(i,k,c) in enumerate(skin.descriptors):
  if i in(2,3):continue
  if not np.array_equal(newP[j],oldP[j]):
   assert skin.axes[i].kind!='root';newP[j]=oldP[j];changed.append(j)
 C.points=[tuple(x)for x in newP]
 return S,C,actors,moves,cap,prior,old,patch,meta,changed
