"""V2 canonical exact-stage f726 row supply plus a single inline admission entry point.

The caller owns the separately authorized, pinned, offline Blender lifecycle.
This module does not open files in Blender, select frames, save, render or export.
"""
import hashlib
import json
import math
import argparse
import sys
import time
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
CAMERA_PIN="9896c15a8944417960339a138213a0b5401a41f4b1ccea52f5eaaa6f9bc42ef9"
PRE="5a8c17076b3ab46d4a62a3c04550a083f6fe1c40ee713a878396f5d16e30de8f"
SEEDS="4f2d605ca39246e17043099d0b4999dd4dbe5c8b271a727b486eea5a71986d80"
ROLE="0f7a05862b88af46395c4e084a92d63fa458dd12c0fc5e9d3728320398c69734"
HIDE="2a8b93907d07ad742efef99db9f8404a7ba6b558d7836a58444a6f0fbd72570c"
F420_HELPER="1f287cf883ff8776dbf17eb58da959ebbd033227d72e2a3b1cef3caa924617cc"
FIBRE="3e7093e5776e0f56b91c89eb69a8685de38e1a2363b002fdf56be881c36fc9e1"
CARRIER="a6f6d32e8926d4414e96d4568fc6c33d831017183f2054194044f3895e12c980"
SWEEP="Sweep · hide this for transparent film"
SCENE="Ochiba • Japanese wisteria"
GEOMETRY={"MESH","CURVE","SURFACE","FONT","META","VOLUME","CURVES","POINTCLOUD","GPENCIL","GREASEPENCIL"}
NONGEOMETRY={"EMPTY","CAMERA","LIGHT","LIGHT_PROBE","ARMATURE","LATTICE","SPEAKER"}
SHOULDERS={f"Shoulder {i} · support pivot":i for i in range(6)}
TYPE={"Mesh":"MESH","Curve":"CURVE"}
ALLOWED={"leaf","wood","other_source_shoulder","cedar_tether","fieldstone_support","nebari_root","nebari_healed_cut","shoot","bird",
         "seasonal_organ","extension_terminal_leaf","stem_axil","return_cane","return_cane_pinna","aerial_runner","training_cut_mark",
         "young_training_lateral","extension_leader","extension_tip_spur","extension_tip_midrib","extension_callus",
         "runner_axillary_bud","callused_spur","shed_petal","spent_corolla","studio_only"}
class Hold(RuntimeError):
    pass

def need(ok,why):
    if not ok:raise Hold(why)

def sha(b):return hashlib.sha256(b).hexdigest()

def pin(path, hexdigest, limit, n=None):
    p=Path(path)
    need(p.is_file() and not p.is_symlink(),"Required immutable witness unavailable: "+p.name)
    with p.open("rb") as fp:b=fp.read(limit+1)
    need(0<len(b)<=limit and (n is None or len(b)==n) and sha(b)==hexdigest,
         "Wrong exact immutable witness: "+p.name)
    return b

def checked_module(path,hexdigest,limit,name):
    # Execute the checked bytes themselves, never reopen the module by path.
    b=pin(path,hexdigest,limit)
    ns={"__file__":str(Path(path)),"__name__":name}
    exec(compile(b,str(path),"exec"),ns)
    return ns

def verify_fibre_inputs(folder):
    folder=Path(folder)
    target=folder/"capture_wisteria_whole_profile_f420_self_component_exact.py"
    pin(target,F420_HELPER,32*1024,31380)
    pin(folder/"f420-authored-carrier-closure.json",CARRIER,4096,1456)
    pin(folder/"f420-exact-fibre-source-witness.json",FIBRE,16*1024,9564)
    return target

def verify_inputs(*,role_path,seed_path,camera,hide,fibre_folder,preflight):
    """The exact entry-point source gate; never imports bpy or a runtime helper."""
    # Independent binding of both v2 inputs and camera before interpreting the versioned code.
    pin(role_path,ROLE,5*2**20,4808907)
    pin(hide,HIDE,512*1024,350086)
    pin(camera,CAMERA_PIN,4096,1457)
    pre=checked_module(preflight,PRE,48*1024,"wisteria_exact_original_f726_v2_admission")
    flower,support,_,drivers,_=pre["load_sidecars"](role_path,camera,hide)
    seed=json.loads(pin(seed_path,SEEDS,2*2**20,1080992))
    need(seed["master_sha256"]==MASTER and len(seed["rows"])==3074,"Wrong immutable source identity seeds")
    verify_fibre_inputs(fibre_folder)
    # Independent support seed agreement, not support classification based on a prefix.
    for n,e in support.items():
        r=seed["rows"].get(n)
        need(r is not None and r["geometry"]==e["geometry_id"][1]
             and r["parent_chain"]==e["parents"] and r.get("role832",r.get("role420"))==e["role"],
             "Original support independent identity seed changed: "+n)
    return pre,flower,support,drivers,seed["rows"]

def identity(x):
    need(x is not None and x.library is None and x.override_library is None,"Original object is linked/overridden")
    return x.name_full

def matrix(m):
    a=[float(v) for row in m for v in row]
    need(len(a)==16 and all(math.isfinite(v) for v in a),"Nonfinite original transform")
    return a

def parents(orig):
    pp=[];x=orig.parent
    while x:
        n=identity(x);need(n not in pp and len(pp)<32,"Broken original parent lineage")
        pp.append(n);x=x.parent
    return pp

def active_index(layer):
    """One pass over original active layer collections, no per-owner tree walk."""
    out={};visit_count=0
    def visit(l,chain,seen):
        nonlocal visit_count
        c=l.collection;n=c.name
        addr=c.as_pointer()
        need(addr not in seen and len(chain)<32 and c.library is None,"Unbound original collection path")
        if l.exclude or l.hide_viewport or c.hide_render or c.hide_viewport:return
        pp=[*chain,n]
        for item in c.objects:
            visit_count+=1
            need(visit_count<=50000,"Original active collection index limit")
            out.setdefault(item.as_pointer(),[]).append(pp)
        for child in l.children:visit(child,pp,seen|{addr})
    visit(layer.layer_collection,[],set())
    return out

def natural_scope(orig,paths,scene,raw,seed,pp):
    name=identity(orig);scene_owned=scene.objects.get(name)
    need(scene_owned is not None and scene_owned.as_pointer()==orig.as_pointer() and orig.data is not None
         and orig.data.library is None,"Active row is not a local original scene object: "+name)
    choices=paths.get(orig.as_pointer(),[])
    need(len(choices)==1,"No unique active original direct collection route: "+name)
    if raw is not None:
        collection=raw.get("exact_direct_scene_collection",raw.get("path"))
        ge=raw.get("geometry")
        dtype="MESH"
        if ge is None:
            gt,ge=raw["geometry_id"];dtype=TYPE[gt]
        need(choices[0]==collection and orig.type==dtype and orig.data.name_full==ge and pp==raw.get("parent_chain",raw.get("parents")),
             "Archived f726 original geometry or ancestry changed: "+name)
        return raw["role"],choices[0]
    need(seed is not None,"Active original non-floral owner lacks authenticated source identity: "+name)
    need(orig.data.name_full==seed["geometry"] and pp==seed["parent_chain"],"Original geometry key does not match authenticated same-master identity: "+name)
    if "raw_type" in seed:
        ad=orig.animation_data; act=ad.action if ad else None
        need(orig.type==TYPE[seed["raw_type"]] and choices[0]==seed["original_direct_path"] and (act.name_full if act else None)==seed["action"]
             and bool(orig.modifiers)==seed["modifier_present"] and bool(orig.constraints)==seed["constraint_present"],
             "Original authored Object type, collection or action changed: "+name)
    else:
        need(orig.type=="MESH","Prior evaluated identity cannot admit an unproven legacy geometry type: "+name)
    k=seed.get("role832",seed.get("role420"))
    if "role420" in seed and "role832" in seed:need(seed["role420"]==seed["role832"],"Earlier/later identity role conflict")
    need(k in ALLOWED or k in {"cedar","braid"},"Unconfirmed original role: "+name+" "+str(k))
    return k,choices[0]

def load_fibre_helpers(folder,phase):
    target=verify_fibre_inputs(folder)
    # The exporter main is never run. Its functions handle the same immutable
    # original curve IDs and exact representation at the CURRENT depsgraph.
    lib=checked_module(target,F420_HELPER,32*1024,"wisteria_original_fibre_helpers")
    lib["hardware_component"].__globals__["phase"] = lambda _f,k,**kw: phase(k,**kw) if phase else None
    return lib,lib["read_fibre_witness"]()

def rows(*,scene,layer,dg,flower,support,seeds,fibre_folder,deadline_monotonic,phase=None):
    """Yield actual eligible f726 canonical mesh rows; ignore no unknown visible geometry."""
    need(scene.name==SCENE and scene.frame_current==726 and scene.frame_subframe==0. and dg.mode=="VIEWPORT"
         and layer.name=="ViewLayer","Wrong actual f726 original depsgraph")
    lib,fibres=load_fibre_helpers(fibre_folder,phase)
    direct_paths=active_index(layer)
    hits=set();canonical={};component={};sweep=False
    for it in dg.object_instances:
        need(time.monotonic()<deadline_monotonic,"Canonical f726 traversal deadline")
        o=it.object
        if not it.show_self or not o.visible_camera or o.hide_render:continue
        if o.type in NONGEOMETRY:continue
        need(o.type in GEOMETRY,"Unknown visible evaluated geometry kind: "+o.type)
        orig=o.original;name=identity(orig); pp=parents(orig)
        carrier=identity(it.parent.original) if it.is_instance and it.parent is not None else None
        pid=tuple(int(k) for k in it.persistent_id) if it.is_instance else None
        token=(name,carrier,pid)
        need(token not in hits and len(hits)<12000,"Duplicate or over-cap original evaluated occurrence")
        hits.add(token)
        x=flower.get(name) or support.get(name)
        category,path=natural_scope(orig,direct_paths,scene,x,seeds.get(name),pp)
        if name==SWEEP:
            need(category=="studio_only" and not it.is_instance,"Wrong original studio sweep lineage")
            sweep=True
            continue
        need(category!="studio_only","Unknown studio exclusion; no other visible geometry may be dropped")
        if it.is_instance:
            need(name in fibres and name not in component,
                 "Unproven native instance carrier/PID on original f726; no inferred aliases: "+name)
            component[name]=lib["hardware_component"](dg,it,orig,fibres[name])
            continue
        old=o;variant=None
        if name in fibres:
            o,variant=lib["exact_hardware_curve"](scene,dg,it,orig,fibres[name])
            need(name not in canonical,"Duplicate direct original hardware surface")
        else:
            need(o.type=="MESH" and orig.type=="MESH" and o.is_evaluated and not o.hide_viewport and it.particle_system is None,
                 "Unknown active geometry evaluator/particle source: "+name)
        temporary=o.type=="CURVE"
        g=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg) if temporary else o.data
        try:
            need(g is not None and g.library is None and len(g.vertices)>0 and len(g.polygons)>0,"Empty or linked native evaluated surface: "+name)
            world=it.matrix_world.copy()
            if variant is not None:
                lib["verify_fibre_evaluated_mesh"](g,old,variant,fibres[name])
                canonical[name]=dict(iterator_type=variant,canonical_type=o.type,geometry_sha256=lib["exact_mesh_fingerprint"](g,name),
                    world_matrix_f32_sha256=sha(lib["world_f32"](world)))
            material=[lib["material"](m) for m in o.material_slots]
            need(material and all(m["original"] is None or len(m["linear_preview_rgba"])==4 and all(math.isfinite(j) for j in m["linear_preview_rgba"])
                                  for m in material),"Unbound/nonfinite actual actor slot")
            sh=next((SHOULDERS[c] for c in pp if c in SHOULDERS),None)
            row=dict(original_owner=name,instance_carrier=None,persistent_id=None,original_parent_chain=pp,category=category,
                     shoulder=sh,matrix_world=matrix(world),object_color=list(o.color),effective_slots=material,original_direct_collection=path)
            yield token,row,orig,world,g,None if temporary else g.as_pointer()
        finally:
            if temporary:o.to_mesh_clear()
    # No f420 gap/load-contact tests are applied to any f726 geometry.
    need(sweep,"Missing original studio-only sweep for first-hit evidence")
    need(canonical.keys()==component.keys(),"Visible canonical curve and native self-component sets differ")
    for n in canonical:
        need(canonical[n]["geometry_sha256"]==component[n]["geometry_sha256"]
             and canonical[n]["world_matrix_f32_sha256"]==component[n]["world_matrix_f32_sha256"],
             "Native evaluated f726 fibre representation not bit-equal: "+n)
        component[n]["shared_placement_verified"]=True
    return canonical,component

def admit_bound(*,bp,scene,layer,dg,master,role_path,seed_path,camera,hide,fibre_folder,preflight,deadline_monotonic,phase=None):
    pre,flower,support,_,seeds=verify_inputs(role_path=role_path,seed_path=seed_path,camera=camera,hide=hide,
                                           fibre_folder=fibre_folder,preflight=preflight)
    row_stream=rows(scene=scene,layer=layer,dg=dg,flower=flower,support=support,seeds=seeds,
                    fibre_folder=fibre_folder,deadline_monotonic=deadline_monotonic,phase=phase)
    return pre["admit"](bp=bp,scene=scene,layer=layer,dg=dg,bound_rows=row_stream,master=master,
          roles=role_path,camera=camera,hide=hide,deadline_monotonic=deadline_monotonic,phase=phase)

def main(argv=None):
    parser=argparse.ArgumentParser(description="Read-only exact f726 v2 source review. Native evaluation is not a CLI mode.")
    for k in ("master","roles","hide","camera","seeds","fibre-folder","preflight"):
        parser.add_argument("--"+k,type=Path,required=True)
    a=parser.parse_args(argv)
    try:
        p,b,s,d,se=verify_inputs(role_path=a.roles,seed_path=a.seeds,camera=a.camera,hide=a.hide,
                                fibre_folder=a.fibre_folder,preflight=a.preflight)
        need(a.master.stat().st_size==104719949 and p["digest"](a.master,104719949)==MASTER,
             "Wrong exact original compressed master")
        need("bpy" not in sys.modules and "mathutils" not in sys.modules,"source review must be plain Python")
    except (OSError,ValueError,KeyError,TypeError,IndexError,RuntimeError) as exc:
        parser.exit(2,"source inputs held: "+str(exc)+"\n")
    print(json.dumps(dict(schema="wisteria.r10.f726-input-review.v2",frame=726,
                          original_saved_florets=sum(r["role"]=="floret" for r in b.values()),
                          original_saved_axes=sum(r["role"]=="raceme_axis" for r in b.values()),
                          original_supported_objects=len(s),stored_translation_closures=len(d),nonfloral_seeds=len(se),
                          master_sha256=MASTER,roster_sha256=ROLE,hide_sha256=HIDE,
                          source_verified=True,blender_run=False,native_visibility_verified=False),sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
