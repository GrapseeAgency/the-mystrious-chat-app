"""Exact new local root crest requires *actual* future independent C3.10-L
native stock pass and its matching complete byte-verified parent. No
historical full C3.10.1 claim or automatic native launch."""
from pathlib import Path
import hashlib,json,re
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
P=B/'revision-c3-10-l-exact-c39-local-leaf-transfer';HIST=B/'revision-c3-10-1-aperture-root-crest'
S='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer'
STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-1-L-Exact-C310L-Local-Root-Crest'
PARENT_SOURCE='098090b37343a1865ea6fd2b89fb5052febfe1cc802bc7d442a459d3313e16ba'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def check_parent(binding_sha,stock_sha):
 need(all(isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) is not None for v in (binding_sha,stock_sha)),'explicit exact actual parent source binding and independent stock pass required')
 need(H(P/'SOURCE-CHECKPOINT-C3-10-L.json')==PARENT_SOURCE,'exact original C3.10-L source')
 BIND=P/'native-local-leaf-transfer-stock-v8-ready/NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json'
 SREP=P/'proof-native-local-leaf-transfer-v8'/(S+'.compact.inspect.json')
 A=P/'deliver'/(S+'.author.json');FILE=P/'compressed-portable-v1'/(S+'.portable.blend')
 need(H(BIND)==binding_sha and H(SREP)==stock_sha,'exact new actual stock and parent binding, not earlier receipt');b=J(BIND);s=J(SREP)
 need(b['edition']==P.name and b['sourceManifestSHA256']==PARENT_SOURCE and b['actualExactOriginalParentNativeStockSHA256']=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7' and H(FILE)==b['compactSHA256']==s['sourceSHA256'] and H(A)==b['actualAuthorReceiptSHA256'] and s['actualBindingSHA256']==binding_sha and s['nativeLoaded'] and s['sourceUnchanged'] and not s['nativeRendered'] and s['actualSourceNativeLeafContinuityVerified'] and s['actualAllOriginalNativeSourceInventoryIndependentlyReconstructedSHA256']==b['actualOriginalSourceInventorySHA256'] and s['actualOldExactNativeSoilAllTriangleGeometry'],'actual independently current direct-leaf physical native continuity passed')
 need(sum(v['actualRows'] for v in s['actualNativeOriginalActors'].values())==14870 and [v['actualGroup'] for v in s['actualSelectedSameLeafNativeFlightGroundEvidence']]==['young heart','adult leaf 2'] and all(v['actualNativeOriginalTerrainVertexRays']==290 and -.00035<=v['actualNativeMinimumVertexSoilClearanceM']<.0015 for v in s['actualSelectedSameLeafNativeFlightGroundEvidence']),'actual original independently verified full leaf row/graph/contact continuity')
 return FILE,A,SREP,b,s
