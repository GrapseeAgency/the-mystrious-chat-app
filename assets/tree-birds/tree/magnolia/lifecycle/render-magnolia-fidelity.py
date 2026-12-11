"""Same fixed camera render and optional genuine geometry detail portrait."""
import math,bpy,sys,argparse,json
from mathutils import Vector
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("blend", type=Path);p.add_argument("png",type=Path)
p.add_argument("--bearing",type=float,default=245)
p.add_argument("--size",type=int,default=480)
p.add_argument("--samples",type=int)
p.add_argument("--macro",choices=("cup","blade","trunk"))
p.add_argument("--transparent",action="store_true")
p.add_argument("--organ",help="Exact organ ID for an intentional matched macro")
p.add_argument("--focus",type=float,nargs=3,help="Exact review-space center for matched reframes")
p.add_argument("--macro-scale",type=float,help="Exact macro orthographic scale in metres")
a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
if not 256<=a.size<=1024:raise ValueError("image size")
if a.samples is not None and not 8<=a.samples<=180:raise ValueError("sample count")
bpy.ops.wm.open_mainfile(filepath=str(a.blend),load_ui=False)
s=bpy.context.scene;c=s.camera;s.render.resolution_x=s.render.resolution_y=a.size;s.render.resolution_percentage=100
s.cycles.samples=a.samples or (96 if a.macro else 48);s.cycles.use_denoising=False
angle=math.radians(a.bearing);n=Vector((math.cos(angle),math.sin(angle),.129)).normalized()
look=Vector((0,0,2.32));c.data.type="ORTHO";c.data.ortho_scale=8.8
chosen=None
if a.macro=="trunk":
 look=Vector((0,0,.64));c.data.ortho_scale=1.55
elif a.macro:
 def selectable(o):
  if o.type!="MESH":return False
  if a.macro=="blade":return o.name.endswith("-leaf")
  return o.name.endswith("-flower") and any(m and m.name.startswith("outer")for m in o.data.materials)
 def center(o):
  return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector((0,0,0)))/8
 shortlist=[(o,center(o))for o in s.objects if selectable(o)]
 if not shortlist:raise RuntimeError("required actual organ kind absent")
 def merit(c):
  return n.dot(c)*.45-abs(c.z-3.05)*.35-abs(c.x)*.06
 if a.organ:
  match=[e for e in shortlist if e[0].name==a.organ]
  if len(match)!=1:raise ValueError("macro organ is absent")
  o,look=match[0]
 else:
  o,look=max(shortlist,key=lambda x:merit(x[1]))
 chosen=o.name
 c.data.ortho_scale=.64 if a.macro=="cup" else .70
if a.focus:look=Vector(a.focus)
if a.macro_scale:
 if not (a.macro and .10<=a.macro_scale<=2):raise ValueError("macro scale outside supported range")
 c.data.ortho_scale=a.macro_scale
print("REVIEW_CAMERA",json.dumps({"organ":chosen,"focus":list(look),"bearing":a.bearing,"orthographicScaleM":c.data.ortho_scale}))
c.location=look+n*10;c.rotation_euler=(look-c.location).to_track_quat("-Z","Y").to_euler()
s.render.film_transparent=a.transparent
if a.transparent:
 g=s.objects.get("Neutral review ground")
 if g:g.hide_render=True
 s.render.image_settings.color_mode="RGBA"
s.render.filepath=str(a.png);bpy.ops.render.render(write_still=True)
