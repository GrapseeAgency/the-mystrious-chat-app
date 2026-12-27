"""Redbud mature exterior plate scale correction for actual reviewed f282 optics.
No geometry, source age clock, material links, young bark or seasonal changes.
Apply only after true native physical shape candidate independently stocked.
"""
POLICY={'species':'rising-sun-redbud','priorEdgeScalePerMetre':(110.,110.,23.),'newEdgeScalePerMetre':(52.,52.,14.5),'priorBroadScalePerMetre':(20.,20.,6.),'newBroadScalePerMetre':(15.,15.,4.8),'priorWarpM':.0065,'newWarpM':.0095,'priorBumpM':.0016,'newBumpM':.0023,'priorBumpStrength':.27,'newBumpStrength':.32,'priorOldColorStrength':.46,'newOldColorStrength':.53,'priorInheritedMatureBumpStrength':.45,'newInheritedMatureBumpStrength':.30}
PREFIX='Species exterior finish V1: '
def apply_plate_visibility(mat):
 t=mat.node_tree;nodes=t.nodes;p=POLICY
 def exact_nodes(kind,label,n=1):
  z=[x for x in nodes if x.bl_idname==kind and x.label==((PREFIX+label)[:63])]
  if n is not None:assert len(z)==n,(kind,label,[x.label for x in z])
  else:assert z,(kind,label)
  return z
 def scalar(socket,old,new):
  assert not socket.is_linked and abs(float(socket.default_value)-old)<1e-6
  socket.default_value=new
 def vector(socket,old,new):
  assert not socket.is_linked and all(abs(float(a)-b)<1e-6 for a,b in zip(socket.default_value,old))
  socket.default_value=new
 before=[];updates=[]
 def record(node,sock,new,old):
  before.append({'node':node.name_full if hasattr(node,'name_full') else node.name,'label':node.label,'socket':sock.name,'prior':old})
  updates.append({'node':node.name,'label':node.label,'socket':sock.name,'new':new})
 edge=exact_nodes('ShaderNodeVectorMath','species-specific fine bark aspect')[0];assert edge.operation=='MULTIPLY';sock=edge.inputs[1];record(edge,sock,p['newEdgeScalePerMetre'],p['priorEdgeScalePerMetre']);vector(sock,p['priorEdgeScalePerMetre'],p['newEdgeScalePerMetre'])
 broad=exact_nodes('ShaderNodeVectorMath','broad tissue anisotropy')[0];assert broad.operation=='MULTIPLY';sock=broad.inputs[1];record(broad,sock,p['newBroadScalePerMetre'],p['priorBroadScalePerMetre']);vector(sock,p['priorBroadScalePerMetre'],p['newBroadScalePerMetre'])
 warp=exact_nodes('ShaderNodeVectorMath','subcentimeter warp')[0];assert warp.operation=='SCALE';sock=warp.inputs['Scale'];record(warp,sock,p['newWarpM'],p['priorWarpM']);scalar(sock,p['priorWarpM'],p['newWarpM'])
 bump=exact_nodes('ShaderNodeBump','species exterior microrelief; no mesh displacement')[0];sock=bump.inputs['Distance'];record(bump,sock,p['newBumpM'],p['priorBumpM']);scalar(sock,p['priorBumpM'],p['newBumpM'])
 for name,old,new in [('old local age only',p['priorBumpStrength'],p['newBumpStrength']),('small mature pigment finish only',p['priorOldColorStrength'],p['newOldColorStrength']),('restrained inherited mature microtexture',p['priorInheritedMatureBumpStrength'],p['newInheritedMatureBumpStrength'])]:
  for n in exact_nodes('ShaderNodeMath',name,None if name.startswith('restrained') else 1):
   assert n.operation=='MULTIPLY' and n.inputs[0].is_linked;socket=n.inputs[1];record(n,socket,new,old);scalar(socket,old,new)
 return {'material':mat.name_full,'actualOldNumericSocketValues':before,'actualNewNumericSocketValues':updates,'actualOriginalLinkTopologyUnchanged':True,'actualOriginalYoungAgeGateUnchanged':True,'physicalMeshDisplacement':False}
