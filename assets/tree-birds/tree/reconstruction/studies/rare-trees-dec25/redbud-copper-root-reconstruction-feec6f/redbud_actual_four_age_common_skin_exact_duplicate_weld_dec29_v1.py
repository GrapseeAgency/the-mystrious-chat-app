"""Resolve the actual four-age chart edge incidence hold by merging only
three identical source intersection identities. Every duplicate has
byte-identical physical coordinates at all four actual source ages and
same underlying material station support. No position changed, no
threshold relaxed. Original source vertices/face IDs retained.
"""
import numpy as np
from redbud_actual_four_age_common_material_skin_topology_dec29_v1 import build as previous,TOTAL
PAIRS=((99787,99790),(99789,99791),(99786,99793))
def build(stages):
 V,skin,bridge,rec=previous(stages);rows={r['newID']:r for r in rec['commonMaterialStationRows']};dup={}
 for i,j in PAIRS:
  if not all(np.array_equal(v[i-TOTAL],v[j-TOTAL]) for v in V):raise RuntimeError('actual duplicate not byte-identical at all four ages')
  a=dict(rows[i]['baseMaterialStationWeights']);b=dict(rows[j]['baseMaterialStationWeights'])
  if set(a)!=set(b):raise RuntimeError('actual duplicate source material support differs')
  dup[j]=i
 keep=[i for i in range(TOTAL,TOTAL+len(V[0])) if i not in dup];compact={i:TOTAL+j for j,i in enumerate(keep)};compact.update({j:compact[i] for j,i in dup.items()})
 def remap(i):return compact[i] if i>=TOTAL else i
 skin=[tuple(remap(i) for i in f) for f in skin];bridge=[(i,tuple(remap(k) for k in f)) for i,f in bridge]
 if any(len(set(f))!=len(f) for f in skin) or any(len(set(f))!=len(f) for _,f in bridge):raise RuntimeError('exact duplicate identity weld unexpectedly collapsed actual face')
 mapped=[]
 for r in rec['commonMaterialStationRows']:
  i=r['newID']
  if i in dup:continue
  mapped.append({**r,'newID':remap(i)})
 rec['commonMaterialStationRows']=mapped;rec['actualPreviousDuplicateRowsExactAcrossFourAges']=[list(x) for x in PAIRS];rec['actualOldToNewAppendedIDMap']={str(k):v for k,v in compact.items()}
 return [v[np.asarray(keep)-TOTAL].copy() for v in V],skin,bridge,rec
