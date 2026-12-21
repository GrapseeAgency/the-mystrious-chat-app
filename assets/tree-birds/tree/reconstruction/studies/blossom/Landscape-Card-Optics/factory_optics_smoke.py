import bpy,importlib.util,json,sys,time
from pathlib import Path
from mathutils import Euler,Vector
source,fit=map(Path,sys.argv[sys.argv.index("--")+1:])
spec=importlib.util.spec_from_file_location("yoshino_card",source)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert bpy.app.version==(4,3,2) and not bpy.data.filepath
p,samples=m.plan(fit);k=p["vertical_field_m_keys"]
c=bpy.data.cameras.new("Synthetic stock camera")
c.type="ORTHO";c.clip_start=.1;c.clip_end=75.
o=bpy.data.objects.new("Synthetic stock camera",c)
q=Euler((.65,.08,-.41)).to_quaternion()
root=Vector((1.7,-.3,.62))
m.install_optics(o,c,q,root,-18.,k)
m.camera_only_projection(o,q,root,-18.,k,samples)
try:
    m.install_optics(o,c,q,root,-.04,k)
except ValueError as exc: assert "near/far" in str(exc)
else: raise RuntimeError("Near depth passed incorrectly")
try:
    m.install_optics(o,c,q,root,-80.,k)
except ValueError as exc: assert "near/far" in str(exc)
else: raise RuntimeError("Far depth passed incorrectly")
print("YOSHINO_FACTORY_PROJECTION_ONLY",json.dumps({"known_rectangles":23,"root_placements":23,"near_plane_test_points":46,"near_far_invalid_root_rejections":2,"plant_loaded":False,"rendered":False,"saved":False},sort_keys=True),flush=True)
