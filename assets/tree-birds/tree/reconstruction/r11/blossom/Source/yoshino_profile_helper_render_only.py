"""Separate Yoshino Profile scratch derivative: hide only the proven gizmo from render."""
from array import array
from hashlib import file_digest,sha256
import json
from pathlib import Path
import sys
import bpy

PUBLISHED="8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"
AGEFIT="baceea08265aa4cd4610444d6b6c0a2184dcb474f199c82e936a5aef6b0429c7"
DEFECT="c9af7500503c74e8d21c73b631a83a29ff804984873011b818b853a3ccf2897a"
COMPANION="Yoshino | Age-fit portrait companion"
OPTIONAL_COLL="Yoshino | Optional age-fit profile study"
DEFAULT="Profile | 390 × 844"
HELPER="Icosphere"
SKIN="Articulated Common chaffinch"
RIG="BirdAsset"
MOUNT_PREFIX="Ordinary chaffinch | verified Yoshino branch seat"
FRAMES=(203,1385,1498,1545)
PROTECTED_BARK=("TRUNK",*(f"B{i:02}" for i in range(1,9)),"Yoshino R9 | Living outer lateral")
def sha(p):
    with p.open('rb') as f:return file_digest(f,"sha256").hexdigest()
def freeze(x):
    if x is None or isinstance(x,(int,str,float,bool)):return x
    if isinstance(x,bpy.types.ID):return [x.bl_rna.identifier,x.name]
    try:return [freeze(v) for v in x]
    except TypeError:return str(x)
def sig(x):
    return sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def raw_rows(seq,field,n,code='f'):
    data=array(code,[0])*(len(seq)*n);seq.foreach_get(field,data)
    return sha256(data).hexdigest()
def dims(R):return [R.resolution_x,R.resolution_y,R.resolution_percentage,R.pixel_aspect_x,R.pixel_aspect_y]
def mesh(m):
    shape=None
    if m.shape_keys:
        k=m.shape_keys
        shape={p.name:[p.relative_key.name if p.relative_key else None,p.slider_min,p.slider_max,
                 raw_rows(p.data,"co",3)] for p in k.key_blocks}
    return {"name":m.name,"verts":[len(m.vertices),raw_rows(m.vertices,"co",3)],
            "edges":[len(m.edges),raw_rows(m.edges,"vertices",2,'i')],
            "corner_vertex":[len(m.loops),raw_rows(m.loops,"vertex_index",1,'i')],
            "polygons":[len(m.polygons),*[raw_rows(m.polygons,k,1,'i') for k in ("loop_start","loop_total","material_index")]],
            "mat_slots":[name(a) for a in m.materials],"shape_keys":shape}
def name(d):return d.name if d else None
def fcurves(cs):
    return [[f.data_path,f.array_index,f.extrapolation,f.mute,
          [[freeze(k.co),freeze(k.handle_left),freeze(k.handle_right),k.handle_left_type,k.handle_right_type,k.interpolation,k.easing]
            for k in f.keyframe_points]] for f in cs]
def anim(o):
    d=o.animation_data
    if not d:return None
    drivers=[]
    for f in d.drivers:
        dr=f.driver
        drivers.append([f.data_path,f.array_index,dr.type,dr.expression,[[v.name,v.type,
              [[name(t.id),t.data_path,t.bone_target,t.transform_type,t.transform_space] for t in v.targets]]
              for v in dr.variables]])
    return [name(d.action),drivers,[[t.name,t.mute,[[s.name,name(s.action),s.frame_start,s.frame_end] for s in t.strips]] for t in d.nla_tracks]]
def authored_visibility(o):
    return [o.hide_render,o.hide_viewport,o.visible_camera,o.visible_diffuse,o.visible_glossy,o.visible_transmission,o.visible_shadow]
def transform(o):
    return [freeze(o.location),o.rotation_mode,freeze(o.rotation_euler),freeze(o.rotation_quaternion),
            freeze(o.scale),name(o.parent),o.parent_type,o.parent_bone,freeze(o.matrix_parent_inverse)]
def cameradata(c):
    return [c.type,c.ortho_scale,c.lens,c.clip_start,c.clip_end,c.sensor_fit,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y]
def collection_keys(s):
    keys={}
    def go(c):
        keys[c.name]=[c.hide_viewport,c.hide_render,sorted(x.name for x in c.children if x.name!=OPTIONAL_COLL),
                       sorted(x.name for x in c.objects if x.name!=COMPANION)]
        for n in c.children:
            if n.name!=OPTIONAL_COLL:go(n)
    go(s.collection);return keys
def setup(s):
    assert bpy.context.window.scene==s and s.camera.name==DEFAULT and s.frame_current==203
    old=s.camera; h=s.objects[HELPER];bird=s.objects[SKIN];rig=s.objects[RIG]
    assert h.type=="MESH" and len(h.data.vertices)==42 and len(h.data.polygons)==80 and not h.data.materials and not h.data.shape_keys
    assert h.parent.name.startswith(MOUNT_PREFIX)
    for dependent in (rig,bird):
        q=dependent.parent
        while q and q!=h.parent:q=q.parent
        assert q==h.parent,(dependent.name,"original mount ancestry")
    assert bird.data.shape_keys and bird!=h
    assert h.visible_camera and not h.hide_viewport
    bones=sorted(b.name for b in rig.pose.bones if b.custom_shape==h)
    assert len(bones)==11 and all(h==rig.pose.bones[n].custom_shape for n in bones)
    assert len(h.users_collection)==1 and h.users_collection[0].name=="Yoshino R9 | Verified mature woodland perch"
    assert len(s.view_layers)==1 and bpy.context.view_layer.name=="ViewLayer"
    assert dims(s.render)==[780,1688,50,1.,1.]
    assert "Yoshino R10 | On the Living Lateral" not in bpy.data.objects
    return old,h,bird,rig,bones
def snapshot(s, sample=True):
    old,h,bird,rig,bones=setup(s)
    core=[];mats={};meshes={}; referenced_actions=set()
    for o in sorted(s.objects,key=lambda x:x.name):
        if o.name==COMPANION:continue
        d=o.data
        if d and o.type=="MESH" and d.name not in meshes:
            meshes[d.name]=sig(mesh(d))
        a=anim(o)
        for block in (o,d,d.shape_keys if o.type=="MESH" else None):
            if block is not None and block.animation_data:
                ad=block.animation_data
                if ad.action:referenced_actions.add(ad.action.name)
                for tr in ad.nla_tracks:
                    referenced_actions.update(x.action.name for x in tr.strips if x.action)
        core.append([o.name,o.type,name(d),transform(o),authored_visibility(o)[1:] if o==h else authored_visibility(o),a,
          [[m.name,m.type,name(getattr(m,'node_group',None)),name(getattr(m,'object',None)),m.show_viewport,m.show_render] for m in o.modifiers],
          sorted((c.name for c in o.users_collection if c.name!=OPTIONAL_COLL))])
    for n in sorted(bpy.data.materials,key=lambda x:x.name):
        t=n.node_tree
        mats[n.name]=[freeze(n.diffuse_color),n.use_nodes,
           sorted((p.name,p.bl_idname) for p in t.nodes) if t else [],
           sorted((p.from_node.name,p.from_socket.identifier,p.to_node.name,p.to_socket.identifier) for p in t.links) if t else []]
    clock={a:sig(fcurves(bpy.data.actions[a].fcurves)) for a in sorted(referenced_actions)}
    opts=[name(s.world),s.render.engine,dims(s.render),name(s.camera),transform(old),cameradata(old.data),s.frame_current,s.frame_subframe,s.frame_start,s.frame_end,s.render.fps,
        [(v.frame,v.name,name(v.camera)) for v in s.timeline_markers],freeze(s.view_settings.view_transform),s.view_settings.exposure]
    companions=[]
    if COMPANION in s.objects:
        c=s.objects[COMPANION]
        assert c!=old and c.users_collection[0].name==OPTIONAL_COLL
        companions=[c.name,transform(c),cameradata(c.data),fcurves(c.animation_data.action.fcurves),fcurves(c.data.animation_data.action.fcurves)]
    p=[]
    if sample:
        at=s.frame_current
        for f in FRAMES:
            s.frame_set(f);L=bpy.context.view_layer;L.update();dg=bpy.context.evaluated_depsgraph_get()
            evaluated=bird.evaluated_get(dg);gizmo=h.evaluated_get(dg);r=rig.evaluated_get(dg)
            m=evaluated.to_mesh()
            try:
                p.append({"frame":f,"skin_render_visibility":authored_visibility(evaluated),"native_skin_world":freeze(evaluated.matrix_world),
                 "skin_geometry_native":sig(mesh(m)),"skin_vertex_count":len(m.vertices),
                 "rig_bone_pose":sig([[x.name,freeze(x.matrix)] for x in r.pose.bones]),
                 "mount_world":freeze(h.parent.evaluated_get(dg).matrix_world),
                 "gizmo_world":freeze(gizmo.matrix_world),"gizmo_render_hidden_in_viewport_graph":gizmo.hide_render,
                 "protected_bark_world":{k:freeze(s.objects[k].evaluated_get(dg).matrix_world) for k in PROTECTED_BARK if k in s.objects}})
            finally:evaluated.to_mesh_clear()
            print("YOSHINO_HELPER_VARIANT_NATIVE_POSE",f,p[-1]["skin_render_visibility"][0],p[-1]["skin_vertex_count"],p[-1]["gizmo_render_hidden_in_viewport_graph"],flush=True)
        s.frame_set(at);bpy.context.view_layer.update();assert s.camera==old
        assert p[0]["skin_render_visibility"][0] and any(not k["skin_render_visibility"][0] for k in p[1:]), "must actually exercise a render-valid adult feather mesh"
    return {"raw_original_scene":sig(opts),"raw_original_scene_settings":opts,
      "raw_original_object_count":len(core),"raw_original_object_manifest_sha256":sig(core),"raw_original_collection_manifest_sha256":sig(collection_keys(s)),
      "raw_mesh_count":len(meshes),"raw_mesh_manifest_sha256":sig(meshes),"raw_material_graph_manifest_sha256":sig(mats),
      "raw_referenced_action_count":len(clock),"raw_referenced_action_manifest_sha256":sig(clock),
      "raw_protected_meshes":{v:meshes[s.objects[v].data.name] for v in (*PROTECTED_BARK,SKIN,HELPER) if v in s.objects and s.objects[v].type=="MESH"},
      "optional_camera_signature":sig(companions) if companions else None,
      "helper_dedicated_hide_render":h.hide_render,"preserved_helper_bone_refs":bones,"sampled_native_poses":p}
def compare(a,b,companion=False,hide=True):
    a,b=(json.loads(json.dumps(v)) for v in (a,b))
    assert not a.pop("helper_dedicated_hide_render")
    assert b.pop("helper_dedicated_hide_render")==hide
    if companion:
        assert a.pop("optional_camera_signature") is None and b.pop("optional_camera_signature")
    for u,v in zip(a["sampled_native_poses"],b["sampled_native_poses"],strict=True):
        assert not u.pop("gizmo_render_hidden_in_viewport_graph")
        assert v.pop("gizmo_render_hidden_in_viewport_graph")==hide
    differences=[k for k in a if a[k]!=b[k]]
    assert not differences,differences
def write(p,payload):
    with p.open("x") as f:json.dump(payload,f,sort_keys=True,indent=2)
def main(mode,defect,baseline,out,*more):
    source=Path(bpy.data.filepath)
    assert bpy.app.version==(4,3,2) and sha(defect)==DEFECT
    report=json.loads(defect.read_text());assert report["frame"]==203
    assert [report["views"][v]["gizmo"]["pixel_count"] for v in ("original","optional")]==[119,23526]
    scene=bpy.data.scenes["Fork / Portrait"];bpy.context.window.scene=scene
    old,h,bird,rig,bones=setup(scene)
    assert not out.exists()
    if mode=="baseline":
        assert not more and sha(source)==PUBLISHED and not baseline.exists()
        write(baseline,snapshot(scene));return
    b=json.loads(baseline.read_text())
    if mode=="author":
        expected,=more
        assert sha(source)==AGEFIT and out.suffix==".blend" and not h.hide_render
        current=snapshot(scene);compare(b,current,companion=True,hide=False)
        h.hide_render=True
        assert h.name==HELPER and not h.hide_viewport and h.visible_camera and all(rig.pose.bones[n].custom_shape==h for n in bones)
        assert scene.camera==old and sha(source)==AGEFIT
        bpy.context.preferences.filepaths.save_version=0
        assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)=={"FINISHED"}
        write(expected,{"published_source":PUBLISHED,"unchanged_unsafe_optional_scratch_source":AGEFIT,"candidate_out_sha256":sha(out),
            "candidate_bytes":out.stat().st_size,"native_unchanged_before_single_hide_and_after_cold_expected":current,
            "single_edit":"Icosphere.hide_render: False → True only; original/default camera remains active.", "exact_prior_f203_report":DEFECT,
            "no_render":True,"not_public":True})
    elif mode=="cold":
        expected,=more;e=json.loads(expected.read_text())
        assert sha(source)==e["candidate_out_sha256"] and source.stat().st_size==e["candidate_bytes"]
        assert h.hide_render and scene.camera==old
        fixed=snapshot(scene);compare(b,fixed,companion=True);compare(e["native_unchanged_before_single_hide_and_after_cold_expected"],fixed)
        write(out,{"exact_cold_verified_candidate_sha256":sha(source),"candidate_bytes":source.stat().st_size,"exact_prior_f203_report":DEFECT,
            "native_pose_and_raw_data_invariants":fixed,
            "scope":"Single scoped render exclusion, not tested by a post-fix native camera RGB or ID render. No app, artwork, published master or release claim."})
        print("YOSHINO_PROFILE_HELPER_ONLY_COLD_OK",sha(source),source.stat().st_size,flush=True)
if __name__=="__main__":
    argv=sys.argv[sys.argv.index("--")+1:]; main(argv[0],*map(Path,argv[1:]))
