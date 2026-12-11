"""Editable leaf veins using an intrinsic lamina UV field; no vertex edits."""
import bpy,json,math,sys,re
from mathutils import Vector
from mathutils.kdtree import KDTree
from pathlib import Path

src,side,out,receipt=sys.argv[sys.argv.index('--')+1:]
if Path(out).exists() or Path(receipt).exists():raise ValueError("new outputs only")
bpy.ops.wm.open_mainfile(filepath=src,load_ui=False)
scene=bpy.context.scene; data=json.loads(Path(side).read_text()); dist=0; mats=set()
for leaf in data["blades"]:
 ob=scene.objects.get(leaf["id"])
 if ob is None or ob.type!="MESH":raise ValueError("leaf missing "+leaf["id"])
 grid=leaf["grid"]; tree=KDTree(len(grid))
 for i,v in enumerate(grid):tree.insert(Vector((-v[0],-v[1],v[2])),i)
 tree.balance()
 uv=[]
 for p in ob.data.vertices:
  _,i,d=tree.find(ob.matrix_world@p.co);dist=max(dist,d)
  # u runs from petiole to apex; v is lateral about the actual central row.
  uv.append(((i//3)/8,(i%3)/2))
 layer=ob.data.uv_layers.new(name="Magnolia lamina") if not ob.data.uv_layers else ob.data.uv_layers.active
 for j,l in enumerate(ob.data.loops):layer.data[j].uv=uv[l.vertex_index]
 mats.update(m for m in ob.data.materials if m)
if dist>2e-5:raise RuntimeError(f"Invalid source/Blender mapping distance {dist}")
def calc(ns,ls,op,one,two=None):
 n=ns.new("ShaderNodeMath");n.operation=op
 for i,v in enumerate((one,two)):
  if v is None:continue
  if isinstance(v,(int,float)):n.inputs[i].default_value=v
  else:ls.new(v,n.inputs[i])
 return n.outputs[0]
for m in mats:
 m.use_nodes=True;t=m.node_tree;ns=t.nodes;ls=t.links
 bs=next((x for x in ns if x.type=="BSDF_PRINCIPLED"),None)
 if not bs:continue
 ci=bs.inputs["Base Color"];original=ci.links[0].from_socket if ci.links else None
 base=tuple(ci.default_value)
 uv=ns.new("ShaderNodeTexCoord");sep=ns.new("ShaderNodeSeparateXYZ");ls.new(uv.outputs["UV"],sep.inputs[0])
 u=sep.outputs["X"];v=sep.outputs["Y"]
 absolute=calc(ns,ls,"ABSOLUTE",calc(ns,ls,"SUBTRACT",v,.5))
 mid=calc(ns,ls,"LESS_THAN",absolute,.021)
 sweep=calc(ns,ls,"SUBTRACT",calc(ns,ls,"MULTIPLY",u,8.0),calc(ns,ls,"MULTIPLY",absolute,2.45))
 wave=calc(ns,ls,"PINGPONG",sweep,1.0)
 lines=calc(ns,ls,"LESS_THAN",wave,.031)
 strength=calc(ns,ls,"MAXIMUM",calc(ns,ls,"MULTIPLY",mid,.48),calc(ns,ls,"MULTIPLY",lines,.17))
 pigment=ns.new("ShaderNodeMixRGB");ls.new(strength,pigment.inputs[0])
 if original:ls.new(original,pigment.inputs[1])
 else:pigment.inputs[1].default_value=base
 warmer=(min(1,base[0]+.085),min(1,base[1]+.074),min(1,base[2]+.040),1)
 pigment.inputs[2].default_value=warmer
 ls.new(pigment.outputs[0],ci)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
Path(receipt).write_text(json.dumps({'codedBlades':len(data["blades"]),'actualSourceVertexMappingMaxErrorM':dist,'editableMaterialCount':len(mats),'doesNotAlterGeometry':True},indent=2)+'\n')
