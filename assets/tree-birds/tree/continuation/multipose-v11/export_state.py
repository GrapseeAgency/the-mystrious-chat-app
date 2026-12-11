import bpy,numpy as np,sys
from pathlib import Path
target=Path(sys.argv[sys.argv.index("--")+1]);g=bpy.context.evaluated_depsgraph_get()
ids=[];xyz=[];mid=[];edge=[];roots=[];quats=[];values=[]
for o in sorted([o for o in bpy.context.scene.objects if o.get("kind")=="source-leaf"],key=lambda o:o["source_organ_id"]):
 mesh=o.evaluated_get(g).data;n=len(mesh.vertices);a=np.empty((n,3),dtype=np.float32);mesh.vertices.foreach_get("co",a.ravel())
 keys=o.data.shape_keys.key_blocks;arrays=[]
 for label in ["Basis","Midrib flex","Blade edge"]:
  z=np.empty((n,3),dtype=np.float32);keys[label].data.foreach_get("co",z.ravel());arrays.append(z)
 dm,de=arrays[1]-arrays[0],arrays[2]-arrays[0];assert np.max(abs(dm[526:534]))==0 and np.max(abs(de[526:534]))==0
 mesh.calc_loop_triangles();tri=np.array([list(t.vertices) for t in mesh.loop_triangles]);tri=tri[np.all(tri<526,axis=1)];assert len(tri)==945
 ids.append(o["source_organ_id"]);xyz.append(a[:526]*float(o.scale.x));mid.append(dm[:526]*float(o.scale.x));edge.append(de[:526]*float(o.scale.x));roots.append(list(o.location));quats.append(list(o.rotation_quaternion));values.append([keys["Midrib flex"].value,keys["Blade edge"].value])
np.savez_compressed(target,ids=np.array(ids),xyz=np.array(xyz),mid=np.array(mid),edge=np.array(edge),roots=np.array(roots),quats=np.array(quats),values=np.array(values),tri=tri,day=bpy.context.scene["source_day"])
