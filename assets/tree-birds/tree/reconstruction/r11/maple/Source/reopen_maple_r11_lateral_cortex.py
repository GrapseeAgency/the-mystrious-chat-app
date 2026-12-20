"""Cold verify a saved Maple R11 scratch derivative, no input or Blender saves."""
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import maple_r11_lateral_cortex as g


def main():
    args=sys.argv[sys.argv.index("--")+1:]
    g.require(len(args)==3,"Expected author receipt, exact R10 closure helper, and new cold receipt")
    author_path,helper,new_receipt=(Path(a).resolve() for a in args)
    g.require(not new_receipt.exists() and new_receipt!=Path(bpy.data.filepath).resolve(),
              "refusing receipt replacement")
    r=json.loads(author_path.read_text())
    candidate=Path(bpy.data.filepath)
    g.require(r["source_sha256"]==g.BASE and g.file_sha(candidate)==r["candidate_sha256"]
              and candidate.stat().st_size==r["candidate_bytes"],"cold input is not exact saved R11")
    saved=bpy.data.texts.get(g.NAME)
    g.require(saved is not None,"missing native saved R11 evidence")
    embedded=json.loads(saved.as_string())
    for k,v in embedded.items():
        g.require(r[k]==v,("embedded native proof mismatch",k))
    scene=bpy.data.scenes[g.SCENE]
    roots={o["source_organ_id"]:o for o in scene.objects if o.type=="MESH" and o.name.startswith("Wood ")
           and isinstance(o.get("source_organ_id"),str)}
    calibration=g.native_calibration(scene,roots)
    g.require(calibration==r["native_calibration"],"reopened original donor profile changed")
    # Canonicalize runtime tuples to the exact JSON representation from the author.
    graph=json.loads(json.dumps(g.shader_evidence()))
    g.require(graph==r["material"],"reopened source shader or its scene action clock changed")
    donors=g.original_donor_digest(roots)
    if r.get("original_donor_fields_sha256"):
        g.require(donors==r["original_donor_fields_sha256"],"original fields not exact on cold")
    group=bpy.data.collections[g.GROUP]
    targets=sorted((o for o in group.objects if o.name.startswith("Lateral | ")),key=lambda o:o.name)
    g.require(len(targets)==r["exact_laterals_repaired"]==492,"candidate lost native group members")
    ledger=g.fields_from_parents(scene,targets,roots,calibration,candidate=True)
    by_name={}
    extrema={k:[float("inf"),-float("inf")] for k in g.FIELDS}
    point_values=0
    topology=set()
    sources=set()
    for o,wanted,p in ledger:
        by_name[o.name]=o,wanted
        topology.add((p["native_rings"],p["radial_vertices"],p["cap_stations"]))
        sources.add(p["parent"])
        for k,q in wanted.items():
            observed=g.field(o,k)
            g.require(len(q)==len(observed) and max(abs(x-y) for x,y in zip(q,observed))<.0005,
                      (o.name,k,"cold field does not carry the original donor profile and inherited light"))
            point_values+=len(observed)
            extrema[k][0]=min(extrema[k][0],min(observed))
            extrema[k][1]=max(extrema[k][1],max(observed))
    witness=list((by_name[q["lateral"]],q["after"]) for q in r["sample_receipts"])
    dep=g.r10_helper(helper).temporary_scene(scene,[a[0] for a,_ in witness])
    cold=[]
    for (o,fields),after in witness:
        actual=g.matrix_hash(o,dep,[a["frame"] for a in after],True,fields)
        g.require(actual==after,(o.name,"cold native-evaluated field/geometry/visibility receipt changed"))
        cold.append(dict(lateral=o.name,frames=actual))
    result=dict(schema="maple-r11-native-lateral-cortex-cold-v1",source_sha256=g.BASE,
                reopened_native_sha256=r["candidate_sha256"],reopened_native_bytes=r["candidate_bytes"],
                original_cortex_shader_and_clock=graph,original_axis_field_sha256=donors,
                original_axes_revalidated=len(roots),laterals_reopened=len(ledger),
                exact_native_parents=len(sources),tube_signatures=sorted(topology),
                point_fields_revalidated=2*len(ledger),individual_point_values_revalidated=point_values,
                actual_field_extrema=extrema,real_reopened_poses=sum(len(x["frames"]) for x in cold),
                native_poses=cold,visual_acceptance=False,app_integration=False)
    with new_receipt.open("x") as output:
        output.write(json.dumps(result,indent=2)+"\n")
    print("MAPLE_R11_COLD_REOPEN",result["laterals_reopened"],point_values,result["real_reopened_poses"],flush=True)


if __name__=="__main__":
    main()
