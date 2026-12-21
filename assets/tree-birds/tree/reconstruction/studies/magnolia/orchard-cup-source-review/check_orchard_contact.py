"""Validate externally captured evidence. Does not run Blender or authenticate the capture."""
import argparse, hashlib, json, math
from pathlib import Path

ANATOMY = "8d973c5921d6ab330565828b7e9935536aec990a1ce765ddcd33dabef245bf85"
LEDGER = "e927782a81ed9b2debc91a4128fe33e9daf0f883049233236147e09598213294"
MASTER = "9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
RUNTIME = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE = "01 • Magnolia | Orchard"
AXIS = .002
LEDGER_TOL = .01
WORLD = .002
POINT = 1e-6  # Numerical cross-check only, never a proximity-as-contact threshold.

class Invalid(ValueError):
    pass

def need(ok, why):
    if not ok: raise Invalid(why)

def sha(s):
    return (isinstance(s,str) and len(s)==64 and set(s)<=set("0123456789abcdef")
            and s!="0"*64)

def label(v):
    return isinstance(v,str) and bool(v.strip()) and len(v)<200

def number(v):
    return type(v) in (int,float) and math.isfinite(v) and abs(v)<=10000000

def point(v):
    need(isinstance(v,list) and len(v)==3 and all(number(x) for x in v),"finite x/y/z required")
    return v

def matrix(v):
    need(isinstance(v,list) and len(v)==4 and all(isinstance(r,list) and len(r)==4 and
         all(number(x) for x in r) for r in v) and v[3]==[0,0,0,1],"valid affine matrix required")
    a,b,c=[r[:3] for r in v[:3]]
    need(abs(dot(a,cross(b,c)))>1e-12,"collapsed native matrix")
    return v

def sub(a,b): return [x-y for x,y in zip(a,b)]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    x,y,z=a; u,v,w=b
    return [y*w-z*v,z*u-x*w,x*v-y*u]
def place(m,p): return [dot(r[:3],p)+r[3] for r in m[:3]]
def needref(r):
    need(isinstance(r,dict) and all(label(r.get(n)) for n in ("object","mesh"))
         and sha(r.get("mesh_sha256")),"native Object/Mesh identity and fingerprint required")
    return (r["object"],r["mesh"],r["mesh_sha256"])

def source(path,digest):
    b=Path(path).read_bytes()
    need(hashlib.sha256(b).hexdigest()==digest,"authored source digest mismatch")
    return json.loads(b)

def layout(anatomy,ledger):
    ac={c["candidate"]:c for c in anatomy["candidates"]}
    result={}
    for bank in ledger["banks"]:
        for c in bank["candidates"]:
            k=c["id"]
            result[k]=(c,bank,ac[k])
    need(len(result)==3 and set(result)==set(ac),"three original sites required")
    return result

def resolved(record, owner, c, role, atlas=None):
    need(record["owner"]==owner and record["role"]==role,"wrong carrier or organ role")
    ref=needref(record["ref"])
    need(sha(record["spreadsheet_receipt_sha256"]) and sha(record["depsgraph_receipt_sha256"]),
         "independent source pointers required")
    need(math.dist(point(record["visible_axis"]),c["authored_axis"])<=AXIS,"axis mismatch")
    for got,want in zip(point(record["season_fields"]),[*c["authored_day_bounds"],c["authored_rest_mask"]]):
        need(abs(got-want)<=.002,"season field mismatch")
    if role!="floral_casing":
        value=record["ledger"]
        need(number(value) and abs(value-c["ledger_row_base"])<LEDGER_TOL,"wrong ledger filter")
    if role=="floral_casing":
        need(ref[0].startswith("Bud ") and ref[0].endswith(" • casing and spur"),"not a floral casing")
    elif role=="heart":
        need(ref[0]==atlas["authored_heart_donor_reference"],"wrong heart donor")
    else:
        i=record["atlas_row"]
        auth={r["atlas_row"]:r for r in atlas["tepals"]}
        need(type(i) is int and i in auth and record["whorl"]==auth[i]["authored_whorl_zero_based"],
             "wrong atlas row/whorl")
        donor=f'Tepal {atlas["form"]:02}.{auth[i]["part"]:02} • attached to ground'
        need(ref[0]==donor,"wrong tepal donor")
    m=matrix(record["world_matrix"])
    owner_matrix=matrix(record["owner_matrix"])
    p=place(owner_matrix,point(record["spreadsheet_local_origin"]))
    err=record["max_world_join_error_m"]
    need(number(err) and 0<err<=WORLD,"world join uncertainty above 2 mm")
    need(math.dist(p,[r[3] for r in m[:3]])<=err,"displayed origin does not join to native matrix")
    matches=record["native_candidates"]
    need(isinstance(matches,list) and len(matches)<=1000,"invalid same-donor origin roster")
    origins=[point(x) for x in matches]
    near=[x for x in origins if math.dist(x,p)<=2*err]
    need(len(near)==1 and near[0]==[r[3] for r in m[:3]],"ambiguous world-origin join")
    return (ref,m)

def intersection(edge,tri):
    p,q=edge; a,b,c=tri
    u,v,d=sub(b,a),sub(c,a),sub(q,p)
    n=cross(u,v); nlength=math.sqrt(dot(n,n)); elength=math.dist(p,q)
    need(nlength>1e-12 and elength>1e-8,"degenerate face/edge")
    o=dot(sub(p,a),n)/nlength
    e=dot(sub(q,a),n)/nlength
    if min(o,e)>=-POINT or max(o,e)<=POINT:
        return None
    t=o/(o-e)
    hit=[x+(y-x)*t for x,y in zip(p,q)]
    # barycentric inclusion; edge/vertex grazing is indeterminate here.
    w=sub(hit,a); aa=dot(u,u); bb=dot(u,v); cc=dot(v,v)
    det=aa*cc-bb*bb
    need(det>1e-24,"degenerate barycentric solve")
    j=(dot(w,u)*cc-dot(w,v)*bb)/det
    k=(dot(w,v)*aa-dot(w,u)*bb)/det
    return hit if min(j,k,1-j-k)>1e-7 else None

def contact(e, donor, receiver, features):
    if e is None: return "unknown"
    need((e["donor_feature"],e["receiver_feature"])==features,"wrong anatomical surfaces")
    need(needref(e["donor"])==donor[0] and needref(e["receiver"])==receiver[0],"contact role/identity mismatch")
    need(sha(e["surface_selection_receipt_sha256"]) and sha(e["independent_receipt_sha256"])
         and e["surface_selection_receipt_sha256"]!=e["independent_receipt_sha256"],
         "separate feature provenance and geometric witness required")
    need(isinstance(e['other_possible_receivers'],list)
         and all(label(x) for x in e['other_possible_receivers']),"competing surfaces must be declared")
    if e['other_possible_receivers']: return "unknown"
    need(type(e["polygon_id"]) is int and e["polygon_id"]>=0 and type(e["edge_id"]) is int
         and e["edge_id"]>=0,"missing native edge/face identity")
    if e["status"] in ("not_measured","stand_off"):
        if e["status"]=="stand_off":
            n=e["signed_separation_m"];need(number(n) and n>0,"positive separation required")
        return e["status"] if e["status"]=="stand_off" else "unknown"
    need(e["status"]=="face_intersection","unrecognized contact status")
    er=e["donor_edge_local"]; tr=e["receiver_triangle_local"]
    need(len(er)==2 and len(tr)==3,"need an actual native edge and triangle")
    hit=intersection([place(donor[1],point(p)) for p in er],
                     [place(receiver[1],point(p)) for p in tr])
    need(hit is not None and math.dist(hit,point(e["independent_world_hit"]))<=POINT,
         "no corroborated interior crossing")
    return "crossing_from_supplied_geometry"

def unknown():
    return {"f9564_casing_to_wood":"unknown","f9615_heart_to_wood":"unknown",
            "same_wood_ancestry":"unknown","tepal_to_heart_by_atlas_row":{},
            "opening_aperture":"unknown","camera_visibility":"unknown"}

def wood(w):
    r=needref(w["ref"])
    chain=w["ancestry"]
    need(isinstance(chain,list) and 2<=len(chain)<=40 and all(label(x) for x in chain)
         and len(set(chain))==len(chain) and chain[0]==r[0],"unauthenticated wood ancestry")
    need(sha(w["ancestry_receipt_sha256"]),"wood provenance missing")
    return (r,matrix(w["world_matrix"])),chain

def validate(e, authored):
    need(e["class"] in ("synthetic_unit_fixture","externally_supplied_stock_viewport_evidence"),
         "declare fixture or external capture")
    need(e["scene"]==SCENE and e["master_sha256"]==MASTER and e["binary_sha256"]==RUNTIME
         and e["mode"]=="VIEWPORT" and label(e["view_layer"]),"original stock viewport scope")
    need(isinstance(e["sites"],dict) and set(e["sites"])<=set(authored),"unknown source site")
    reports={}
    for key,(c,bank,atlas) in authored.items():
        result=unknown(); reports[key]=result
        result["scoped_wood_continuity"]="unknown_or_not_supported"
        result["tepal_to_heart_by_atlas_row"]={str(t["atlas_row"]):"unknown" for t in atlas["tepals"]}
        site=e["sites"].get(key)
        if site is None: continue
        chains={}
        for field,frame,role in (("bud",9564,"floral_casing"),("cup",9615,"heart")):
            item=site.get(field)
            tag="f9564_casing_to_wood" if frame==9564 else "f9615_heart_to_wood"
            if item is None: continue
            need(item["frame"]==frame and item["view_layer"]==e["view_layer"],"mixed pose or view layer")
            native=resolved(item["organ"],bank[field+"_owner_mesh_graph"][0],c,role,atlas)
            if item.get("wood") is not None:
                w,chain=wood(item["wood"]); chains[field]=(w[0][0],chain)
                result[tag]=contact(item.get("contact"),native,w,("casing_base" if frame==9564 else "heart_base","branch_face"))
            else:
                need(item.get("contact") is None,"unresolved wood receiver")
            if field=="cup":
                seen=set()
                result["tepal_to_heart_by_atlas_row"]={str(t["atlas_row"]):"unknown" for t in atlas["tepals"]}
                for t in item.get("tepals",[]):
                    evidence=t["organ"]; i=evidence["atlas_row"]
                    need(i not in seen,"duplicate tepal atlas row");seen.add(i)
                    tepal=resolved(evidence,bank["cup_owner_mesh_graph"][0],c,"tepal",atlas)
                    released=t["days_loose"]; lost=t["lost_contact"]
                    need(number(released) and number(lost) and 0<=lost<=1,"invalid native release fields")
                    if released>0 or lost>0:
                        need(t.get("contact") is None,"released tepal cannot attest attachment")
                        result["tepal_to_heart_by_atlas_row"][str(i)]="released_in_supplied_fields"
                    else:
                        result["tepal_to_heart_by_atlas_row"][str(i)]=contact(t.get("contact"),tepal,native,("tepal_heel","receptacle_insertion"))
        if len(chains)==2:
            result["same_wood_ancestry"]="match_in_supplied_evidence" if chains["bud"]==chains["cup"] else "mismatch"
        result["scoped_wood_continuity"] = (
            "supported_by_supplied_intersections" if result["same_wood_ancestry"]=="match_in_supplied_evidence"
            and all(result[k]=="crossing_from_supplied_geometry" for k in ("f9564_casing_to_wood","f9615_heart_to_wood"))
            else "unknown_or_not_supported")
    return {"evidence_class":e["class"],"scope":
      "Input consistency only; does not authenticate stock capture, establish phase, apex opening, rendering, or pixels.",
      "sites":reports}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("anatomy","ledger","evidence"):p.add_argument(name,type=Path)
    a=p.parse_args()
    try:
        need(a.evidence.stat().st_size<=256*1024,"evidence exceeds size cap")
        payload=json.loads(a.evidence.read_bytes(),parse_constant=lambda v:need(False,"non-finite JSON"))
        out=validate(payload,layout(source(a.anatomy,ANATOMY),source(a.ledger,LEDGER)))
    except (Invalid,TypeError,KeyError,ValueError,IndexError) as e:
        raise SystemExit(f"REJECTED: {e}") from None
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))

if __name__=="__main__": main()
