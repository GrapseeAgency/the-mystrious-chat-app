"""Group and parent original Magnolia organ objects without moving geometry."""
import bpy,json,sys,math
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
if len(argv)!=4:raise ValueError('SOURCE_BLEND GRAPH_JSON NEW_DESTINATION_BLEND NEW_RECEIPT_JSON')
source,graph,out,receipt=argv
bpy.ops.wm.open_mainfile(filepath=source,load_ui=False)
s=bpy.context.scene; listed=json.loads(Path(graph).read_text())['allParts']
nodes={x["id"]:x for x in listed}
if len(nodes)!=len(listed):raise RuntimeError("duplicate organ IDs")
part={name:s.objects.get(name) for name in nodes}
if any(o is None or o.type!="MESH" for o in part.values()):raise RuntimeError("source contains a missing organ")
def sample(o):
 return [tuple(o.matrix_world@v.co) for v in o.data.vertices]
world={k:o.matrix_world.copy() for k,o in part.items()}
# Sampling every vertex proves hierarchy metadata did not reshape any part.
before={k:sample(o) for k,o in part.items()}
groups={}
ordered={}
stack=set()
def place(k):
 if k in ordered:return
 if k in stack:raise RuntimeError("unphysical parenting cycle "+k)
 stack.add(k); row=nodes[k];pid=row["rigParent"]
 if pid is not None:place(pid)
 stack.remove(k);ordered[k]=row
for k in nodes:place(k)
for name,row in ordered.items():
 o=part[name];role=row["role"];parent=row["rigParent"]
 if parent is not None:o.parent=part[parent]
 o.matrix_world=world[name]
 o["botanicalRole"]=role;o["supportId"]=row["attachment"] or "";o["organId"]=name
 name0="Magnolia  •  "+role
 if name0 not in groups:
  collection=bpy.data.collections.new(name0);s.collection.children.link(collection);groups[name0]=collection
 c=groups[name0]
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
bpy.context.view_layer.update()
max_d=max((math.dist(a,b)for k,o in part.items()for a,b in zip(before[k],sample(o))),default=0)
if max_d>2e-6:raise RuntimeError(f"world geometry changed {max_d} m")
expected=len(nodes)
if Path(out).exists() or Path(receipt).exists():raise ValueError("new destinations required")
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
Path(receipt).write_text(json.dumps({
 'authoredMeshParts':expected,'validParentLinks':sum(x["rigParent"] is not None for x in ordered.values()),
 'maxWorldVertexDisplacementM':max_d,'roles':{row["role"]:sum(q["role"]==row["role"]for q in ordered.values())for row in ordered.values()},
 'userAction':'Each individual mesh remains selectable; moving an original wooden parent carries its attached living tissues, rotating a petiole carries the existing editable blade.'
},indent=2)+'\n')
