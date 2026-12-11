"""Small local-coordinate rigid redirections on explicitly identified authored blades. Never moves the socket or a source centreline."""
import bpy,sys,pathlib,numpy as np,json,math
from mathutils import Euler
args=sys.argv[sys.argv.index('--')+1:];D=pathlib.Path(args[0]);D.mkdir(exist_ok=True,parents=True);patch=json.loads(pathlib.Path(args[1]).read_text());A=patch['angles'];s=bpy.context.scene;rootResidual=0;maxEdge=0.;changed={}
for o in s.objects:
 k=o.get('source_organ_id')
 if o.get('kind')!='source-leaf' or k not in A:continue
 R=np.asarray(Euler(tuple(np.radians(A[k])),'XYZ').to_matrix(),dtype=np.float64);assert abs(np.linalg.det(R)-1)<1e-5
 me=o.data;b=me.shape_keys.key_blocks[0];P0=np.asarray([b.data[i].co[:] for i in range(526,534)]).mean(0)
 for shape in me.shape_keys.key_blocks:
  p=np.empty((len(shape.data),3),'f');shape.data.foreach_get('co',p.ravel());pts=(p@R.T).astype('f');shape.data.foreach_set('co',pts.ravel())
 P1=np.asarray([b.data[i].co[:] for i in range(526,534)]).mean(0);rootResidual=max(rootResidual,float(np.linalg.norm(P1-P0)))
 base=np.empty((len(me.vertices),3),'f');b.data.foreach_get('co',base.ravel());me.vertices.foreach_set('co',base.ravel());me.update()
 o['additional_constant_local_facing_deg']=list(A[k]);changed[k]=A[k]
assert len(changed)==len(A) and rootResidual<1e-6
s.frame_set(720);s['local_constant_corrections']=len(changed);s['local_geometry_note']='Orthogonal local pose redirection of the complete blade including every bend shape. Lamina area/length/texture, socket, source count, dates and camera stay unchanged.'
s.render.filepath='//preview/';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'Anuxeve-Living-Branch-System.blend'),compress=True)
(D/'local-rigid-readback.json').write_text(json.dumps({'changedOrgans':len(A),'maxNormalizedSocketCenterChange':rootResidual,'reading':'The mean original basal petiole ring center is fixed; orthogonal rotations preserve physical chord/area per pose.'},indent=2)+'\n')
