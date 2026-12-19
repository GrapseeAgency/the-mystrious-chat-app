"""Bounded real Blender 4.3 compatibility test; no production file or output.

Run: blender -b --factory-startup -t 2 --python-exit-code 1 \
    --python validate_field_fixture.py
The author module must be adjacent (or on PYTHONPATH).
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Euler
from air_between_the_boughs import make_graph, delta, require

scene=bpy.context.scene
mesh=bpy.data.meshes.new("Independent field points")
mesh.from_pydata([(0,-.8,.3),(.2,0,1.3),(.55,.5,2.3),(-.6,.85,3.1),(.4,.85,3.9)],[],[])
fixture=bpy.data.objects.new("A rotated, scaled original object",mesh)
fixture.rotation_euler=Euler((.033,-.06,.32))
fixture.location=(.44,-.27,.022)
fixture.scale=(.93,1.12,1.03)
scene.collection.objects.link(fixture)
bpy.context.view_layer.update()
original=np.array([tuple(fixture.matrix_world@q.co) for q in mesh.vertices])
m=fixture.modifiers.new("Fixture only", "NODES")
m.node_group=make_graph()
bpy.context.view_layer.update()
e=fixture.evaluated_get(bpy.context.evaluated_depsgraph_get())
out=e.to_mesh()
actual=np.array([tuple(e.matrix_world@q.co) for q in out.vertices])
expect=original+delta(original)
require(np.abs(actual-expect).max()<1.5e-5, "Blender matrix/field behavior differs from the author reference")
require(np.array_equal(actual[:2],original[:2]), "low guard must leave stock Blender fixture coordinates exact")
require(np.linalg.norm(actual[-1]-original[-1])>.05,"the upper test never reached the crown field")
print("MAPLE NATIVE FACTORY MESH-GRAPH FIXTURE", float(np.abs(actual-expect).max()))
e.to_mesh_clear()

# Explicit live point-instance track: deform the instance origins, not their
# shared prototype, its rotations or blade rendering. Realize only in this
# isolated test after the author modifier for numeric readback.
bank=bpy.data.meshes.new("Site points")
bank.from_pydata([(0.,0.,.13),(.75,.6,2.91),(1.25,-.2,4.02)],[],[])
carriers=bpy.data.objects.new("Instance bank",bank); scene.collection.objects.link(carriers)
bit=bpy.data.meshes.new("Instance sentinel")
bit.from_pydata([(0.,0.,0.),(.01,0.,0.),(0.,.01,0.)],[],[(0,1,2)])
proto=bpy.data.objects.new("Unmodified three vertex shape",bit);scene.collection.objects.link(proto)
def graph(name):
    g=bpy.data.node_groups.new(name,"GeometryNodeTree")
    g.is_modifier=True
    for way in ("INPUT","OUTPUT"):g.interface.new_socket(name="Geometry",in_out=way,socket_type="NodeSocketGeometry")
    return g,g.nodes.new("NodeGroupInput"),g.nodes.new("NodeGroupOutput")
g,s,t=graph("Independent source instancer")
oi=g.nodes.new("GeometryNodeObjectInfo");oi.inputs["Object"].default_value=proto
inst=g.nodes.new("GeometryNodeInstanceOnPoints")
g.links.new(s.outputs["Geometry"],inst.inputs["Points"])
g.links.new(oi.outputs["Geometry"],inst.inputs["Instance"])
g.links.new(inst.outputs["Instances"],t.inputs["Geometry"])
carriers.modifiers.new("Instances retain their single prototype","NODES").node_group=g
warp=carriers.modifiers.new("Independent crown field","NODES");warp.node_group=m.node_group
g,s,t=graph("Readback only")
real=g.nodes.new("GeometryNodeRealizeInstances");g.links.new(s.outputs["Geometry"],real.inputs["Geometry"]);g.links.new(real.outputs["Geometry"],t.inputs["Geometry"])
carriers.modifiers.new("Readback only", "NODES").node_group=g

def sample():
    bpy.context.view_layer.update()
    e=carriers.evaluated_get(bpy.context.evaluated_depsgraph_get()); out=e.to_mesh()
    coords=np.array([tuple(q.co) for q in out.vertices])
    e.to_mesh_clear()
    require(coords.shape==(9,3), "original instances lost from fixture")
    return coords.reshape(-1,3,3)

warp.show_viewport=False
before=sample()
warp.show_viewport=True
after=sample()
p=np.array([tuple(q.co)for q in bank.vertices]); expected=before+delta(p)[:,None,:]
require(np.max(np.abs(after-expected))<1.5e-5,"instance location/leaf template was not preserved")
require(np.array_equal(after[0],before[0]),"ground fixture moved")
print("MAPLE NATIVE INSTANCE-GRAPH FIXTURE", float(np.abs(after-expected).max()))
