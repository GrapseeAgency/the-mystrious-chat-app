"""Optional landscape lens for Yoshino, from the published living-geometry fit.

Without Blender: python yoshino_card_lens.py -- plan published-fit.json
With Blender 4.3.2: blender -b --factory-startup --disable-autoexec exact-R11.blend --python \
  yoshino_card_lens.py -- author published-fit.json derivative.blend

The derivative retains the original active lens, frame and resolution. Select
the new camera and 360 x 168 together only in a separate render invocation.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

FIT_SHA = "898c1390cdc63574b13cc04ea433d29ee6bcb504203c58feb57957d22941082d"
R10_SHA = "8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"
R11_SHA = "ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
SOURCE_REF = "de99044a1c75586aca59c974a468fbee33e2e2f5"
FIT_PATH = "assets/tree-birds/tree/reconstruction/r10/blossom/Study/Profile-AgeFit/profile-native-living-agefit-calibrated.json"
RENDER_SIZE = (360, 168)
RATIO = RENDER_SIZE[0] / RENDER_SIZE[1]
ROOT = (.5, .13)
SAFE = (.055, .055, .945, .945)
PORTRAIT_WIDTH, PORTRAIT_HEIGHT = 390, 844
PORTRAIT_SCALE = 6.639999866485596
ADULT = 1180
EARLIEST_FIELD = 2.10
PADDING = 1.09
CAM = "Yoshino | Landscape card companion 360x168"
GROUP = "Yoshino | Optional landscape card optics"
ORIGINAL_CAM = "Profile | 390 × 844"
OTHER_OPTION = "Yoshino | Age-fit portrait companion"

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def require(condition, problem):
    if not condition:
        raise ValueError(problem)

def read_fit(p):
    require(sha(p) == FIT_SHA, "Wrong published calibration bytes")
    data = json.loads(p.read_bytes())
    require(data["master_sha256"] == R10_SHA
            and data["anchor_image_uv"] == [.5,.08575]
            and not data["failing_held_margin"]
            and not data["failing_any_height_readability"], "Native calibration identity")
    return data

def measured(data):
    samples = []
    for row in data["individual_pose_coverage"]:
        # The published 'tested_original_crown' rect is expressed in the
        # calibrated portrait camera. Its eval scale undoes that projection.
        f = row["frame"]
        s = row["scale_factor"] * PORTRAIT_SCALE
        rect = row["tested_original_crown"]
        lo, hi = rect["lo"], rect["hi"]
        def point(p):
            return ((p[0] - data["anchor_image_uv"][0]) * s * PORTRAIT_WIDTH/PORTRAIT_HEIGHT,
                    (p[1] - data["anchor_image_uv"][1]) * s)
        a, b = point(lo), point(hi)
        require(all(math.isfinite(z) for z in (*a,*b,s)) and s > 0
                and a[0] < b[0] and a[1] < b[1], f"Nonfinite/degenerate pose {f}")
        samples.append({"frame":f,"split":row["split"],"a":a,"b":b,
                        "portrait_height_px":rect["height_px"]})
    require(len(samples) == 23
            and len({r["frame"] for r in samples}) == 23
            and all(a["frame"] < b["frame"] for a,b in zip(samples,samples[1:])),
            "Wrong native sample set")
    require(tuple(sum(r["split"] == n for r in samples) for n in
                  ("train","held","composition-calibration")) == (12,10,1),
            "Wrong native training/holdout assignment")
    return samples

def need(row):
    a,b=row["a"],row["b"]
    return max(-a[0]/((ROOT[0]-SAFE[0])*RATIO),
               b[0]/((SAFE[2]-ROOT[0])*RATIO),
               -a[1]/(ROOT[1]-SAFE[1]), b[1]/(SAFE[3]-ROOT[1]))

def field_at(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a <= f <= b:
            u=(f-a)/(b-a); smooth=u*u*(3-2*u)
            return x + (y-x)*smooth
    raise AssertionError(f)

def train(samples):
    train=[r for r in samples if r["split"]=="train"]
    adult=max(PADDING*need(r) for r in train if r["frame"]>=ADULT)
    keys=[]; h=EARLIEST_FIELD
    for r in train:
        f=r["frame"]
        if f>=ADULT: break
        h=max(h,PADDING*need(r))
        require(h<=adult,"Growing field would shrink at the adult join")
        keys.append((f,h))
    return keys+[(ADULT,adult)]

def project(p,h):
    return (ROOT[0]+p[0]/(h*RATIO),ROOT[1]+p[1]/h)

def gates(samples,keys):
    tested=[]
    for row in samples:
        f=row["frame"]; h=field_at(keys,f)
        lo,hi=project(row["a"],h),project(row["b"],h)
        margin=min((lo[0]-SAFE[0])*360,(lo[1]-SAFE[1])*168,
                   (SAFE[2]-hi[0])*360,(SAFE[3]-hi[1])*168)
        height=(hi[1]-lo[1])*168
        require(margin >= 0 and height >= 70, f"f{f}: {margin=:.5f}, {height=:.5f}")
        tested.append({"f":f,"split":row["split"],"projected_uv":[lo,hi],
                       "living_aabb_height_px":height,
                       "portrait_contain_height_px":row["portrait_height_px"]*168/844,
                       "margin_inside_safe_px":margin})
    first,last=keys[0][0],samples[-1]["frame"]
    fields=[field_at(keys,f/2) for f in range(first*2,last*2+1)]
    require(all(b>=a for a,b in zip(fields,fields[1:])), "Zoom reverses")
    require(max(abs(b/a-1) for a,b in zip(fields,fields[2:])) < .012, "Zoom step exceeds 1.2%")
    require(all(v==keys[-1][1] for f,v in enumerate(fields,start=first*2) if f>=ADULT*2),
            "Mature camera must not zoom with seasons")
    return tested

def plan(path):
    samples=measured(read_fit(path));keys=train(samples);rows=gates(samples,keys)
    return {"crop":"Projective geometry only; no rendered or app view.",
            "rect_px":RENDER_SIZE,"camera_name":CAM,"root_uv_bottom_left":ROOT,"safe_uv":SAFE,
            "fit_sha256":FIT_SHA,"fit_ref":SOURCE_REF,"fit_path":FIT_PATH,
            "optional_master_pin_sha256":R11_SHA,"mature_lock_frame":ADULT,
            "vertical_field_m_keys":keys,"poses":rows},samples

def install_optics(o,c,q,root,depth,keys):
    from mathutils import Vector
    require(c.clip_start < -depth < c.clip_end, "Root falls behind near/far clip")
    c.sensor_fit="HORIZONTAL";c.shift_x=0;c.shift_y=0
    c.dof.use_dof=False
    o.rotation_mode="QUATERNION";o.rotation_quaternion=q
    for f,h in keys:
        c.ortho_scale=h*RATIO
        pos=((.5-ROOT[0])*h*RATIO,(.5-ROOT[1])*h,-depth)
        o.location=root+q@Vector(pos)
        require(c.keyframe_insert(data_path="ortho_scale",frame=f)
                and o.keyframe_insert(data_path="location",frame=f),"Native camera keys")
    for owner in (o,c):
        for curve in owner.animation_data.action.fcurves:
            pts=list(curve.keyframe_points)
            for i,k in enumerate(pts):
                x,y=k.co
                left=(x-pts[i-1].co.x)/3 if i else 1/3
                right=(pts[i+1].co.x-x)/3 if i+1<len(pts) else 1/3
                k.interpolation="BEZIER"
                k.handle_left_type=k.handle_right_type="FREE"
                k.handle_left=(x-left,y);k.handle_right=(x+right,y)
            curve.update()

def camera_only_projection(o, q, root, depth, keys, samples):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    review=bpy.data.scenes.new("Temporary camera-only geometry gate")
    old_window=bpy.context.window.scene
    try:
        review.collection.objects.link(o);review.camera=o
        review.render.resolution_x,review.render.resolution_y=RENDER_SIZE
        review.render.resolution_percentage=100
        review.render.pixel_aspect_x=review.render.pixel_aspect_y=1
        bpy.context.window.scene=review
        for row in samples:
            f=row["frame"]; review.frame_set(f); bpy.context.view_layer.update()
            e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            root_uv=world_to_camera_view(review,e,root)
            require(max(abs(a-b) for a,b in zip(root_uv[:2],ROOT))<2e-6
                    and abs(root_uv.z+depth)<1e-5
                    and e.data.clip_start < root_uv.z < e.data.clip_end,
                    f"Native anchor or root depth drift at {f}")
            for pt in (row["a"],row["b"]):
                # Synthetic plane witnesses reproduce the trusted asymmetric XY
                # bounds. They say nothing about real geometry nearest/farthest.
                w=root+q@Vector((*pt,0.))
                actual=world_to_camera_view(review,e,w)
                expected=project(pt,field_at(keys,f))
                require(max(abs(a-b) for a,b in zip(actual[:2],expected))<3e-6
                        and abs(actual.z+depth)<1e-5,
                        f"Native plane-projected bounds differ at {f}")
            # One point on each side of the near plane checks depth orientation.
            for factor,in_front in ((.9,False),(1.1,True)):
                position=e.matrix_world @ Vector((.017,-.021,-factor*e.data.clip_start))
                d=world_to_camera_view(review,e,position).z
                require((e.data.clip_start < d < e.data.clip_end)==in_front,
                        f"Depth classification differs at {f}")
    finally:
        bpy.context.window.scene=old_window;bpy.data.scenes.remove(review)

def native_author(fit,out):
    import bpy
    from mathutils import Vector
    source=Path(bpy.data.filepath)
    require(bpy.app.version==(4,3,2) and source.stat().st_size==89299148
            and sha(source)==R11_SHA,"Require exact published R11 stock 4.3.2")
    require(out.suffix==".blend" and not out.exists(),"A separate new .blend output is required")
    p,samples=plan(fit);keys=p["vertical_field_m_keys"]
    s=bpy.data.scenes["Fork / Portrait"];original=s.camera
    require(original.name==ORIGINAL_CAM and OTHER_OPTION in s.objects
            and not original.animation_data and not original.data.animation_data
            and s.objects["Icosphere"].hide_render and original.data.type=="ORTHO",
            "R11 camera or helper state differs")
    require(CAM not in bpy.data.objects and GROUP not in bpy.data.collections,
            "Additive camera names already exist")
    r=s.render; world=s.world; playhead=(s.frame_current,s.frame_subframe)
    resolution=(r.resolution_x,r.resolution_y,r.resolution_percentage,r.pixel_aspect_x,r.pixel_aspect_y)
    require(resolution==(780,1688,50,1,1) and not r.use_border,
            "Original Profile render window differs")
    objects=set(s.objects.keys())
    marks=[(m.name,m.frame,m.camera) for m in s.timeline_markers]
    require(not any(row[-1] for row in marks),"Original camera markers override optics")
    original_matrix=original.matrix_world.copy()
    root=Vector((0.,0.,0.)); q=original_matrix.to_quaternion()
    depth=(q.inverted() @ (root-original_matrix.translation)).z
    # Fail closed on any retained library or uncompensated external paths.
    # A weak reuse origin equal to the verified source doesn't load another file.
    require(not bpy.data.libraries and
            all(Path(p).resolve()==source.resolve()
                for p in bpy.utils.blend_paths(absolute=True, packed=False, local=False)),
            "External/linked source requires a separate portability review")
    c=original.data.copy(); c.name=CAM
    o=bpy.data.objects.new(CAM,c)
    o["review_resolution_xy"]=RENDER_SIZE
    o["selection_warning"]="Explicitly select camera and 360x168 together in a separate render invocation."
    o["living_geometry_fit_sha256"]=FIT_SHA
    coll=bpy.data.collections.new(GROUP);s.collection.children.link(coll);coll.objects.link(o)
    install_optics(o,c,q,root,depth,keys)
    camera_only_projection(o,q,root,depth,keys,samples)
    require(s.camera==original and original.matrix_world==original_matrix and s.world==world
            and playhead==(s.frame_current,s.frame_subframe)
            and (r.resolution_x,r.resolution_y,r.resolution_percentage,r.pixel_aspect_x,r.pixel_aspect_y)==resolution
            and [(m.name,m.frame,m.camera) for m in s.timeline_markers]==marks
            and set(s.objects.keys())==objects|{CAM} and sha(source)==R11_SHA,
            "Original master/camera/render state changed")
    bpy.context.preferences.filepaths.save_version=0
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,
                                               copy=True,relative_remap=True)=={"FINISHED"} and
            Path(bpy.data.filepath)==source and sha(source)==R11_SHA,"Derivative save/original preservation failed")
    print(json.dumps({"exact_derivative_sha256":sha(out),"derivative_bytes":out.stat().st_size,
                      "native_geometry_only_gate":23,"master_unchanged":True},sort_keys=True))

def main(a):
    if len(a)==2 and a[0]=="plan":
        p,_=plan(Path(a[1]));print(json.dumps(p,sort_keys=True,indent=2))
    elif len(a)==3 and a[0]=="author":
        native_author(Path(a[1]),Path(a[2]))
    else:
        raise SystemExit("Usage: -- plan pinned-fit.json OR -- author pinned-fit.json separate.blend")

if __name__=="__main__":
    i=sys.argv.index("--")+1 if "--" in sys.argv else 1
    main(sys.argv[i:])
