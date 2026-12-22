
"""Rejoin and verify the exact published-style f420 capture from bounded parts; no Blender or network."""
import argparse,array,collections,hashlib,io,json,math,re,sys,zipfile
from pathlib import Path

WHOLE="523ad49c40d19ecb848be7f825a208d865e69e69d8284d1389e92d3361b4c1fb"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SIZE=11933091
PART=1228800
PID=[0]+[2147483647]*7
CAPTURE="Wisteria-f420-Early-Cedar-Profile.meshzip"
PRIVATE=re.compile(rb"(?:/workspace/|/tmp/|/home/|/Users/|[A-Z]:\\\\Users\\\\|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)", re.I)

def need(x,msg):
    if not x:raise ValueError(msg)

def sha(b):return hashlib.sha256(b).hexdigest()

def texts(raw,name):
    need(not PRIVATE.search(raw),"unexpected private metadata: "+name)
    return raw

def verify_archive(blob):
    need(len(blob)==SIZE and sha(blob)==WHOLE,"rejoined ZIP bytes disagree")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names=z.namelist()
        decoded=sum(x.file_size for x in z.infolist())
        need(len(names)==len(set(names))==2872 and decoded==30603119 and z.testzip() is None,"ZIP closure or CRC differs")
        need(set(names)>={"actors.ndjson","stage.json"} and all(x in ("actors.ndjson","stage.json") or
             re.fullmatch(r"mesh/[0-9]+/(?:position\.f32|corner_vertex\.i32|corner_normal\.f32|triangle_corner\.i32|triangle_face\.i32|face_slot\.i32|uv[0-9]+\.f32)",x) for x in names),"unexpected archive member")
        seen={"stage.json"}
        def checked(rec):
            p=rec["path"]
            need(p not in seen,"duplicate referenced member")
            b=z.read(p);seen.add(p)
            need((len(b),sha(b))==(rec["bytes"],rec["sha256"]),"ZIP field bytes differ: "+p)
            return b
        def floats_or_ints(rec,fmt,count):
            b=checked(rec);a=array.array(fmt)
            need(a.itemsize==4 and len(b)==4*count,"typed array count")
            a.frombytes(b)
            if sys.byteorder!="little":a.byteswap()
            if fmt=="f":need(all(math.isfinite(x) for x in a),"nonfinite geometry")
            return a
        d=json.loads(texts(z.read("stage.json"),"stage.json"))
        need(d["frame"]==420 and d["source_sha256"]==MASTER and d["mode"]=="VIEWPORT" and
             d["scene"]=="Ochiba • Japanese wisteria","wrong source stage")
        camera=d["camera"]
        need(camera["owning_scene_camera"]=="20 · Wisteria | full specimen" and
             camera["inspection_camera"]=="Fujidana · matched front" and camera["raster"]==[390,640] and
             min(d["margin_px"])>=12 and len(d["margin_px"])==4,"original camera admission differs")
        rows=[json.loads(v) for v in texts(checked(d["rows"]),"actors.ndjson").splitlines()]
        pools=d["pools"]
        need(len(rows)==len(pools)==477,"native placement/prototype inventory")
        by_index={r["prototype"]:r for r in rows};by_owner={r["original_owner"]:r for r in rows}
        need(len(by_owner)==len(by_index)==477 and list(p["index"] for p in pools)==list(range(477)) and
             sorted(by_index)==list(range(477)),"source owners/prototypes are not unique")
        fibre=d["actual_fibre_rows"]; component=d["native_fibre_component_rows"]
        need(set(fibre)==set(component) and len(fibre)==8,"eight real equivalent fibre pairs required")
        for n,a in component.items():
            b=fibre[n]
            need(a["owner"]==a["carrier"]==n and a["persistent_id"]==PID and
                 a["shared_placement_verified"] and a["prototype"]==b["prototype"]==by_owner[n]["prototype"] and
                 a["geometry_sha256"]==b["geometry_sha256"] and a["world_matrix_f32_sha256"]==b["world_matrix_f32_sha256"] and
                 by_owner[n]["matrix_world"]==b["matrix_world"]==a["matrix_world"],"fibre representation/placement association")
        total=collections.Counter()
        deg=0; buckets=0; per_slot=collections.Counter()
        for p in pools:
            k=p["index"];r=by_index[k];c=p["count"]; ar=p["arrays"];n=c["v"]; corners=c["c"];faces=c["f"];tri=c["t"]
            total.update(c)
            need(len(r["matrix_world"])==16 and all(math.isfinite(x) for x in r["matrix_world"]) and
                 r["instance_carrier"] is None and r["persistent_id"] is None,"unexpected independent instance row in published scope")
            a=floats_or_ints(ar["pos"],"f",3*n)
            cv=floats_or_ints(ar["corner"],"i",corners)
            floats_or_ints(ar["normal"],"f",3*corners)
            t=floats_or_ints(ar["tri"],"i",3*tri)
            f=floats_or_ints(ar["owner_face"],"i",tri)
            s=floats_or_ints(ar["slots"],"i",faces)
            for uv in p["uv"]:
                need(len(uv)==2 and isinstance(uv[0],str),"UV record")
                floats_or_ints(uv[1],"f",2*corners)
            need(len({u[0] for u in p["uv"]})==len(p["uv"]) and min(cv)>=0 and max(cv)<n
                 and min(t)>=0 and max(t)<corners and min(f)>=0 and max(f)<faces
                 and min(s)>=0 and max(s)<len(r["effective_slots"]),"indices/face material outside original record")
            mats=r["effective_slots"]
            seen_slots=set()
            for i,(ti,tj,tk) in enumerate(zip(t[::3],t[1::3],t[2::3])):
                index=s[f[i]]
                material=mats[index]["original"]
                need(material is not None,"used unbound material slot")
                seen_slots.add(index);per_slot[material]+=1
                v0,v1,v2=cv[ti]*3,cv[tj]*3,cv[tk]*3
                x0,y0,z0=a[v0:v0+3];x1,y1,z1=a[v1:v1+3];x2,y2,z2=a[v2:v2+3]
                ux,uy,uz=x1-x0,y1-y0,z1-z0; vx,vy,vz=x2-x0,y2-y0,z2-z0
                if (uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)==(0.,0.,0.):deg+=1
            buckets+=len(seen_slots)
            for slot in mats:
                if slot["original"] is not None:
                    need(len(slot["linear_preview_rgba"])==4 and all(math.isfinite(x) for x in slot["linear_preview_rgba"]),
                         "nonfinite original viewport role")
        need(seen==set(names) and total=={"v":302505,"c":1045646,"f":261961,"t":521724},"archive referenced payload count mismatch")
        need(len(per_slot)>0 and sum(per_slot.values())==total["t"],"surface material partition count")
        hit=d["wood_and_cedar_firsthits"]
        controls=("A · stem","A · arm4","Fujidana · cedar upright 1.1","Fujidana · cedar upright 2.1",
                  "Fujidana · long mortised header 1","Fujidana · long mortised header 2")
        need([hit[k] for k in controls]==[16,3,283,278,178,43] and d["studio_firsthits"]==6851,"original sparse first-hit witness differs")
        need(d["archived_air_gap_witness"]["section_gap_m"]==.031909234943011455,"archived open gap witness differs")
        need(sum(d["leaf_firsthits_per_shoulder"].values())==144 and d["visible_native_object_counts"]["cedar"]==32,"cedar/leaf geometry evidence")
        return dict(zip_bytes=SIZE,zip_sha256=WHOLE,decoded_bytes=decoded,zip_members=len(names),
                    source_master_sha256=MASTER,frame=420,unique_source_placements=len(rows),unique_evaluated_mesh_banks=len(pools),
                    exact_source_counts=total,zero_area_evaluated_triangle_rows_retained=deg,
                    per_placement_used_slot_buckets=buckets,used_material_roles=len(per_slot),
                    triangle_rows_by_original_material=per_slot,
                    authored_curve_self_mesh_pairs=len(fibre),inspection_camera=camera["inspection_camera"],raster=camera["raster"],
                    native_margin_px_left_bottom_right_top=d["margin_px"],source_first_hits={k:hit[k] for k in controls},
                    studio_sweep_first_hits=d["studio_firsthits"],source_leaf_hits_by_shoulder=d["leaf_firsthits_per_shoulder"],
                    air_gap_m=d["archived_air_gap_witness"]["section_gap_m"])

def join_parts(root):
    a=json.loads((root/"capture-parts.json").read_bytes())
    need((a["archive"],a["bytes"],a["sha256"],a["maximum_part_bytes"])==(CAPTURE,SIZE,WHOLE,PART),"manifest contract")
    items=a["parts"];need(len(items)==10,"part count")
    chunks=[]
    for index,i in enumerate(items):
        name=f"f420-meshzip.part{index:02d}"
        need(i["path"]==name and 0<i["bytes"]<=PART and (index==len(items)-1 or i["bytes"]==PART),"part order, path, or bound differs")
        p=root/name
        need(p.stat().st_size==i["bytes"] and not p.is_symlink(),"part file length/type")
        b=p.read_bytes();need(sha(b)==i["sha256"],"part hash disagrees: "+name);chunks.append(b)
    return b"".join(chunks)

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--package",type=Path,default=Path(__file__).parent)
    a.add_argument("--write-zip",type=Path,help="Optionally rejoin into a new file after verification; never overwrites")
    x=a.parse_args()
    content=join_parts(x.package);receipt=verify_archive(content)
    if x.write_zip is not None:
        with x.write_zip.open("xb") as out:out.write(content)
    print(json.dumps(receipt,sort_keys=True,separators=(",",":"),ensure_ascii=False))
