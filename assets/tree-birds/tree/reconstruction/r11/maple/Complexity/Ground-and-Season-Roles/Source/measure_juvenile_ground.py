"""No-save actual Maple R11 litter/ground witness at inherited dates."""
from collections import Counter,defaultdict
from hashlib import file_digest,sha256
import json,math
from pathlib import Path
import sys,time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ARCHIVE="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
COMMIT="5593abf167cb595431aa0c5a9ca3071004fd7b8c"
SCENE="Maple | Between the Lobes"
LEDGER="Maple | Staying with the Moss · Edit ledger"
PALETTE="21 | In the litter · nineteen folded fans"
DRY="Windrows | a winter on the lawn"
FRAMES=(844,)
GROUND={
  "soil":("Unbroken soil, distant woodland blur",),
  "moss":("Garden | broken moss in the shade","Under the keys | moss hummocks"),
  "grass":("Acer | blades in the low light","Clearing | low grass between patches of moss","Under the keys | fine grass"),
}
OUT=Path(sys.argv[sys.argv.index("--")+1])

def need(ok,bad):
    if not ok:raise RuntimeError(repr(bad))

def fsha(p):
    with Path(p).open("rb") as f:return file_digest(f,"sha256").hexdigest()

def local_mesh(m):
    a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get("co",a.ravel());return a

def cmul(p,m):
    return p@m[:3,:3].T+m[:3,3]

def quant(v):
    if not len(v):return {}
    return dict(zip(("min","p05","median","p95","max"),map(float,np.percentile(v,[0,5,50,95,100]))))

def vis(s,v,dep,name):
    o=s.objects.get(name)
    if not o or not o.visible_get(view_layer=v):return None
    e=o.evaluated_get(dep)
    if e.hide_render or e.hide_viewport or e.type!="MESH":return None
    return e

def trees(s,v,dep,cache):
    found={}
    annual=[]
    for kind,names in GROUND.items():
        for n in names:
            e=vis(s,v,dep,n)
            if not e:continue
            m=e.data
            a=cmul(local_mesh(m),np.asarray(e.matrix_world));m.calc_loop_triangles()
            tt=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get("vertices",tt.ravel())
            if not len(tt):continue
            dg=sha256(a.tobytes()+tt.tobytes()).hexdigest()
            if (n,dg) not in cache:cache[(n,dg)]=BVHTree.FromPolygons(a.tolist(),tt.tolist(),all_triangles=True)
            found[n]=(kind,cache[(n,dg)],float(a[:,2].max())+.25,float(a[:,2].min())-.25)
            annual.append(dict(name=n,kind=kind,vertices=len(a),triangles=len(tt),evaluated_sha256=dg,
              world_bounds=np.stack((a.min(axis=0),a.max(axis=0))).tolist(),
              actual_materials=[x.name for x in m.materials if x]))
    need(set(GROUND["soil"])&set(found),("exact base soil not active",list(found)))
    return found,annual

def hits(x,y,trees):
    best={}
    for name,(kind,bvh,hi,lo) in trees.items():
        loc,n,_,_=bvh.ray_cast((float(x),float(y),hi),(0,0,-1),hi-lo)
        if loc is None:continue
        # A top hit with a nearly vertical or reversed normal is retained
        # as diagnostic, not silently upgraded to an authoritative support.
        if kind not in best or loc.z>best[kind][0]:
            best[kind]=(float(loc.z),name,float(n.z))
    return best

def compact(scene,o):
    ad=o.animation_data;action=ad.action if ad else None
    return [o.name,len(o.data.vertices),action.name if action else None,
      [(m.name,m.type,m.node_group.name if m.type=="NODES" and m.node_group else None) for m in o.modifiers]]

def native_routes(scene):
    reg=json.loads(bpy.data.texts[LEDGER].as_string())
    natural=bpy.data.node_groups[reg["active_group"]]
    landed=natural.nodes["A leaf remains after the tree moves on"]
    route=landed.inputs["Selection"].links[0].from_node.name
    need(route=="Resting on the leaves","lost authored landed gate")
    need(landed.inputs["Instance"].links[0].from_node.inputs["Collection"].default_value.name==PALETTE,
         "dry prototype is not selected only by existing rest branch")
    need(natural.nodes["Remember the arrival day"].inputs["Name"].default_value=="windrow_days",
         "missing native age field")
    per=[]
    for a in reg["actors"]:
        o=scene.objects[a["actor"]];md=o.modifiers[a["modifier"]]
        need(md.node_group.name==a["active_outer"] and md.node_group.nodes[a["call"]].node_tree==natural,a)
        need(o.data.attributes["wr_touch"].domain=="POINT" and o.data.attributes["variant"].domain=="POINT",o.name)
        per.append(compact(scene,o))
    need(len(per)==12 and sum(x[1] for x in per)==49633,"mirrored native actor routes unexpectedly changed")
    return reg,per

def ground_gap(points,bvhs):
    table=defaultdict(list);nms=Counter()
    for x,y,z in points:
        q=hits(x,y,bvhs)
        if "soil" in q:
            a,name,n=q["soil"];table["soil_gaps_mm"].append((z-a)*1000.)
            nms["soil_normal_z_gt_0_35"]+=int(n>.35)
        if any(k in q for k in ("soil","moss")):
            a,name,n=max((v for k,v in q.items() if k in ("soil","moss")),key=lambda x:x[0])
            table["soil_or_moss_gaps_mm"].append((z-a)*1000.)
            nms["support_surface:"+name]+=1
        if q:
            a,name,n=max(q.values(),key=lambda x:x[0])
            table["incl_grass_upper_hits_mm"].append((z-a)*1000.)
            nms["upper_surface:"+name]+=1
    return {k:dict(samples=len(v),gap_mm=quant(v),below_minus_2mm=int(np.sum(np.array(v)<-2.)),
          above_plus_3mm=int(np.sum(np.array(v)>3.)),near_pm1mm=int(np.sum(np.abs(v)<=1.))) for k,v in table.items()},dict(nms)

def main():
    need(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
    src=Path(bpy.data.filepath)
    need(fsha(src)==ARCHIVE,"not exact R11")
    need(not OUT.exists(),"no scratch evidence replacement")
    OUT.mkdir()
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s;vp=s.view_layers["ViewLayer"];bpy.context.window.view_layer=vp
    reg,baseline=native_routes(s)
    mat=bpy.data.materials[DRY];na=mat.node_tree.animation_data.action
    dry=na.fcurves.find('nodes["Drying in winter"].outputs[0].default_value',index=0)
    need(dry and len(dry.keyframe_points)==108,"missing native original material dry clock")
    # Dry meshes are only visible when the original settled gate emitted them;
    # do not read dormant evaluated prototypes in hidden collections as terrain.
    palette=set(x.name for x in bpy.data.collections[PALETTE].objects)
    need(palette=={f"Windrow · {i:02d}" for i in range(19)},"unknown dry palette")
    artists={x[0] for x in baseline}
    ground_cache={}
    all_data={}
    for frame in FRAMES:
        start=time.monotonic()
        s.frame_set(frame);vp.update();dep=bpy.context.evaluated_depsgraph_get()
        bvhs,ground_defs=trees(s,vp,dep,ground_cache)
        clocks=dict(current_scene_frame=s.frame_current_final,material_drying_value=float(dry.evaluate(frame)))
        vocab=Counter();seats=[];verts={};named=Counter();native_hidden=Counter()
        air=[]
        for it in dep.object_instances:
            o=it.object
            if not o or o.type!="MESH":continue
            src_name=o.original.name
            if src_name in palette:
                if not it.is_instance:
                    native_hidden["dry_palette_template_not_generated_instance"]+=1;continue
                own=it.parent.original.name if it.parent else "<no parent>"
                need(own in artists,("rest palette emitted by unexpected actor",own))
                if not it.show_self or it.parent.hide_render:
                    native_hidden["dry_palette_instance_suppressed"]+=1;continue
                vocab["native_resting_instances"]+=1;named[own]+=1
                m=np.asarray(it.matrix_world,dtype=np.float64)
                key=o.data.as_pointer()
                if key not in verts:
                    p=local_mesh(o.data);need(len(p)>0,(src_name,"empty evaluated prototype"))
                    verts[key]=(p,p.mean(axis=0,dtype=np.float64))
                native_pose=verts[key][1]@m[:3,:3].T+m[:3,3]
                if abs(np.linalg.det(m[:3,:3]))<1e-9 or float(np.linalg.norm(m[:3,:3],axis=0).min())<1e-4:
                    vocab["native_rest_near_zero_transform"]+=1;continue
                soil=hits(*native_pose[:2],bvhs)
                q=soil.get("soil")
                center=None if q is None else 1000.*float(native_pose[2]-q[0])
                seats.append(dict(variant=src_name,owner=own,persistent=list(it.persistent_id),matrix=m,
                     mean=native_pose,buffer=key,soil_center_mm=center,
                     upper_center_mm=None if not soil else 1000.*float(native_pose[2]-max(v[0] for v in soil.values()))))
            elif src_name.startswith("Leaf · seven lobes · ") and it.is_instance and it.show_self and (not it.parent or not it.parent.hide_render):
                vocab["live_palette_attached_or_airborne_unseparated"]+=1
            elif src_name.startswith("Windborne |") and not it.is_instance:
                z=vis(s,vp,dep,src_name)
                if z and it.show_self:
                    vocab["authored_named_airborne_mesh_visible"]+=1
                    if len(air)<4:
                        p=cmul(local_mesh(z.data),np.asarray(z.matrix_world))
                        if len(p):
                            mid=p.mean(axis=0);hh=hits(*mid[:2],bvhs)
                            air.append(dict(object=src_name,native_mesh_vertices=len(p),center_world=mid.tolist(),
                               soil_center_clearance_mm=None if "soil" not in hh else float(1000.*(mid[2]-hh["soil"][0]))))
                else:native_hidden["named_airborne_object_not_visible"]+=1
        need(vocab["native_resting_instances"]>0,"did not see settled native instances")
        if frame==3004:need(vocab["native_resting_instances"]==16017,("wrong adult winter state",vocab))
        usable=[d for d in seats if d["soil_center_mm"] is not None]
        need(usable,("no exact ground ray across dry instances",frame))
        stable=lambda d:(d["owner"],d["variant"],d["persistent"],*d["mean"])
        rank=sorted(usable,key=lambda d:(d["soil_center_mm"],stable(d)))
        uniq={}
        for pos in (0,1,math.ceil(.03*(len(rank)-1)),int(.25*(len(rank)-1)),int(.5*(len(rank)-1)),int(.75*(len(rank)-1)),int(.97*(len(rank)-1)),len(rank)-2,len(rank)-1):
            if 0<=pos<len(rank):uniq[id(rank[pos])]=rank[pos]
        for i in sorted({d["owner"] for d in rank}):
            pool=[d for d in rank if d["owner"]==i]
            d=pool[len(pool)//2];uniq[id(d)]=d
        detailed=[]
        for a in uniq.values():
            p=cmul(verts[a["buffer"]][0],a["matrix"])
            q,n=ground_gap(p,bvhs)
            flat={k:v for k,v in a.items() if k not in {"buffer","matrix","mean"}}
            flat.update(world_center=a["mean"].tolist(),world_matrix=a["matrix"].tolist(),all_actual_vertices=len(p),rays=q,
                        support_attestation=n)
            detailed.append(flat)
        result=dict(frame=frame,native_dry_clock=clocks,source_support_bvhs=ground_defs,phase_totals=dict(vocab),
                     suppressed_or_template_roles=dict(native_hidden),settled_by_authored_owner=dict(named),
                     settled_mean_center_soil_mm=quant([d["soil_center_mm"] for d in usable]),
                     settled_mean_center_upper_env_mm=quant([d["upper_center_mm"] for d in seats if d["upper_center_mm"] is not None]),
                     nondegenerate_settled_no_soil_center_ray=len(seats)-len(usable),
                     center_below_2mm_count=int(sum(d["soil_center_mm"]<-2. for d in usable)),
                     center_above_3mm_count=int(sum(d["soil_center_mm"]>3. for d in usable)),
                     named_airborne_samples_excluded_from_clearance=air,measured_settled_vertices=detailed,
                     duration_seconds=time.monotonic()-start)
        (OUT/(f"f{frame}.json")).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        all_data[str(frame)]=result
        print("MAPLE_LITTER_GROUND_FRAME",frame,dict(vocab),len(usable),len(detailed),
              result["settled_mean_center_soil_mm"],round(result["duration_seconds"],2),flush=True)
    _,after=native_routes(s)
    need(baseline==after and fsha(src)==ARCHIVE,"native source or registered original route changed")
    result=dict(schema="maple-r11-native-litter-ground-clearance/1",archive_sha256=ARCHIVE,master_commit=COMMIT,
        native_source_scene=s.name,view_layer=vp.name,weathering_group=reg["active_group"],
        weathering_reference_max_depth_m=reg["weathering_displacement_m"],
        native_actors=baseline,evaluated_samples=all_data,
        caveat="Sign is exact world vertex above/below eligible native ray-hit support; center is geometry mean, not original GN touch anchor. Mapped scene soil, moss and grass evaluated independently, finite diagnostic sampling at one juvenile dormant date. No full coverage of other litter piles and other world intersections or material-opacity assessment. Near-zero poses excluded from physical measurements, not counted as ground contact. Distinct named airborne meshes are checked separately; live palette instances can be both and not assigned landing status. Nothing saved or modified.")
    (OUT/"native-ground.receipt.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("MAPLE_LITTER_GROUND_PASS",len(all_data),flush=True)
if __name__=="__main__":main()
