"""Static cross-tab of existing exact native R11 inventory: no scene load."""
from hashlib import file_digest
import json
from pathlib import Path
import sys

P=Path(sys.argv[1]);O=Path(sys.argv[2])
assert not O.exists()
H=lambda p:file_digest(Path(p).open("rb"),"sha256").hexdigest()
assert H(P)=="617ec45af06e1e93a81509c28d704fc083da8d4e331d2f50f067a77079dccaee"
doc=json.loads(P.read_text())
assert doc["archive_sha256"]=="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
ACTORS=("Acer | cohort stations 3","Acer | cohort stations 4","Kaede | paired samaras")
S={};tracking={}
for label,s in doc["samples"].items():
    exact_sets={
      "R8 nineteen foliage palette legacy labels":lambda r:r["source"].startswith("Leaf · seven lobes · "),
      "R7 landed dry Windrow palette":lambda r:r["source"].startswith("Windrow · "),
      "valve-named prototypes anatomy not inferred":lambda r:r["source"].startswith("Valves | ")}
    dd={}
    for name,test in exact_sets.items():
        rows=[r for r in s["instance_prototypes"] if test(r)]
        dd[name]=dict(distinct_source_names=len({r["source"] for r in rows}),native_occurrences=sum(x["occurrences"] for x in rows),
                     expanded_triangles=sum(x["triangles"] for x in rows),exact_names=sorted({r["source"] for r in rows}))
    S[label]=dict(frame=s["frame"],groups=dd,active_instance_occurrences=s["classification_totals"]["instance_occurrences"])
    actors=dict(s["top_30_owners"])
    tracking[label]={a:actors.get(a) for a in ACTORS}
    # Prefix membership is explicitly distinct. Do not count spring valves,
    # tracked cohorts or all leaves by their historical category bucket alone.
    assert sum(x["native_occurrences"] for x in dd.values())<=S[label]["active_instance_occurrences"]
live="R8 nineteen foliage palette legacy labels";dry="R7 landed dry Windrow palette";val="valve-named prototypes anatomy not inferred"
a=S["adult-summer"]["groups"];b=S["adult-winter"]["groups"]
assert a[live]["native_occurrences"]==30499 and b[live]["native_occurrences"]==0
assert a[dry]["native_occurrences"]==1796 and b[dry]["native_occurrences"]==16017
assert a[val]["native_occurrences"]==b[val]["native_occurrences"]==12592
for st in ("adult-summer","adult-winter"):
    assert tracking[st][ACTORS[2]]["direct_triangles"]==7305
    assert tracking[st][ACTORS[2]]["mesh_occurrences"]==1
# Cohort identity persists, not organ membership: native repeated triangle
# amounts and specific individual instancer/seed phase are different facts.
out=dict(schema="maple-r11-static-native-season-prototype-crosscheck/1",
 native_master_commit=doc["commit"],native_master_sha256=doc["archive_sha256"],
 source_reopened_inventory_commit="58f34da0265829d90e5ed556e319acd312a52c31",
 source_reopened_inventory_sha256=H(P),exact_native_sample_phases=S,actual_source_owners=tracking,
 proof=["Known native live-palette mesh identities: 30,499 in adult summer, zero measured in adult winter.",
        "Native Windrow palette is routed only through original resting leaf gate: 1,796 summer residuals, 16,017 winter occurrences.",
        "Paired samara-named object stayed present as a direct mesh at both sample dates (7,305 triangles each). This does not track individual seeds, actual attachment, visibility in a frame, seed flight or settlement.",
        "Some persistent valve-named occurrences (12,592 at each adult sample) explain why total winter instance counts cannot identify canopy or biology.",
        "The adult f2972 ground/clearance and recovery contact were not evaluated in the interrupted soil lane; no interpolation between these numerical seasons."],
 verdict="Season-specific native topology supports winter shedding rather than a broad statement the remaining native winter instances are green. No new defect established; no app, asset, wire, render or maturity claim.")
O.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(H(O))
