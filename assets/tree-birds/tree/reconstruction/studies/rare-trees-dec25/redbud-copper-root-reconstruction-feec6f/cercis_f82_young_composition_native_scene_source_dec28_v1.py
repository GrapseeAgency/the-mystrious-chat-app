"""Bounded actual raw f82 source scene adapter, not whole lifecycle.
All40 positive living g1 source leaf actors; exact sampled source root,
scale and mathematical rest matrix. Only three targeted rows get
specific material shifts/local unfolding; old global f82 open state
for every other actor, preserving young heart12 prior negative.
Caller supplies original Blender Soup, material and Matrix from its
coordinated native author. No import-time bpy, run, push or file write."""
from pathlib import Path
import hashlib,json
import numpy as np
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import frame,fold_value
from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import append_native_donor
HERE=Path(__file__).resolve().parent
SOURCE_FRAME=82
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def plan():
 A=HERE/'REDBUD-F82-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';D=HERE/'CERCIS-ACTUAL-F82-TARGET-PETIOLE-EXTENSION-V1-DEC28.json';C=HERE/'CERCIS-F82-COMPLETE-YOUNG-LAMINA-COMPOSITION-TARGET-ONLY-V3-DEC28.json'
 if H(A)!='fd2d27d6aca8e5c0d51403771798c68b8deb564fe772c542ef9411a4990c7020' or H(D)!='731ccfc79ed5cc375603fa01c6b077a12eb646bf9285f345f81ff78ce0c040ec' or H(C)!='023a577a3913d961cca3587c318469bf6fd6eae46630eff7765f0c920fbcdd84':raise ValueError('exact actual original f82 source receipt pins')
 edits={tuple(r['actor']):r['actualLocalDonorExtensionXYZ'] for r in json.loads(D.read_text())['actualSourceActorRows']};out=[]
 for r in json.loads(A.read_text())['actualAllActorOriginalRowsAndHostMeasurements']:
  k=(r['group'],r['originalGroupRowIndex']);sc=r['actualOriginalSceneScaleF82']
  if sc<=0:continue
  shift=np.asarray(edits.get(k,[0.,0.,0.]),float);f=fold_value(r,SOURCE_FRAME) if k in edits else 0.
  M=np.eye(4);M[:3,:3]=frame(r)*sc;M[:3,3]=r['actualPhysicalHostSeatXYZ']
  out.append({'identity':k,'actualActor':r,'localShift':shift,'sourceRelativeFoldAt82':f,'sourceWorldMatrix':M})
 if len(out)!=40:raise ValueError('all actual positive-scale actor identities required')
 return out
def wood_payload(npz):
 if H(npz)!='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880':raise ValueError('exact original raw f82 source cache')
 with np.load(npz,allow_pickle=False) as d:
  ids=d['original_source_ids'];x=d['original_raw_xyz'];f=d['original_active_face_ids'];off=d['original_active_polygon_offsets'];flat=d['original_active_polygon_vertices']
 I=np.searchsorted(ids,flat)
 if not np.array_equal(ids[I],flat):raise ValueError('all actual active wood source faces present')
 return x,[tuple(map(int,I[a:b])) for a,b in zip(off[:-1],off[1:])],f
def make_actor_source(spec,Soup,col,mat,Matrix,lin,slightly):
 """Actual existing source scene f82 donor: real Soup and Matrix supplied
 by caller. No full chronology declared from one pose. Actor identity
 recorded explicitly; mat is actual original nursery g1 leaf material."""
 p=append_native_donor(Soup(),spec['actualActor'],spec['localShift'],lin,slightly)
 k=spec['identity'];o,key=p.object('Cercis actual f82 '+k[0]+' '+str(k[1]),col,[mat],shape='Actual young leaf attached source')
 o.matrix_world=Matrix(spec['sourceWorldMatrix'].tolist());key.value=float(spec['sourceRelativeFoldAt82'])
 o['sourceOriginalGroup']=k[0];o['sourceOriginalRowIndex']=int(k[1]);o['sourceOriginalBirth']=float(spec['actualActor']['originalActor']['birth']);o['sourceOriginalOpenSpan']=float(spec['actualActor']['actualOriginalOpenSpan']);o['sourceOriginalEnd']=float(spec['actualActor']['originalActor']['end'])
 o['sourceScope']='Actual original raw f82 source-only pose, not whole growth animation'
 return o
