"""One optional exact-profile age-fit camera. Save only after held and native optics pass."""
from hashlib import file_digest
import json
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

PIN="8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"
CAM="Yoshino | Age-fit portrait companion"
GROUP="Yoshino | Optional age-fit profile study"
ORIGIN=Vector((0.,0.,0.))

def sha(path):
    with path.open("rb") as f:return file_digest(f,'sha256').hexdigest()

def lens_bezier(owner):
    assert owner.animation_data and owner.animation_data.action
    for c in owner.animation_data.action.fcurves:
        k=list(c.keyframe_points)
        for i,p in enumerate(k):
            x,y=p.co
            l=(x-k[i-1].co.x)/3. if i>0 else 1./3.
            r=(k[i+1].co.x-x)/3. if i+1<len(k) else 1./3.
            p.interpolation="BEZIER"
            p.handle_left_type="FREE";p.handle_right_type="FREE"
            p.handle_left=(x-l,y);p.handle_right=(x+r,y)
        c.update()

def curve(owner,path,index=0):
    c,=[q for q in owner.animation_data.action.fcurves if q.data_path==path and q.array_index==index]
    return c

def go(geometry,plan,save,receipt):
    source=Path(bpy.data.filepath)
    assert sha(source)==PIN and bpy.app.version==(4,3,2)
    assert save.suffix==".blend" and not save.exists() and not receipt.exists()
    cov=json.loads(geometry.read_text());fit=json.loads(plan.read_text())
    assert fit["master_sha256"]==PIN==cov["source_sha256"] and fit["source_geometry_receipt_sha256"]==sha(geometry)
    assert not fit["failing_held_margin"] and not fit["failing_any_height_readability"]
    assert fit["training_geometry_rows"]==12 and fit["held_geometry_rows"]==10 and fit["separate_composition_calibration_frame"]==52
    S=bpy.data.scenes["Fork / Portrait"]
    assert bpy.context.window.scene==S and S.camera.name=="Profile | 390 × 844"
    old=S.camera; T=old.matrix_world.copy(); W=S.world
    original_objects=set(S.objects.keys());assert CAM not in bpy.data.objects and GROUP not in bpy.data.collections
    marker=[(m.frame,m.name,m.camera.name if m.camera else None) for m in S.timeline_markers]
    saved_playhead=(S.frame_current,S.frame_subframe)
    root=world_to_camera_view(S,old,ORIGIN)
    assert all(abs(a-b)<1e-5 for a,b in zip(root[:2],cov["native_samples"][0]["world_origin_uv"],strict=True))
    frame=old.data.view_frame(scene=S)
    w=max(p.x for p in frame)-min(p.x for p in frame);h=max(p.y for p in frame)-min(p.y for p in frame)
    Q=T.to_quaternion();axis=Q@Vector((0.,0.,-1.))
    right=Q@Vector((1.,0.,0.)); up=Q@Vector((0.,1.,0.))
    x,y=fit["anchor_image_uv"]
    c=old.data.copy();c.name=CAM
    o=bpy.data.objects.new(CAM,c)
    group=bpy.data.collections.new(GROUP)
    S.collection.children.link(group);group.objects.link(o)
    o.rotation_euler=Q.to_euler()
    o["purpose"]="Optional age-fit 390 × 844 diagnostic companion, original camera remains active"
    o["anchored_world_xyz_m"]=(0.,0.,0.)
    o["source_coverage_receipt_sha256"]=sha(geometry)
    o["held_frame_count"]=10
    key_rows=fit["optional_ortho_age_scale_factor_keys"]
    a,b=key_rows[0][0],key_rows[-1][0]
    for f,s in key_rows:
        c.ortho_scale=old.data.ortho_scale*s
        dx=w*((root.x-.5)-s*(x-.5))
        dy=h*((root.y-.5)-s*(y-.5))
        o.location=T.translation+right*dx+up*dy
        assert c.keyframe_insert(data_path="ortho_scale",frame=f)
        assert o.keyframe_insert(data_path="location",frame=f)
    lens_bezier(c);lens_bezier(o)
    lens=curve(c,"ortho_scale")
    ratios=[float(lens.evaluate(f/2.))/old.data.ortho_scale for f in range(a*2,b*2+1)]
    max_step=max(abs(z/t-1.) for z,t in zip(ratios[2:],ratios,strict=False))
    assert max_step<.045
    assert all(v>=u-1e-5 for u,v in zip(ratios,ratios[1:]))
    # Check real Blender orthographic projections without re-evaluating the
    # whole living dependency graph. This scene contains only the optional
    # camera and is deleted before the output is saved.
    review=bpy.data.scenes.new("Temporary agefit camera-only precision check")
    review.collection.objects.link(o);review.camera=o
    r=review.render;sr=S.render
    r.resolution_x,r.resolution_y,r.resolution_percentage=sr.resolution_x,sr.resolution_y,sr.resolution_percentage
    r.pixel_aspect_x,r.pixel_aspect_y=sr.pixel_aspect_x,sr.pixel_aspect_y
    bpy.context.window.scene=review
    records=[]
    for sample in cov["native_samples"]:
        f=sample["frame"];review.frame_set(f);bpy.context.view_layer.update()
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        assert ((ev.matrix_world.to_quaternion()@Vector((0.,0.,-1.)))-axis).length<2e-6
        root_check=world_to_camera_view(review,ev,ORIGIN)
        assert max(abs(root_check.x-x),abs(root_check.y-y))<1e-5
        old_root=sample["world_origin_uv"]
        vv=[]
        for bound in ("uv_min","uv_max"):
            u,v=sample[bound]
            witness=ORIGIN+right*((u-old_root[0])*w)+up*((v-old_root[1])*h)
            true_uv=world_to_camera_view(review,ev,witness)
            vv.append([true_uv.x,true_uv.y])
        lo,hi=vv
        margin=min(lo[0]-.055,lo[1]-.060,.945-hi[0],.945-hi[1])
        size=[(hi[0]-lo[0])*390.,(hi[1]-lo[1])*844.]
        assert margin>=-2e-5 and size[1]>=135.,(f,margin,size)
        records.append({"frame":f,"split":"composition-calibration" if f==52 else sample["split"],"margin":margin,"crown_size_px":size,
                        "root_uv":[root_check.x,root_check.y],"camera_optical_scale":ev.data.ortho_scale})
    bpy.context.window.scene=S
    bpy.data.scenes.remove(review)
    S.frame_set(saved_playhead[0],subframe=saved_playhead[1])
    assert S.camera==old and S.world==W and old.matrix_world==T
    assert marker==[(m.frame,m.name,m.camera.name if m.camera else None) for m in S.timeline_markers]
    assert set(S.objects.keys())==original_objects|{CAM}
    assert sha(source)==PIN
    bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(save.resolve()),compress=True)=={"FINISHED"}
    with receipt.open("x",encoding="utf-8") as f:
        json.dump({"source_profile_sha256":PIN,"exact_source_preserved":True,
             "optional_separate_camera":CAM,"original_active_camera_retained":old.name,"original_world_and_all_camera_markers_preserved":True,
             "original_objects_and_plant_unchanged":True,"fixed_world_root_anchor":[0,0,0],
             "unmodified_verified_rig_helper_not_fitted":cov.get("separate_object_excluded_from_fit_but_never_edited"),
             "actual_camera_optics_probe":records,"source_full_geometry_receipt_sha256":sha(geometry),
             "training_fit_plan_sha256":sha(plan),"separate_composition_calibration_frame":52,
             "unedited_gizmo_overlap_projection_not_pixels":fit["separate_unedited_helper_projection_only_not_rendered_pixels"],"one_frame_max_relative_zoom":max_step,
             "new_master_sha256":sha(save),"new_master_bytes":save.stat().st_size,
             "scope":"Optional portrait camera against 23 sampled native living-crown envelopes, plant and actual skin only; unmodified importer bone gizmo excluded. Not the whole rendered picture, a whole animation guarantee, hero shot, app or released master."},f,sort_keys=True,indent=2)
    print("YOSHINO_OPTIONAL_PROFILE_AGEFIT_NATIVE_OK",len(records),sha(save),save.stat().st_size,flush=True)

if __name__=="__main__":go(*map(Path,sys.argv[sys.argv.index("--")+1:]))
