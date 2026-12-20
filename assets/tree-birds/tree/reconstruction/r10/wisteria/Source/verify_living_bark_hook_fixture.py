"""Tiny isolated Blender Hook/curve/rim fixture, never R9 evidence."""
import importlib.util
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

root=Path(sys.argv[sys.argv.index("--")+1]).resolve(strict=True)
sys.dont_write_bytecode=True
p=root/"living-bark-functional.py"
spec=importlib.util.spec_from_file_location("functional_fixture_under_test",p)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
d=bpy.data
s=bpy.context.scene
path=d.curves.new("Fixture hook cable", "CURVE")
path.dimensions="3D"
path.bevel_depth=.004
path.bevel_resolution=2
path.use_fill_caps=True
spline=path.splines.new("POLY")
spline.points.add(2)
coords=((0,0,0,1),(.05,.007,.003,1),(.11,0,.006,1))
for p, xyz in zip(spline.points, coords):
    p.co=xyz
tie=d.objects.new(path.name,path)
s.collection.objects.link(tie)
anchor=d.objects.new("Fixture native seat",None)
s.collection.objects.link(anchor)
hook=tie.modifiers.new("Living shoulder moves only bark-side point","HOOK")
hook.object=anchor
hook.matrix_inverse=Matrix.Identity(4)
hook.vertex_indices_set([2])
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
e=tie.evaluated_get(dg)
a, rad=t.native_curve_points(tie,dg,e)
assert (a[-1]-Vector(coords[-1][:3])).length<.00001
r0,err0=t.rendered_cap(tie,e,a[-1],(a[-1]-a[-2]).normalized(),rad)
anchor.location=(.013,.014,.017)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
e=tie.evaluated_get(dg)
b, rad=t.native_curve_points(tie,dg,e)
assert len(b)==3 and (b[-1]-(a[-1]+anchor.location)).length<.00001, (a,b)
assert not (a[0]-b[0]).length and not (a[1]-b[1]).length
r1,err1=t.rendered_cap(tie,e,b[-1],(b[-1]-b[-2]).normalized(),rad)
assert (b[-1]-a[-1]).length>.01
print("Blender Hook fixture: true deform, stable rail/midpoint, tube rims", len(r0),len(r1),
      "center errors m",err0,err1,flush=True)
