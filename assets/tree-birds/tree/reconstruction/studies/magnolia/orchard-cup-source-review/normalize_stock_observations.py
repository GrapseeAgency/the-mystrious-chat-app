"""Normalize observed stock Spreadsheet transcriptions against a native origin capture. No bpy."""
import argparse, hashlib, json, math
from pathlib import Path
from check_orchard_contact import (
    ANATOMY, LEDGER, MASTER, RUNTIME, SCENE, WORLD, Invalid, layout, source, need,
    needref, resolved, place, point, matrix, number, validate,
)

def read(p,limit):
    need(p.stat().st_size<=limit and p.stat().st_size>0,"input exceeds bounded size")
    raw=p.read_bytes()
    return raw,hashlib.sha256(raw).hexdigest()

def safe_json(b):
    def pairs(rows):
        result={}
        for k,v in rows:
            need(k not in result,"duplicate JSON key")
            result[k]=v
        return result
    return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:need(False,"nonfinite JSON"))

def roster(p):
    b,h=read(p,12*1024*1024)
    marker=b"MAGNOLIA_STOCK_ORIGINS "
    if b.lstrip().startswith(b"{"):
        core=b  # extraction accepted; digest is of the actual supplied input
    else:
        core,=[line[len(marker):] for line in b.splitlines() if line.startswith(marker)]
    r=safe_json(core)
    need(r["schema"]=="magnolia.stock-viewport-origins.v1" and r["master_sha256"]==MASTER and
         r["binary_sha256"]==RUNTIME and r["scene"]==SCENE and r["mode"]=="VIEWPORT" and
         r["frame"] in (9564,9615),"foreign roster scope")
    need(isinstance(r["rows"],list) and len(r["rows"])<=16000,"invalid roster")
    groups={}
    for item in r["rows"]:
        ref=needref(item["ref"]); owner=item["owner"]
        need(owner in r["owners"],"unknown roster owner")
        key=(owner,ref[0]); target=groups.setdefault(key,[])
        need(not target or needref(target[0]["ref"])==ref,"ambiguous donor mesh")
        matrix(item["world_matrix"]);target.append(item)
    return r,groups,h

def normalize(t, evidence_hash, captures, authored):
    need(t["schema"]=="magnolia.stock-spreadsheet-transcription.v1" and
         t["proof_sha256"]==evidence_hash and t["scene"]==SCENE and t["master_sha256"]==MASTER and
         t["mode"]=="VIEWPORT" and t["class"]=="externally_supplied_stock_viewport_evidence",
         "explicit observed source and attached proof required")
    need(isinstance(t["rows"],list) and len(t["rows"])<=33,"observation row cap")
    report={"class":t["class"],"scene":SCENE,"master_sha256":MASTER,"binary_sha256":RUNTIME,
            "view_layer":t["view_layer"],"mode":"VIEWPORT","sites":{}}
    dropped=[]; queued=[]
    for row in t["rows"]:
        k=row["site"]; frame=row["frame"]; role=row["role"]
        need(k in authored and frame in captures,"unknown site or missing pose capture")
        c,bank,atlas=authored[k]; r,groups,receipt=captures[frame]
        need(r["view_layer"]==t["view_layer"]==row["view_layer"] and row["mode"]=="EVALUATED_INSTANCES",
             "mismatched viewport/Spreadsheet context")
        phase="bud" if frame==9564 else "cup"
        need((phase=="bud" and role=="floral_casing") or (phase=="cup" and role in ("heart","tepal")),
             "wrong pose role")
        owner=bank[phase+"_owner_mesh_graph"][0]
        need(row["owner"]==owner,"wrong Spreadsheet owner")
        key=(owner,row["donor_object"])
        fields=["visible_axis","season_fields","spreadsheet_local_origin","max_world_join_error_m"]
        if phase=="cup":fields+=["ledger"]
        if role=="tepal":fields+=["atlas_row","whorl","days_loose","lost_contact"]
        unavailable=[f for f in fields if row.get(f) is None]
        if unavailable or key not in groups:
            if key not in groups:unavailable.append("matching_donor_roster")
            dropped.append({"site":k,"frame":frame,"role":role,"unknown":unavailable})
            continue
        om=matrix(r["owners"][owner]); p=place(om,point(row["spreadsheet_local_origin"]))
        eps=row["max_world_join_error_m"]
        # Stock cells are shown to 3 decimals. Never allow an input to understate precision.
        display_bound=.0005*sum(sum(x*x for x in h[:3])**.5 for h in om[:3])
        need(number(eps) and 0<display_bound<=eps<=WORLD,"display uncertainty outside original join bound")
        pool=groups[key]
        origins=[[v[3] for v in a["world_matrix"][:3]] for a in pool]
        near=[a for a,o in zip(pool,origins) if math.dist(o,p)<=2*eps]
        if len(near)!=1 or math.dist([v[3] for v in near[0]["world_matrix"][:3]],p)>eps:
            dropped.append({"site":k,"frame":frame,"role":role,"unknown":["nonunique_or_absent_origin"]})
            continue
        item=near[0]
        actual={f:row[f] for f in fields if f not in ("days_loose","lost_contact")}
        actual.update(owner=owner,role=role,ref=item["ref"],owner_matrix=om,
                      world_matrix=item["world_matrix"],native_candidates=origins,
                      spreadsheet_receipt_sha256=evidence_hash,depsgraph_receipt_sha256=receipt)
        resolved(actual,owner,c,role,atlas)
        if role=="tepal":
            queued.append((k,actual,row))
        else:
            site=report["sites"].setdefault(k,{})
            need(phase not in site,"multiple live root-organ rows for one authenticated site")
            site[phase]=dict(frame=frame,view_layer=t["view_layer"],organ=actual,wood=None,contact=None)
    for k,actual,row in queued:
        spring=report["sites"].get(k,{}).get("cup")
        if spring is None:
            dropped.append({"site":k,"frame":9615,"role":"tepal","unknown":["independently matched heart"]})
            continue
        spring.setdefault("tepals",[]).append({"organ":actual,"days_loose":row["days_loose"],
                                                "lost_contact":row["lost_contact"],"contact":None})
    validate(report,authored)
    report["adapter_unknown"]=dropped
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for i in ("anatomy","ledger","transcription","proof"):p.add_argument(i,type=Path)
    p.add_argument("pose_captures",type=Path,nargs="+",help="one capture for each observed original frame")
    a=p.parse_args()
    try:
        need(1<=len(a.pose_captures)<=2,"one or two distinct pose captures required")
        captures={}
        for path in a.pose_captures:
            x=roster(path); f=x[0]["frame"];need(f not in captures,"duplicate pose capture");captures[f]=x
        payload=safe_json(read(a.transcription,256*1024)[0])
        proof=read(a.proof,32*1024*1024)[1]
        result=normalize(payload,proof,captures,layout(source(a.anatomy,ANATOMY),source(a.ledger,LEDGER)))
        out=json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        need(len(out.encode())<=256*1024,"checker input exceeds size limit")
    except (Invalid,ValueError,KeyError,TypeError,IndexError,OSError) as e:
        raise SystemExit(f"REJECTED: {e}") from None
    print(out)
if __name__=="__main__": main()
