"""Own chronological fold of each EXISTING original Cercis fascicle.

The exact continuous target is original native open/fold donor morph by
the same authored per-fascicle onset. The practical 65-state instance bank
is finite (original donor shape samples), source-measured maximum world
vertex approximation 28.68 micrometres. It does not realize 10M vertices,
nor change old owner, source birth, exit, scale, colour or donor endpoints.
Actual native author and independent stock are still separate gates.
"""
from pathlib import Path
import hashlib,json
import numpy as np

FOLDED='Original folded corolla source'
N=64
def hash32(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def policy():
 p=Path(__file__).resolve().with_name('FASCICLE-OWN-AGE-POLICY.json')
 r=json.loads(p.read_text());assert r['actualBankIntervals']==N and r['actualBankStates']==N+1 and r['actualOriginalActorCount']==7365 and r['actualMathematicalWorldVertexApproximationUpperM']<.00005 and not r['nativeStarted'];return r

def create_fascicle_bank_source(soup,original,col,mats,j):
 group='flower cluster '+str(j);p=policy()['actualOriginalDonorGroups'][group]
 assert len(soup.v)==p['actualNativeOriginalDonorVertices'] and len(soup.faces)==p['actualNativeOriginalDonorPolygons'] and sum(map(len,soup.faces))==p['actualNativeOriginalDonorCorners']
 A=np.asarray(soup.v,dtype='<f4');B=np.asarray(soup.alt,dtype='<f4')
 assert hash32(A)==p['actualOriginalOpenBasisSHA256'] and hash32(B)==p['actualOriginalFoldedAlternateSHA256']
 # The exact original editable native donor and its old historical global
 # shape curve are kept untouched. This new geometry uses its exact source
 # topology, original material IDs and original vertex colours.
 ks=original.data.shape_keys;assert ks and len(ks.key_blocks)==2
 for i,j0 in enumerate((A,B)):
  v=np.empty(j0.size,dtype='<f4');ks.key_blocks[i].data.foreach_get('co',v);assert hash32(v)==hash32(j0)
 base=soup.object('Cercis original fascicle basis for own age '+str(j+1),col,mats)
 base.location=(1043.5+.28*j,-45.,6.)
 assert base.data.shape_keys is None and len(base.data.vertices)==len(A) and len(base.data.polygons)==len(soup.faces)
 v=np.empty(A.size,dtype='<f4');base.data.vertices.foreach_get('co',v);assert hash32(v)==hash32(A)
 z=base.data.attributes.new(FOLDED,'FLOAT_VECTOR','POINT');z.data.foreach_set('vector',B.ravel())
 orig_material=[x.name for x in original.data.materials];assert [x.name for x in base.data.materials]==orig_material
 oldcol=original.data.color_attributes['Body tint'];curcol=base.data.color_attributes['Body tint'];x=np.empty(len(A)*4,dtype='<f4');y=np.empty_like(x);oldcol.data.foreach_get('color',x);curcol.data.foreach_get('color',y);assert np.array_equal(x,y)
 original['own-age corolla bank source']=base.name
 base['original immutable historical donor']=original.name
 base['own flower age stage interval count']=N
 base['role']='Off-camera exact original open mesh and exact folded absolute material vertex attribute. Source of own-age geometry variants, never an extra flower actor.'
 return base

def own_age_fascicle_instances(ng,proto,points,visible,onset,rotation,size):
 """Each actual visible original actor selects exactly one state by its
 own existing local source age. The 65 branches explicitly partition all
 integer stages, avoiding uncertain collection instance ordering.
 No Realize Instances, no duplicated/crossfaded actors or changed clocks.
 """
 name=proto.get('own-age corolla bank source')
 assert isinstance(name,str) and name
 # Import only inside author Blender; pure source generation/audit never
 # invokes native. Asset stays in the original off-camera source shelf.
 import bpy
 base=bpy.data.objects[name];assert base.data.shape_keys is None and base['original immutable historical donor']==proto.name
 obj=ng.n('GeometryNodeObjectInfo','Exact original corolla open basis and folded source');obj.transform_space='ORIGINAL'
 obj.inputs['Object'].default_value=base;obj.inputs['As Instance'].default_value=False
 A=ng.pos;B=ng.named(FOLDED,'FLOAT_VECTOR')
 stage=ng.m('FLOOR',ng.m('ADD',ng.m('MULTIPLY',ng.clamp(onset),float(N)),.5),l='Nearest tiny physical shape state of own flower age')
 joined=ng.n('GeometryNodeJoinGeometry','Exactly one original fascicle per visible original point')
 assert joined.inputs['Geometry'].is_multi_input
 for j in range(N+1):
  t=j/N
  if j==N:geom=obj.outputs['Geometry']
  else:
   loc=ng.n('GeometryNodeSetPosition',f'Original exact open-fold sample {j:02d}/{N}')
   ng.slot(loc.inputs['Geometry'],obj.outputs['Geometry'])
   # Absolute folded vertices, not accumulated delta. Original open and
   # folded endpoints are exact; intermediate local morph is unchanged.
   P=B if j==0 else ng.v('ADD',ng.v('SCALE',A,t),ng.v('SCALE',B,1-t))
   ng.slot(loc.inputs['Position'],P);geom=loc.outputs['Geometry']
  comp=ng.n('ShaderNodeMath',f'Exclusive own-age bank selection {j:02d}');comp.operation='COMPARE';ng.slot(comp.inputs[0],stage);ng.slot(comp.inputs[1],float(j));comp.inputs[2].default_value=.10
  use=ng.m('MULTIPLY',visible,comp.outputs[0])
  inst=ng.n('GeometryNodeInstanceOnPoints',f'One original fascicle actor: stage {j:02d}')
  inst.inputs['Pick Instance'].default_value=False
  ng.slot(inst.inputs['Points'],points);ng.slot(inst.inputs['Selection'],use);ng.slot(inst.inputs['Instance'],geom);ng.slot(inst.inputs['Rotation'],rotation);ng.slot(inst.inputs['Scale'],size)
  ng.slot(joined.inputs['Geometry'],inst.outputs['Instances'])
 assert len(joined.inputs['Geometry'].links)==N+1
 return joined.outputs['Geometry']
