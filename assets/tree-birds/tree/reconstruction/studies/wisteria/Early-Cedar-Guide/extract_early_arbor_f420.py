"""Exact immutable R10 f420 selective geometry and native cedar/arm bearing survey."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hashlib,json,math,re,struct,sys
from pathlib import Path

ORIGINAL_HASH="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BLENDER_HASH="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="Ochiba • Japanese wisteria"
FRAME=420
STEM="A · stem"
F="Fujidana · "
SUPPORTS=re.compile(r"^Fujidana · (?:cedar upright |long mortised header |upright cross head |upper batten |raised bearing |seated knee |shallow fieldstone |measured fibre seat |batten tether )")
AXIS=re.compile(r"^A · arm[0-5](?:\.[A-Za-z0-9]+)*$")
LEAF=re.compile(r"^(A · arm[0-5](?:\.[A-Za-z0-9]+)*)__n[0-9]+__leaf__9$")
BATTEN_PREFIX=F+"upper batten "
UP=Vector((0,0,1))
DOWN=-UP

def require(test,message):
    if not test:raise RuntimeError(message)

def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def geometry_hash(vertices,faces):
    h=hashlib.sha256()
    for v in vertices:h.update(struct.pack("<3f",*v))
    for f in faces:h.update(struct.pack(f"<{len(f)+1}I",len(f),*f))
    return h.hexdigest()

def family(o,data):
    if o.name==STEM or re.fullmatch(r"A · root[012]|Mature twin · [01]|New leader · return to post",o.name) or AXIS.fullmatch(o.name):
        return "live wood"
    if SUPPORTS.match(o.name):
        if "fieldstone" in o.name:return "stone"
        if "fibre seat" in o.name or "batten tether" in o.name:return "native cord"
        return "cedar"
    m=LEAF.fullmatch(o.name)
    if m and o.parent and o.parent.name.startswith("Shoulder ") and m[1] in data:
        return "native leaf"
    if re.match(r"^(?:Unfurling pinna|Leaf • young lateral) ",o.name):
        mats=[x.material.name for x in o.material_slots if x.material]
        if any("Chlorophyll" in mat or "Leaf midrib" in mat for mat in mats):
            return "native leaf"
    return None

def take(o,e,role):
    g=e.to_mesh(preserve_all_data_layers=False)
    try:
        v=[list(e.matrix_world @ p.co) for p in g.vertices]
        f=[list(p.vertices) for p in g.polygons]
        if not v or not f:return None
        require(all(math.isfinite(x) and abs(x)<12 for p in v for x in p),"invalid mesh domain "+o.name)
        return {"name":o.name,"role":role,"parent":o.parent.name if o.parent else None,"source_data":o.data.name,
                "xyz":v,"faces":f,"smooth":[bool(p.use_smooth) for p in g.polygons],
                "source_materials":[m.name if m else None for m in g.materials],
                "face_material":[p.material_index for p in g.polygons],
                "geometry_sha256":geometry_hash(v,f)}
    finally:e.to_mesh_clear()

def bounds(row):
    return tuple((min(p[i] for p in row["xyz"]),max(p[i] for p in row["xyz"])) for i in range(3))

def inside(x,a,b,tol=.0001):
    return a-tol<=x<=b+tol

def pairing(rows, trees):
    """Select only an upward-facing real batten below a downward-facing real main arm."""
    tabs=[r for r in rows if r["name"].startswith(BATTEN_PREFIX)]
    arms=[r for r in rows if re.fullmatch(r"A · arm[0-5]",r["name"])]
    require(len(tabs)==6 and len(arms)>=3,"f420 train-stage original wood scope changed")
    winners=[]; broad_witnesses=0
    for tab in tabs:
        xb,yb,zb=bounds(tab)
        for arm in arms:
            xa,ya,za=bounds(arm)
            # Exclude rounded timber edges and extrapolated bark fits.
            x0=max(xb[0]+.012,xa[0]);x1=min(xb[1]-.012,xa[1])
            y0=max(yb[0]+.03,ya[0]);y1=min(yb[1]-.03,ya[1])
            if x1-x0<.018 or y1-y0<.036 or za[1]<zb[0]:continue
            def seat(x,y):
                if not inside(x,xb[0]+.007,xb[1]-.007) or not inside(y,yb[0]+.012,yb[1]-.012):return None
                bm,bn,bi,_=trees[tab["name"]].ray_cast(Vector((x,y,zb[1]+.8)),DOWN,1.6)
                if bm is None or bn.z<.85:return None
                # Cast against the complete actual arm starting under this station. A downward
                # outward normal at the first upward hit also rejects already-inside/interpenetration.
                am,an,ai,_=trees[arm["name"]].ray_cast(Vector((x,y,bm.z-.003)),UP,.19)
                if am is None or an.z>-.36:return None
                d=am.z-bm.z
                if not .014<=d<=.142:return None
                return {"xy":[x,y],"lower_z":bm.z,"upper_z":am.z,
                        "batten_face":bi,"bark_face":ai,"gap_m":d,
                        "batten_nz":bn.z,"bark_nz":an.z}
            for j in range(1,1+max(0,int((y1-y0)/.018))):
                y=y0+j*.018
                for i in range(1,1+max(0,int((x1-x0)/.011))):
                    x=x0+i*.011
                    a=seat(x,y)
                    if not a:continue
                    broad_witnesses+=1
                    stations=[]
                    for dy in (-.014,-.007,0,.007,.014):
                        for dx in (-.009,0,.009):
                            p=seat(x+dx,y+dy)
                            if p:stations.append(p)
                    if len(stations)!=15:continue
                    span=max(p["gap_m"] for p in stations)-min(p["gap_m"] for p in stations)
                    if span>.026:continue
                    # Prefer practically small mid-gap, wood across wider face, lower underside curvature.
                    b=abs(a["gap_m"]-.035)+1.1*span
                    winners.append((b,tab["name"],arm["name"],x,y,stations))
    winners.sort(key=lambda r:r[:5])
    return {"scope":"broad 18 x 28 mm patch within real rail top and facing real arm underside",
            "number_of_individual_vertical_hit_stations":broad_witnesses,
            "number_of_complete_candidate_patches":len(winners),
            "best":[{"batten":t,"wood":a,"x":x,"y":y,"stations":p} for _,t,a,x,y,p in winners[:8]]}

def main(out):
    p=Path(bpy.data.filepath).resolve(strict=True)
    require(p.stat().st_size==104719949 and sha(p)==ORIGINAL_HASH,"wrong exact R10 master")
    require(bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BLENDER_HASH,"wrong exact signed Blender")
    require(not out.exists() and out.parent.is_dir(),"output must be new")
    scene=bpy.data.scenes[SCENE];bpy.context.window.scene=scene
    require(scene.render.fps==30 and scene.render.fps_base==1 and scene.frame_start==1,"wrong authored timeline")
    scene.frame_set(FRAME)
    require(scene.frame_current==FRAME and scene.frame_subframe==0,"wrong authoring frame")
    dg=bpy.context.evaluated_depsgraph_get();layer=bpy.context.view_layer
    graph={o.original.name for o in dg.objects};o_all={o.name:o for o in scene.objects}
    rows=[];trees={};skips=[];count=0
    for name,o in sorted(o_all.items()):
        role=family(o,o_all)
        if not role or o.type not in {"MESH","CURVE"}:continue
        e=o.evaluated_get(dg)
        if name not in graph or e.hide_viewport or e.hide_render or not o.visible_get(view_layer=layer):continue
        if role=="native leaf" and (part:=LEAF.fullmatch(name)):
            owner=o_all[part[1]]
            e_owner=owner.evaluated_get(dg)
            if part[1] not in graph or e_owner.hide_viewport or e_owner.hide_render:continue
        r=take(o,e,role)
        if r is None:skips.append(name);continue
        count+=len(r["xyz"]);require(count<=160000 and len(rows)<220,"selective export exceeds resource budget")
        rows.append(r)
        if re.fullmatch(r"A · arm[0-5]",name) or name.startswith(BATTEN_PREFIX):
            trees[name]=BVHTree.FromPolygons([Vector(v) for v in r["xyz"]],r["faces"],epsilon=0.0)
    needed={STEM,*(F+"cedar upright "+x for x in ("1.1","1.2","2.1","2.2")),
            *(F+"long mortised header "+str(x) for x in (1,2)),*(BATTEN_PREFIX+str(i) for i in range(1,7))}
    require(needed.issubset({r["name"] for r in rows}),"original f420 cedar frame or stem missing")
    proof=pairing(rows,trees)
    doc={"schema":"anuxeve.wisteria-arbor.f420.v1","origin":{"master_sha256":ORIGINAL_HASH,"scene":SCENE,"frame":FRAME},
         "source_bound_camera":scene.camera.name,"native_actors":rows,"active_empty_not_copied":skips,"diagnostic":proof}
    raw=json.dumps(doc,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    require(len(raw)<26000000 and sha(p)==ORIGINAL_HASH,"payload size/immutable master check")
    with out.open("xb") as f:f.write(raw)
    print("EXACT_WISTERIA_F420",len(rows),count,len(raw),sha(out),[(key,sum(r["role"]==key for r in rows))
          for key in sorted({r["role"] for r in rows})],json.dumps({k:v for k,v in proof.items() if k!="best"}),
          "first_site",[(p["batten"],p["wood"],round(p["stations"][7]["gap_m"]*1000,2)) for p in proof["best"]],flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==1,"pass a new output file")
    main(Path(args[0]))
