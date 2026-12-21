"""Source-only adapter. Run only in a separately approved, bounded stock Blender session."""
import array, hashlib, json, math, struct, sys
from pathlib import Path
import bpy

MASTER="9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
BINARY="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="01 • Magnolia | Orchard"
OWNERS={
    9564:{"Bud • winter casing":{f"Bud {f:02} • casing and spur" for f in range(6)},
          "Field / Spur casings":{f"Bud {f:02} • casing and spur" for f in range(6)}},
    9615:{"Flower • before leaves":{f"Cup {f:02} • exposed heart" for f in (2,3)} |
          {f"Tepal {f:02}.{j:02} • attached to ground" for f in (2,3) for j in range(9)},
          "Field / Side flowers":{"Cup 14 • exposed heart"} |
          {f"Tepal 14.{j:02} • attached to ground" for j in range(9)}}}
UNAVAILABLE=["axis", "start", "end", "rest seasons", "Ledger row", "Tepal type",
             "Days loose", "Lost contact", "authored point identity", "contact geometry", "ancestry"]
def need(v,msg):
    if not v: raise ValueError(msg)
def digest(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def mtx(m):
    r=[[float(x) for x in row] for row in m]
    need(len(r)==4 and all(len(row)==4 and all(math.isfinite(x) for x in row) for row in r) and
         r[3]==[0.,0.,0.,1.] and abs(m.to_3x3().determinant())>1e-12,"bad captured affine matrix")
    return r
def mesh_key(m):
    # Finite actual geometry; this digest is not a material or all-layer closure claim.
    h=hashlib.sha256(b"magnolia-candidate-mesh-topology-v1\0")
    specs=((m.vertices,"co","f",3),(m.edges,"vertices","i",2),(m.loops,"vertex_index","i",1),
           (m.polygons,"loop_start","i",1),(m.polygons,"loop_total","i",1))
    for coll,name,typ,k in specs:
        n=len(coll); need(n<=100_000,"mesh field cap")
        a=array.array(typ,[0])*(n*k);need(a.itemsize==4,"unavailable 32-bit array")
        coll.foreach_get(name,a)
        if typ=="f":need(all(math.isfinite(x) for x in a),"nonfinite mesh")
        if sys.byteorder!="little":a.byteswap()
        h.update(name.encode()+b"\0"+struct.pack("<II",n,k));h.update(a.tobytes())
    return h.hexdigest()
def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    need(len(args)==2 and args[0] in {"9564","9615"} and args[1],"provide exactly FRAME ORIGINAL_VIEW_LAYER")
    frame=int(args[0]); view=args[1]
    need(bpy.app.version[:3]==(4,3,2) and digest(bpy.app.binary_path)==BINARY,"original signed runtime")
    p=Path(bpy.data.filepath);need(p.stat().st_size==103964138 and digest(p)==MASTER,"original source")
    # Do not switch scenes, ViewLayers, frames, or visibility. Admit an already-set context only.
    sc=bpy.context.scene
    need(sc.name==SCENE and sc.frame_current==frame and sc.frame_subframe==0 and
         bpy.context.view_layer.name==view and sc.camera.name=="First Wood • orchard","wrong active scope")
    d=bpy.context.evaluated_depsgraph_get()
    need(d.mode=="VIEWPORT","stock viewport required")
    owner_objects={n:sc.objects.get(n) for n in OWNERS[frame]}
    need(all(owner_objects.values()),"original emitters not present")
    owners={n:mtx(o.evaluated_get(d).matrix_world) for n,o in owner_objects.items()}
    rows=[]; hashes={}; names={}
    for i,it in enumerate(d.object_instances):
        need(i<500_000,"depsgraph scan cap")
        if not it.is_instance or it.parent is None or it.object is None:continue
        owner=it.parent.original.name
        if owner not in owners:continue
        need(it.parent.original==owner_objects[owner],"instance owner did not resolve to original Scene object")
        o=it.object
        donor=o.original.name
        if donor not in OWNERS[frame][owner]:continue
        need(o.type=="MESH" and o.data and len(o.data.polygons)>0,"candidate mesh unresolved")
        m=o.data; key=m.as_pointer()
        if key not in hashes:
            need(len(hashes)<64,"unique candidate mesh cap")
            hashes[key]=mesh_key(m)
        ref={"object":donor,"mesh":m.name,"mesh_sha256":hashes[key]}
        need(names.setdefault((owner,donor),ref)==ref,"one donor yielded multiple mesh identities")
        rows.append({"owner":owner,"ref":ref,"world_matrix":mtx(it.matrix_world)})
        need(len(rows)<=16000,"candidate roster cap")
    need(digest(p)==MASTER,"original archive changed")
    result={"schema":"magnolia.stock-viewport-origins.v1","scene":SCENE,"master_sha256":MASTER,
            "binary_sha256":BINARY,"view_layer":view,"frame":frame,"mode":"VIEWPORT","owners":owners,
            "scope":"In-scope donor origin/matrix roster only; no authored station join or face witness.",
            "unavailable_instance_fields":UNAVAILABLE,"rows":rows}
    print("MAGNOLIA_STOCK_ORIGINS "+json.dumps(result,sort_keys=True,ensure_ascii=False,allow_nan=False))
if __name__=="__main__": main()
