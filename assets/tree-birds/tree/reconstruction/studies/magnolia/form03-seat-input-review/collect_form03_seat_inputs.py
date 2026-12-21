"""Read-only, opt-in stock VIEWPORT extraction for one Form 03 tepal and heart.

Requires prior independent live identity inputs. Does not evaluate a different pose,
change the source, choose a receiver, report contact, or verify a rendered flower.
"""
import array
import hashlib
import json
from pathlib import Path
import sys
import bpy

from capture_stock_origins import MASTER, BINARY, SCENE, digest, mesh_key, mtx, need
from check_orchard_contact import ANATOMY, LEDGER, layout, source, validate

SEAT = "e8a1b3373b2c80f21b000012bd989eef4cb06be5d5398a0ae52203168c906b1b"
SITE = "main:50/ledger-1200"
OWNER = "Flower • before leaves"
HEART = "Cup 03 • exposed heart"

def packed(coll, key, typecode, arity=1):
    n=len(coll)
    need(n<=100_000,"mesh cap")
    a=array.array(typecode,[0])*(arity*n)
    need(a.itemsize==4,"expected 32bit stock arrays")
    coll.foreach_get(key,a)
    return a

def ghash(a):
    if sys.byteorder!="little":
        a=array.array(a.typecode,a);a.byteswap()
    return hashlib.sha256(a.tobytes()).hexdigest()

def point(v):
    return tuple(float(x) for x in v)

def live_mesh_snapshot(m, pin, is_tepal):
    verts=packed(m.vertices,"co","f",3)
    edges=packed(m.edges,"vertices","i",2)
    fields={"vertices":ghash(verts),"edges":ghash(edges)}
    if not is_tepal:
        fields["corners"]=ghash(packed(m.loops,"vertex_index","i"))
        offsets=packed(m.polygons,"loop_start","i")
        offsets.append(len(m.loops))
        fields["poly"]=ghash(offsets)
    need(fields==pin["buffer_sha256"],"evaluated archive index/position parity unavailable")
    def local(i):return point(verts[3*i:3*i+3])
    if is_tepal:
        i=pin["edge_id"];ids=list(edges[2*i:2*i+2])
        need(ids==pin["vertices"] and [list(local(j)) for j in ids]==pin["endpoints_local_m"],
             "original heel endpoints did not resolve")
        return {"archived_and_live_buffer_sha256":fields,"edge_id":i,
                "vertex_ids":ids,"local_endpoints_m":[local(j) for j in ids]}
    faces=[]
    for face in pin["candidates"]:
        i=face["polygon_id"]; p=m.polygons[i]; ids=list(p.vertices)
        need(ids==face["vertices"] and [list(local(j)) for j in ids]==face["corners_local_m"],
             "original basal heart face did not resolve")
        faces.append({"polygon_id":i,"vertex_ids":ids,"local_corners_m":[local(j) for j in ids]})
    return {"archived_and_live_buffer_sha256":fields,"basal_face_candidates":faces}

def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    need(len(args)==5,"provide ANATOMY_JSON LEDGER_JSON SEAT_JSON IDENTITY_ONLY_JSON TEPAL_RANK")
    a,l,s,input_path,rank=args
    need(rank in {str(k) for k in range(9)},"one original rank (0..8) only")
    j=int(rank); donor=f"Tepal 03.{j:02d} • attached to ground"
    pins=source(s,SEAT)
    authored=layout(source(a,ANATOMY),source(l,LEDGER))
    p=Path(input_path)
    need(0<p.stat().st_size<=256*1024,"identity input bound")
    raw=p.read_bytes(); ev=json.loads(raw)
    need(ev["class"]=="externally_supplied_stock_viewport_evidence","external observation only")
    validate(ev,authored)  # independent no-injection identity and competing-origin guards
    spring=ev["sites"][SITE]["cup"]
    need(spring["frame"]==9615 and spring.get("wood") is None and spring.get("contact") is None,
         "independent f9615 identity-only cup required")
    tepal,=[r for r in spring["tepals"] if r["organ"]["atlas_row"]==27+j]
    need(tepal.get("contact") is None and tepal["days_loose"]<=0 and tepal["lost_contact"]==0,
         "tepal released, unknown, or not identity-only")
    obs={HEART:spring["organ"],donor:tepal["organ"]}
    need(all(record["owner"]==OWNER and record["ref"]["object"]==name
             for name,record in obs.items()),"f9615 bank or donor mismatch")
    need(bpy.app.version[:3]==(4,3,2) and digest(bpy.app.binary_path)==BINARY,"signed runtime mismatch")
    original=Path(bpy.data.filepath)
    need(original.stat().st_size==103964138 and digest(original)==MASTER,"master bytes mismatch")
    sc=bpy.context.scene
    need(sc.name==SCENE and sc.frame_current==9615 and sc.frame_subframe==0 and sc.camera
         and sc.camera.name=="First Wood • orchard" and bpy.context.view_layer.name==ev["view_layer"],
         "original VIEWPORT context must already be set")
    d=bpy.context.evaluated_depsgraph_get()
    need(d.mode=="VIEWPORT","no render or alternate eval graph")
    owner=sc.objects.get(OWNER); need(owner is not None,"original owner unresolved")
    world=mtx(owner.evaluated_get(d).matrix_world)
    need(all(record["owner_matrix"]==world for record in obs.values()),"owner matrix drift")
    found={}
    for i,it in enumerate(d.object_instances):
        need(i<500_000,"native iteration cap")
        if not it.is_instance or it.parent is None or it.object is None:continue
        if it.parent.original!=owner:continue
        o=it.object; name=o.original.name
        if name not in obs:continue
        saved=obs[name]; M=mtx(it.matrix_world)
        if M!=saved["world_matrix"]:continue
        need(name not in found,"more than one exact donor/matrix identity")
        need(o.type=="MESH" and o.data is not None and o.data.name==saved["ref"]["mesh"]
             and mesh_key(o.data)==saved["ref"]["mesh_sha256"],"live topology capture does not match")
        # Copy numerical witness while RNA instance/mesh is live within the iterator.
        found[name]={"ref":saved["ref"],"matrix_world":M,
                     "local_geometry":live_mesh_snapshot(o.data,pins["donors"][name],name==donor)}
    need(set(found)==set(obs),"both precisely attributed live instance records required")
    need(digest(original)==MASTER,"original archive changed")
    print("MAGNOLIA_FORM03_SEAT_INPUT "+json.dumps({
        "schema":"magnolia.form03-seat-input.stock-viewport.v1","scene":SCENE,"frame":9615,
        "mode":"VIEWPORT","view_layer":ev["view_layer"],"master_sha256":MASTER,
        "binary_sha256":BINARY,"authored_candidate":SITE,"rank":j,"atlas_row":27+j,
        "identity_input_sha256":hashlib.sha256(raw).hexdigest(),"sources":found,
        "tepal_heel_to_heart":"unknown; independently selected upper insertion receiver required",
        "heart_to_wood":"unknown; lower heart candidates are not identified wood faces",
        "independent_world_hit":"not collected","visible_or_rendered":"not evaluated",
    },ensure_ascii=False,sort_keys=True,allow_nan=False))
if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,OSError) as e:
        raise SystemExit(f"MAGNOLIA_FORM03_HOLD: {e}") from None
