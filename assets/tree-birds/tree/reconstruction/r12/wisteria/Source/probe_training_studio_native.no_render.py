# Wisteria R12 studio stage proof; no-render/read-only numeric reproducer.
# Run only in an authorized environment, with signed Blender 4.3.2:
#   blender --background --factory-startup --disable-autoexec -t 2 Wisteria-R10-Living-Bark.blend --python-exit-code 17 --python probe_training_studio_native.no_render.py -- NEW-RECEIPT.json
# Master commit: 132e22928a3ee7e3981af66b7e35f8f9a3cb076b; blob: d76bfe212e2d30a52f38ba416b2b11771add8e8d.
# Path: assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend.
# The same exact entire master (including original body and rig) is hashed before
# and after. No rig-motion, attachment-contact, render, or camera alteration claim.
# This is the prior measured producer with comments added only. Numeric witness:
# ../Audit/Wisteria-R12-Training-Studio-Stage.native.receipt.json
# SHA256 17f25260abfd63dbe16b60ce785f85cf998ef5a7037de65975f2456866a9df9e
# Compare numeric content, not whole rebuilt receipt hash: process RSS is metadata.
# Read result as two selected studio states, not continuous growth or installation.
# Support/stem first hits are native geometric rays, not RGB/ID pixels or tie seats.
# The shared actual hit is the authored studio sweep, not loam. Withheld status is
# the original soil-seam classification; exact supports and stem still measured.
# No app claim and no media accompany this audit.
"""Two exact native R10 read-only states. No render, save, camera edits or scene substitutions."""
import bpy,collections,hashlib,itertools,json,math,resource,re,sys,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SCENE="Ochiba • Japanese wisteria"; CAM="Fujidana · matched front"; W,H=390,640
STEM="A · stem"; STAKE="Fujidana · first split stake"
LEFT="Fujidana · cedar upright 1.1"; RIGHT="Fujidana · cedar upright 2.1"
HEADERS=("Fujidana · long mortised header 1","Fujidana · long mortised header 2")
LOOPS=tuple(f"Fujidana · loose young loop {i}" for i in (1,2,3))
SOIL_TERMS=re.compile(r"loam|soil|ground|earth|terrain|moss|clay|gravel|humus|garden floor|dirt",re.I)

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def matrices(v):return [list(a) for a in v]
def sig(o):return [o.name,o.data.name,matrices(o.matrix_world),o.data.type,o.data.sensor_fit,o.data.ortho_scale,o.data.shift_x,o.data.shift_y,o.data.clip_start,o.data.clip_end]
def pair(o,ev):
    assert sig(o)==sig(ev) and o.data.type=="ORTHO" and o.data.sensor_fit=="AUTO"
    assert abs(o.data.ortho_scale-6.52)<.0001 and abs(o.data.shift_x)+abs(o.data.shift_y)<.0001
    assert abs(o.data.clip_end-80)<.001 and abs(o.data.clip_start-.1)<.001
    at=Vector((-.25,-10.5,3.12)); ds=Vector((-.79,.11,2.43))-at
    assert (o.matrix_world.translation-at).length<.00005
    assert ((o.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()-ds.normalized()).length<.00005
def mesh(o):
    m=o.to_mesh()
    try:
        assert m is not None
        return [o.matrix_world @ v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons],[int(p.material_index) for p in m.polygons],list(m.materials)
    finally:o.to_mesh_clear()
def live(e, graph, layer):
    o=e.original
    return o.name in graph and not e.hide_render and not e.hide_viewport and o.visible_get(view_layer=layer)
def later_or_not(o,dg,graph,layer):return (live(o.evaluated_get(dg),graph,layer),bool(o.evaluated_get(dg).hide_viewport),bool(o.evaluated_get(dg).hide_render))
def bbox(pts,proj):
    a=[proj(v) for v in pts]; assert a
    return [min(k[0] for k in a),min(k[1] for k in a),max(k[0] for k in a),max(k[1] for k in a)]
def irr(b,roi):return [max(b[0],roi[0]),max(b[1],roi[1]),min(b[2],roi[2]),min(b[3],roi[3])]
def boxinside(b,p=12):return bool(b and p<=b[0]<=b[2]<=W-p and p<=b[1]<=b[3]<=H-p)
def fx(e,dg):return [e.name,e.data.name,e.data.energy,list(e.data.color),matrices(e.matrix_world),bool(e.hide_render)]
def median(v):return sorted(v)[len(v)//2]
def source_info(s):
    return {"native_world":s.world.name,"native_camera_binding":s.camera.name,
        "native_camera_count":sum(o.type=="CAMERA" for o in s.objects),"native_light_count":sum(o.type=="LIGHT" for o in s.objects)}
def audit_frame(s,f):
    s.frame_set(f); assert s.frame_current==f and s.frame_subframe==0
    dg=bpy.context.evaluated_depsgraph_get(); layer=bpy.context.view_layer
    graph={o.original.name for o in dg.objects}
    cam=s.objects[CAM];ce=cam.evaluated_get(dg); pair(cam,ce)
    scale=ce.data.ortho_scale/H
    C=ce.matrix_world.translation.copy();R=ce.matrix_world.to_3x3()@Vector((1,0,0))
    U=ce.matrix_world.to_3x3()@Vector((0,1,0));F=ce.matrix_world.to_3x3()@Vector((0,0,-1))
    def proj(v):
        k=v-C
        return W*.5+R.dot(k)/scale,H*.5-U.dot(k)/scale,F.dot(k)
    cache={}
    def raw(x,y):
        key=(x,y)
        if key in cache:return cache[key]
        origo=C+R*((x-W*.5)*scale)+U*((H*.5-y)*scale)+F*ce.data.clip_start
        hit,p,n,index,o,ma=s.ray_cast(dg,origo,F,distance=ce.data.clip_end-ce.data.clip_start)
        if hit:
            assert o is not None
            e=o.evaluated_get(dg)
            res={"owner":o.original.name,"type":o.type,"hit":p.copy(),"normal":n.copy(),"index":index,
                 "original_direct_matrix":max(abs(x-y) for a,b in zip(ma,e.matrix_world) for x,y in zip(a,b))<.00005,
                 "eligible":live(e,graph,layer),"origin":origo}
        else:res=None
        cache[key]=res
        return res
    collar=s.objects[STEM]; ec=collar.evaluated_get(dg)
    assert live(ec,graph,layer), "authentic original stem not evaluable"
    vv,ff,ii,mm=mesh(ec); assert vv and ff
    # Near-grade is an authored nominal reference only, never a ground mesh assumption.
    base=[q for q in vv if -.12<=q.z<=.33]
    assert len(base)>=5, "authored stem lacks near-base mesh vertices"
    bx,by=median([p.x for p in base]),median([p.y for p in base])
    basebox=bbox(base,proj)
    box=irr([basebox[0]-18,basebox[1]-5,basebox[2]+18,basebox[3]+14],[12,12,W-13,H-13])
    assert box[2]-box[0]>=10 and box[3]-box[1]>=10,box
    phases={k:later_or_not(s.objects[k],dg,graph,layer) for k in (STAKE,*LOOPS,LEFT,RIGHT,*HEADERS)}
    for k,(v,hv,hr) in phases.items():
        want=(f==217) if k in (STAKE,*LOOPS) else (f==420)
        assert hv==hr and hr!=want,(f,k,v,hv,hr)
        if want:assert v, (f,k,"active native stage absent from evaluated graph")
    def potential(h):
        if not h or not h["eligible"] or not h["original_direct_matrix"] or h["type"]!="MESH":return False
        if h["owner"] in (STEM,STAKE,LEFT,RIGHT,*LOOPS,*HEADERS) or h["owner"].startswith("A · root"):return False
        p=h["hit"];return abs(p.z)<.25 and math.hypot(p.x-bx,p.y-by)<.7 and h["normal"].z>.45
    def stem(h):return bool(h and h["owner"]==STEM and h["eligible"])
    # Sparse native first hits throughout the seam window; preserve every blocker.
    X=list(range(math.floor(box[0])+1,math.ceil(box[2]),2));Y=list(range(math.floor(box[1])+1,math.ceil(box[3]),2))
    for y in Y:
        for x in X:raw(x+.5,y+.5)
    coarse=list(cache.items()); near=[]
    for (x,y),h in coarse:
        if stem(h):
            for k in (-2,0,2):
                for j in (-2,0,2):
                    n=raw(x+k,y+j)
                    if potential(n):near.append((x+k,y+j))
    # Expand only around true coarse stem/grade neighbors; at most one bounded pass.
    refine=set()
    for x,y in sorted(set(near)):
        for i,j in itertools.product(range(-2,3),repeat=2):
            a,b=x+i,y+j
            if 12<=a<W-12 and 12<=b<H-12:refine.add((a,b))
    assert len(refine)<=3000,("near-ground refinement unexpectedly broad",len(refine))
    for x,y in sorted(refine):raw(x,y)
    app_counts=collections.Counter(h["owner"] for h in cache.values() if h and h["eligible"])
    bvh={}
    def proof(x,y,h):
        name=h["owner"]; e=s.objects[name].evaluated_get(dg);p=h["hit"]
        if name not in bvh:
            v,pol,mat,ms=mesh(e); assert v and pol and len(pol)==len(mat)
            bvh[name]=(BVHTree.FromPolygons(v,pol),pol,mat,ms)
        tree,pol,slots,materials=bvh[name]
        a,n,i,dist=tree.ray_cast(h["origin"],F,ce.data.clip_end)
        if a is None or i is None:return None
        cross=(a-p).length
        if cross>.00025 or abs(n.dot(h["normal"]))<.45:return None
        m=materials[slots[i]] if slots[i]<len(materials) else None
        if m is None:return None
        return {"pixel_top_origin":[x,y],"object":name,"mesh":e.data.name,"collections":sorted(c.name for c in e.original.users_collection),
                "material_slot_zero_based":slots[i],"actual_material":m.name,
                "hit_world_m":list(p),"first_hit_normal":list(h["normal"]),"first_hit_optical_depth_m":proj(p)[2],
                "mesh_raycast_point_residual_mm":1000*cross,"evaluated_face":i,"scene_reported_face_if_available":h["index"]}
    # Authenticate both sides of adjacent real seam rays with independently resolved face/slot.
    seams=[]
    for (x,y),h in sorted(cache.items()):
        if not stem(h):continue
        for dx,dy in ((0,1),(0,2),(1,1),(-1,1),(1,0),(-1,0)):
            b=cache.get((x+dx,y+dy))
            if not potential(b):continue
            a0=proof(x,y,h); b0=proof(x+dx,y+dy,b)
            if a0 is None or b0 is None:continue
            if not SOIL_TERMS.search(b0["object"]+" "+b0["mesh"]+" "+b0["actual_material"]):continue
            if (h["hit"]-b["hit"]).length>.28:continue
            seams.append({"stem":a0,"ground":b0})
    score=collections.Counter((x["ground"]["object"],x["ground"]["mesh"],x["ground"]["actual_material"],x["ground"]["material_slot_zero_based"])for x in seams)
    key=score.most_common(1)[0][0] if score else None
    admitted=[z for z in seams if (z["ground"]["object"],z["ground"]["mesh"],z["ground"]["actual_material"],z["ground"]["material_slot_zero_based"])==key]
    # Report more than a single pixel. Distinct columns use actual integer pixel columns.
    columns=sorted({int(z["stem"]["pixel_top_origin"][0]) for z in admitted})
    actor={}
    def ray_screen_actor(name,density):
        ob=s.objects[name];e=ob.evaluated_get(dg)
        v,*_=mesh(e)
        if not v:return {"object":name,"projected_box":None,"selected_rays":0,"first_hits":0}
        bo=bbox(v,proj);i=irr(bo,[0,0,W-1,H-1])
        nx=min(density[0],max(2,math.ceil(i[2]-i[0])));ny=min(density[1],max(2,math.ceil(i[3]-i[1])))
        pts=[(i[0]+(j+.5)*(i[2]-i[0])/nx,i[1]+(k+.5)*(i[3]-i[1])/ny)
             for j,k in itertools.product(range(nx),range(ny))] if i[2]>i[0] and i[3]>i[1] else []
        yes=[(x,y)for x,y in pts if (h:=raw(x,y)) and h["owner"]==name and h["eligible"]]
        hitbox=[min(x for x,y in yes),min(y for x,y in yes),max(x for x,y in yes),max(y for x,y in yes)] if yes else None
        return {"object":name,"projected_box":bo,"native_actor_globally_in_frame_12px_margin":boxinside(bo),
                "selected_rays":len(pts),"first_hits":len(yes),"first_hit_screen_box":hitbox,
                "first_hit_spans_px":[hitbox[2]-hitbox[0],hitbox[3]-hitbox[1]] if hitbox else None,
                "distinct_screen_rows_with_first_hit":len({int(y)for x,y in yes})}
    for n,dg_samples in ((STAKE,(7,42)),) if f==217 else ((LEFT,(10,42)),(RIGHT,(10,42)),(HEADERS[0],(45,19)),(HEADERS[1],(45,19))):
        actor[n]=ray_screen_actor(n,dg_samples)
    frame={"frame":f,"native_elapsed_seconds_fraction":f"{f-1}/30","authored_scene":source_info(s),
           "camera_identity_and_optics":sig(ce),"stage_flags_live_view_render":phases,"stem":STEM,
           "near_grade_stem_projection":basebox,"fixed_camera_seam_search_roi":box,
           "first_hit_original_candidates":app_counts.most_common(24),
           "geometric_up_near_grade_candidate_counts":collections.Counter(h["owner"] for h in cache.values() if potential(h)).most_common(24),
           "ground_exact_identity":list(key) if key else None,"seam_admitted_column_indices":columns,
           "seam_first_hit_pair_count":len(admitted),"native_ground_and_stem_sample_pairs":admitted,
           "stem_soil_seam_authenticated":bool(key and len(columns)>=4),
           "active_support_screen":actor,"native_sparse_ray_count":len(cache),
           "native_lights":[fx(o.evaluated_get(dg),dg) for o in sorted(s.objects,key=lambda x:x.name) if o.type=="LIGHT"]}
    print("WISTERIA_ELAPSED_CARD_FEASIBILITY",f,key,len(columns),len(admitted),actor,flush=True)
    return frame
def main():
    out=Path(sys.argv[sys.argv.index("--")+1]); source=Path(bpy.data.filepath)
    assert not out.exists() and bpy.app.version==(4,3,2) and source.stat().st_size==104719949 and sha(source)==MASTER
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    assert s.render.fps==30 and s.render.fps_base==1 and s.frame_start==1
    cameras=sorted((o.name,o.data.name)for o in s.objects if o.type=="CAMERA")
    raw=[audit_frame(s,f) for f in (217,420)]
    assert raw[0]["camera_identity_and_optics"]==raw[1]["camera_identity_and_optics"]
    g0,g1=(r["ground_exact_identity"] for r in raw)
    cross=all(r["stem_soil_seam_authenticated"] for r in raw) and g0==g1
    actor0=raw[0]["active_support_screen"][STAKE];a1=raw[1]["active_support_screen"]
    supports=(actor0["first_hits"]>=24 and actor0["first_hit_spans_px"][1]>=70 and
        all(a1[k]["first_hits"]>=30 and a1[k]["first_hit_spans_px"][1]>=40 for k in (LEFT,RIGHT)) and
        any(a1[k]["first_hits"]>=12 and a1[k]["first_hit_spans_px"][0]>=42 for k in HEADERS))
    assert sha(source)==MASTER and cameras==sorted((o.name,o.data.name)for o in s.objects if o.type=="CAMERA")
    a={"schema":"wisteria-f217-f420-native-no-render-seam-feasibility-v1","original_source_sha256":MASTER,
       "runtime":"Blender 4.3.2","native_frames":[217,420],"view_dimensions_px":[W,H],
       "same_existing_matched_front":True,"camera_edited":False,"rendered":False,"master_saved":False,
       "exact_authored_ground_at_both":bool(cross),"actor_sparse_ray_readability":bool(supports),
       "decision":"candidate_for_two_stills_not_image_proof" if cross and supports else "withhold_no_passing_native_context",
       "peak_blender_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
       "scope":"Same original stem and named native soil first-hit mesh/material/slots, not root proxy. Scene-ray coverage is native geometry only, no framebuffer or material appearance proof.",
       "dates":raw}
    with out.open("x") as f:json.dump(a,f,ensure_ascii=False,indent=2,allow_nan=False)
    print("WISTERIA_ELAPSED_CARD_RESULT",a["decision"],sha(out),flush=True)
if __name__=="__main__":main()
