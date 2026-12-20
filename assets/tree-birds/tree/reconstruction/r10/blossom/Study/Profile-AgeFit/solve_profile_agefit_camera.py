"""Fit only training ages, then fail closed against previously held native envelopes."""
import json,math
from pathlib import Path
from hashlib import file_digest
import sys

ANCHOR=(.50,.085)
SAFE=(.055,.060,.945,.945)
PAD=1.115
SHA="8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"

def need(x):
    root=x["world_origin_uv"];lo=x["uv_min"];hi=x["uv_max"]
    return max((root[0]-lo[0])/(ANCHOR[0]-SAFE[0]),(hi[0]-root[0])/(SAFE[2]-ANCHOR[0]),
               (root[1]-lo[1])/(ANCHOR[1]-SAFE[1]),(hi[1]-root[1])/(SAFE[3]-ANCHOR[1]))

def ease(k):
    return k*k*(3.-2.*k)

def at(keys,f):
    if f<=keys[0][0]:return keys[0][1]
    if f>=keys[-1][0]:return keys[-1][1]
    for (a,s),(b,t) in zip(keys,keys[1:]):
        if a<=f<=b:
            q=ease((f-a)/(b-a))
            return s+(t-s)*q
    raise RuntimeError(f)

def mapped(x,s):
    vv=[[(v-r)/s+q for v,r,q in zip(x[n],x["world_origin_uv"],ANCHOR,strict=True)] for n in ("uv_min","uv_max")]
    return {"lo":vv[0],"hi":vv[1],"height_px":(vv[1][1]-vv[0][1])*844.,"width_px":(vv[1][0]-vv[0][0])*390.}

def fit(path,out):
    x=json.loads(path.read_text());assert x["source_sha256"]==SHA
    ages=x["native_samples"]
    assert len(ages)==23
    train=[r for r in ages if r["split"]=="train"];held=[r for r in ages if r["split"]=="held"]
    assert len(train)==12 and len(held)==11
    assert all(a["world_origin_uv"]==ages[0]["world_origin_uv"] for a in ages)
    # The original portrait rose steadily from sapling to crown, but the fixed
    # lens cropped later ages. Use native silhouette width as the hard constraint
    # and an age-span height trajectory as a soft size guard.
    keys=[]; ceiling=0.
    for row in train:
        f=row["frame"]; y=row["uv_max"][1]-row["uv_min"][1]
        desired_height_px=235.+190.*ease(min(1.,(f-22.)/(1400.-22.)))
        visual=max(.17,y*844./desired_height_px)
        # Grow only the camera field over time. No spring/autumn zoom pump.
        ceiling=max(ceiling,need(row)*PAD,visual)
        keys.append((f,ceiling))
    rows=[]
    for age in ages:
        z=at(keys,age["frame"])
        fit=mapped(age,z)
        lo,hi=fit["lo"],fit["hi"]
        edge=min(lo[0]-SAFE[0],lo[1]-SAFE[1],SAFE[2]-hi[0],SAFE[3]-hi[1])
        rows.append({"frame":age["frame"],"split":age["split"],"scale_factor":z,"tested_original_crown":fit,
                     "normalized_safe_edge_margin":edge,"required_minimum_scale_factor":need(age)})
    sample_factors=[at(keys,f*.5) for f in range(keys[0][0]*2,keys[-1][0]*2+1)]
    assert all(b>=a-1e-9 for a,b in zip(sample_factors,sample_factors[1:]))
    max_zoom_step=max(abs(b/a-1.) for a,b in zip(sample_factors,sample_factors[2:]))
    wit={"master_sha256":SHA,"anchor_image_uv":ANCHOR,"allowed_live_crown_uv":SAFE,"training_geometry_rows":len(train),
         "held_geometry_rows":len(held),"source_geometry_receipt_sha256":file_digest(path.open("rb"),"sha256").hexdigest(),
         "optional_ortho_age_scale_factor_keys":keys,"artist_height_readability_min_px":135.,"max_one_frame_relative_zoom":max_zoom_step,
         "individual_pose_coverage":rows,"failing_held_margin":[r["frame"] for r in rows if r["split"]=="held" and r["normalized_safe_edge_margin"]<-1e-5],
         "failing_any_height_readability":[r["frame"] for r in rows if r["tested_original_crown"]["height_px"]<135.]}
    with out.open("x",encoding="utf8") as f:json.dump(wit,f,indent=2,sort_keys=True)
    print(json.dumps({"keys":keys,"held_margin_failure":wit["failing_held_margin"],
      "height_failure":wit["failing_any_height_readability"],"max_relative_one_frame_zoom":max_zoom_step,
      "min_any_tested_height_px":min(r["tested_original_crown"]["height_px"] for r in rows)},sort_keys=True))
    assert not wit["failing_held_margin"] and not wit["failing_any_height_readability"]
    assert max_zoom_step<.045
if __name__=="__main__":fit(*map(Path,sys.argv[1:]))
