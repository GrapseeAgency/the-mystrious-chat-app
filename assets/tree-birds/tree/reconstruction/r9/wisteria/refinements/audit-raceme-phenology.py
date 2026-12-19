"""Measure real base-to-tip openings in the published R9's original corollas.

No retiming, colour change, new flowers or binary save. Native lamina
transmittance is reported as node evidence; it is not a render claim.
Source checkpoint only; exact R9 native phenology audit has not yet run.
"""
import hashlib
import json
from pathlib import Path
import statistics

import bpy

R9="b46a87e60edb7032f768e84161f7a4c26959bd7b4a16fbe096b873d0ff2401e7"
WINDOWS=((665,765),(1017,1092))


def crossings(curve, lo, hi):
    # The source stores closed-bud shape weight, not fruit or object visibility.
    t=lo
    old=curve.evaluate(t)
    out=[]
    for i in range(1,4*(hi-lo)+1):
        u=lo+i/4
        new=curve.evaluate(u)
        if old>.5>=new:
            a,b=t,u
            for _ in range(18):
                v=(a+b)/2
                if curve.evaluate(v)>.5:a=v
                else:b=v
            out.append((a+b)/2)
        t,old=u,new
    return out


def action_curve(o):
    key=o.data.shape_keys
    if key is None or key.animation_data is None or key.animation_data.action is None:
        return None
    closed=key.key_blocks.get("In bud")
    if closed is None:
        return None
    return key.animation_data.action.fcurves.find(closed.path_from_id("value"))


def station(o,frame=711):
    anim=o.animation_data
    action=anim.action if anim else None
    z=action.fcurves.find("location",index=2) if action else None
    return float(z.evaluate(frame) if z else o.location.z)


def overlaps(mat):
    if not mat or not mat.use_nodes:
        return None
    n=mat.node_tree.nodes
    polys=[x for x in n if x.type=="BSDF_TRANSLUCENT"]
    return {"name":mat.name,"translucent_lobes":len(polys),
            "translucency_has_link":any(x.outputs[0].is_linked for x in polys)}


def run():
    d,s=bpy.data,bpy.context.scene
    with Path(d.filepath).open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==R9
    assert (s.frame_start,s.frame_end)==(1,1092)
    retained=[o for o in s.objects if o.type=="MESH" and o.parent and
              ("Floret" in o or "Kasumi pair" in o) and action_curve(o)]
    assert len(retained)>2500, "original corolla controls not found"
    families={}
    for ob in retained:
        families.setdefault(ob.parent.name,[]).append(ob)
    report=[]
    for parent,leaves in families.items():
        if len(leaves)<8:
            continue
        ranked=sorted(leaves,key=lambda o:(-station(o),o.name))
        depth=[station(o) for o in ranked]
        if depth[0]-depth[-1]<.035:
            continue
        starts=[]
        for o in ranked:
            c=action_curve(o)
            w=[crossings(c,*window) for window in WINDOWS]
            if not all(len(p)==1 for p in w):
                break
            starts.append([x[0] for x in w])
        if len(starts)!=len(ranked):
            continue
        halves=[]
        for i in (0,1):
            t=[p[i] for p in starts]
            split=len(t)//3
            proximal=statistics.median(t[:split])
            distal=statistics.median(t[-split:])
            halves.append({"base_group_median_frame":round(proximal,4),
                           "tip_group_median_frame":round(distal,4),
                           "base_to_tip_median_delta_frames":round(distal-proximal,4),
                           "adjacent_inversions":sum(b+1e-4<a for a,b in zip(t,t[1:])),
                           "same_raceme_control_frames":[round(t[j],4)
                               for j in (0,len(t)//4,len(t)//2,3*len(t)//4,len(t)-1)]})
        report.append({"native_raceme":parent,"floret_count":len(ranked),
                       "depth_m":round(depth[0]-depth[-1],5),"blooms":halves})
    assert len(report)>=12,("only qualified native hanging clusters",len(report))
    candidates=sorted(report,key=lambda r:(sum(x["adjacent_inversions"] for x in r["blooms"]),
        -min(x["base_to_tip_median_delta_frames"] for x in r["blooms"]),
        -r["depth_m"],r["native_raceme"]))
    views=[r for r in candidates if all(h["base_to_tip_median_delta_frames"]>1.5
                                       for h in r["blooms"])][:4]
    assert len(views)==4,"insufficient confirmed base-first double-season views"
    tissue={m.name:m for ob in retained for m in ob.data.materials if m and m.use_nodes}
    optical=[o for name,m in sorted(tissue.items()) if (o:=overlaps(m)) and o["translucent_lobes"]]
    print("FUJIDANA EXISTING BLOOM AUDIT "+json.dumps(
        {"exact_source_sha256":R9,"native_corollas":len(retained),"native_qualified_racemes":len(report),
         "review_racemes":views,"source_petals_transmittance":optical,
         "frames_are_compressed_artist_calendar":True,"no_retime_or_relight":True},
        sort_keys=True),flush=True)


if __name__=="__main__":
    run()
