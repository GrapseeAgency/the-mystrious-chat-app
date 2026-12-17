"""Measure native blade midrib bases and Blender matrix socket capabilities without saving."""
import bpy,numpy as np,json,math,sys
from pathlib import Path
from collections import Counter
D=bpy.data
C='D | Serrate blades with petiole'
def basis(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)
 limit=a[:,2].max()
 flank=a[(a[:,2]>.28*limit)&(a[:,2]<.90*limit),:2].astype('d')
 assert len(flank)>8
 mu=flank.mean(0);P=flank-mu
 vals,vec=np.linalg.eigh(P.T@P)
 u=vec[:,-1];v=np.array((-u[1],u[0]))
 if (mu@v)>0:u=-u;v=-v
 B=np.column_stack([np.r_[u,0.],np.r_[v,0.],(0.,0.,1.)])
 assert abs(np.linalg.det(B)-1.)<1e-10
 return dict(name=o.name,vertices=len(a),cohort=sorted(x.name for x in o.users_collection),aabb=[a.min(0).tolist(),a.max(0).tolist()],
  width_depth_ratio=float((vals[-1]/vals[0])**.5),local_xy_roll_rad=float(math.atan2(u[1],u[0])),basis_xyz=B.tolist())
if __name__=='__main__':
 output=Path(sys.argv[sys.argv.index('--')+1]);j=[basis(o)for o in sorted(D.collections[C].objects,key=lambda x:x.name)]
 ds=[]
 g=D.node_groups.new('TRANSIENT SOCKET DISCOVERY','GeometryNodeTree')
 for kind in ('GeometryNodeSetInstanceTransform','GeometryNodeInstanceTransform','GeometryNodeStoreNamedAttribute','GeometryNodeCaptureAttribute',
       'FunctionNodeCombineTransform','FunctionNodeMatrixMultiply','FunctionNodeTransformPoint','FunctionNodeEulerToRotation','FunctionNodeRotateRotation','GeometryNodeSwitch'):
  try:n=g.nodes.new(kind)
  except Exception as e:ds.append([kind,str(e)]);continue
  if kind=='GeometryNodeSwitch':
   try:n.input_type='MATRIX'
   except Exception as e:print(kind,e)
  ds.append([n.name,[(a.name,a.identifier,a.bl_idname)for a in n.inputs],[(a.name,a.identifier,a.bl_idname)for a in n.outputs],
   [p.identifier for p in n.bl_rna.properties if p.identifier in ('space','rotation_space','data_type','domain','input_type')]])
 print('BASES',[(a['name'],round(math.degrees(a['local_xy_roll_rad']),2),round(a['width_depth_ratio'],1))for a in j],flush=True)
 output.write_text(json.dumps(dict(prototypes=j,nodes=ds),ensure_ascii=False,indent=2)+'\n')
