#!/usr/bin/env python3
"""Source-only recorder of exact native-ready allocation adapter. Not
Blender: verifies all actor matrices/IDs, exact per-morph mesh counts,
original source geometry/shape/color supplied and one shared mesh per
actual unique weight. Native shader/socket execution remains pending."""
import argparse,json
from pathlib import Path
import numpy as np
from types import SimpleNamespace
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from f166_actual_source_leaf_instance_material_bridge_dec29_v1 import leaf_meshes_and_objects
class Sink:
 def __init__(self):self.values={}
 def foreach_set(self,k,v):self.values[k]=F(np.asarray(v,dtype='<f4'),'<f4')
class Attr:
 def __init__(self):self.d={}
 def new(self,n,**kw):a=SimpleNamespace(data=Sink());self.d[n]=a;return a
class Mesh:
 def __init__(self,n):self.name=n;self.materials=[];self.color_attributes=Attr();self.keys=[]
 def from_pydata(self,v,e,f):
  self.xyz=F(v,'<f4');self.faces=[[int(x) for x in q] for q in f];self.polygons=[SimpleNamespace(use_smooth=False) for _ in f]
 def update(self):pass
class Object(dict):
 def __init__(self,n,m):super().__init__();self.name=n;self.data=m
 def shape_key_add(self,name,from_mix):
  k=SimpleNamespace(name=name,data=Sink(),value=0.);self.data.keys.append(k);return k
class Factory:
 def __init__(self,typ):self.typ=typ;self.rows=[]
 def new(self,*a):
  q=self.typ(*a);self.rows.append(q);return q
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text())
 cases={'rising-sun-redbud':('79da5137ac35dea3a85810e7cd15673477f29f46f7d91169194230d3cc6dcac5','fb0f5e2d8f84ff4cbc11008f07e8d76c041d08279b3be8c87b72e63c506de891'),'copper-beech':('6b22f82b9ea7046cb32ca0ccdbe75c07afa814d98d6c53e89e099af02b7bb409','8dc65aa12382370f460bcf25cf281c55c7339a14a3dd6b919fc41c19c6f8fb65')}
 need(not a.out.exists() and (H(a.receipt),H(a.npz))==cases[q['species']],'exact new original source payload')
 with np.load(a.npz,allow_pickle=False) as d:R={k:d[k] for k in d.files}
 need({k:F(v,v.dtype.str) for k,v in R.items()}==q['actualArraySHA256'],'actual payload arrays')
 # Mock geometry stores digest and exact topology once per mesh; no
 # rendering or original native socket calls.
 bpy=SimpleNamespace(data=SimpleNamespace(meshes=Factory(Mesh),objects=Factory(Object)));linked=[];col=SimpleNamespace(objects=SimpleNamespace(link=linked.append));mat=object()
 actors,meshes=leaf_meshes_and_objects(bpy,np.asarray,col,mat,R)
 need(len(actors)==q['actualPositiveActorCount']==len(linked) and len(meshes)==q['exactUniqueMorphMeshCount'],'all original actor and morph rows')
 f=[R['donor_faces'][l:r].tolist() for l,r in zip(R['donor_offsets'][:-1],R['donor_offsets'][1:])]
 for i,m in meshes.items():
  need(m.xyz==F(R['donor_open'],'<f4') and m.keys[1].data.values['co']==F(R['donor_fold'].reshape(-1),'<f4') and m.keys[1].value==R['exact_unique_morph_weights'][i] and m.color_attributes.d['Body tint'].data.values['color']==F(R['donor_body_tint'].reshape(-1),'<f4') and m.faces==f,'actual native-ready mesh source parity')
 for i,o in enumerate(actors):
  need(o.data is meshes[int(R['actor_exact_morph_mesh_index'][i])] and np.array_equal(o.matrix_world,R['actor_matrix'][i]) and o['sourceOriginalGroup']==R['actor_group'][i] and o['sourceOriginalRowIndex']==R['actor_original_group_index'][i] and o['sourceReceiptRowIndex']==R['actor_receipt_index'][i] and np.array_equal(o.color,[R['actor_opening_tint'][i],R['actor_dry_tint'][i],0.,1.]),'actual native-ready actor source matrix/age identity')
 report={'kind':'Exact source-only native-ready allocator recorder, not actual Blender','species':q['species'],'actualSourcePayloadSHA256':H(a.npz),'actualActorsChecked':len(actors),'actualUniqueMeshesChecked':len(meshes),'actualSharedFullyOpenActors':sum(o['sourceMorphIndex']==0 for o in actors),'actualAllOriginalSourcePoseAndDonorAndColorExact':True,'actualNativeShaderBridgePending':True,'inheritedSourceContactHoldsPreserved':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('F166_SOURCE_ALLOCATION_RECORDER',q['species'],H(a.out),len(actors),len(meshes),flush=True)
if __name__=='__main__':main()
