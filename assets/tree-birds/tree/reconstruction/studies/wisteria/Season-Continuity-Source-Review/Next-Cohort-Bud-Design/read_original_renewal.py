"""Pinned SDNA reads only. No bpy, evaluated geometry, native launch, save or render."""
import importlib.util, json, math, struct, sys
from pathlib import Path
spec=importlib.util.spec_from_file_location("exact_saved_source",sys.argv[1])
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
assert q.measured(Path(sys.argv[1]))=="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
src=Path(sys.argv[2]);assert q.measured(src)==q.MASTER
shoot="arm0.side0.shoot0"; host="A · "+shoot; whip=f"Whip · {shoot}"; ax={i:f"Axil · {shoot}/n{i}" for i in (3,6)}
renew=[f"Renewal · {shoot} · {i:02}" for i in range(6)]
old=[f"{host}__n{i}__leaf__9" for i in (3,6)]
q.MESHES=[host,whip,*ax.values(),*renew,*old];q.FORM=[];q.TARGET=set(q.MESHES)
a=q.static_read(src)
types,L=q.parse_dna(next(t for c,_,_,_,_,t in q.files(src) if c==b"DNA1"))
assert all(L[k][0]==L[k][2] for k in ("Scene","TimeMarker","Object"))
m={}; label={}; links={}; head=None
for c,n,adr,sd,num,d in q.files(src):
    t=types[sd] if sd<len(types) else None
    if t=="Scene" and c!=b"DATA" and q.nname(L,t,d)=="Ochiba • Japanese wisteria":
        head=struct.unpack("<QQ",q.slice_field(L,t,d,"markers"))[0]
    if t=="TimeMarker":
        m[adr]=(q.mp(L,t,d,"frame","i"),q.txt(q.slice_field(L,t,d,"name")),q.mp(L,t,d,"next","Q"))
    if t=="Object" and c!=b"DATA":
        nm=q.nname(L,t,d); label[adr]=nm
        if nm in q.TARGET: links[nm]=q.mp(L,t,d,"parent","Q")
marks={};seen=set()
while head:
    assert head not in seen;seen.add(head)
    f,n,head=m[head]
    if 790<=f<=1092: marks[n]=f
assert {n:marks[n] for n in ("Dormancy","Renewal","Return of bloom","Second flush")}=={
                     "Dormancy":978,"Renewal":1016,"Return of bloom":1044,"Second flush":1084}
rows={}
for r in a["required_actor_rows"]:
    t={k["path"]:k["source_keys"] for k in r["raw_visibility_tracks"]
       if not k["has_modifier"] and not k["has_driver"]}
    assert r["geometry_raw_type"]=="MESH" and not r["has_object_drivers"] and not r["has_NLA"]
    assert t["hide_viewport"]==t["hide_render"] and all(k["interpolation_code"]==0 for k in t["hide_render"])
    rows[r["object"]]={"parent":label[links[r["object"]]],"saved_parent_space_location":r["raw_saved_location"],
       "mesh":r["stored_mesh_source_metadata"]["source_data_name"],"raw_vertices":r["stored_mesh_source_metadata"]["raw_vertex_count"],
       "constant_both_hide_channels":[[x["frame"],x["value"]] for x in t["hide_render"]]}
assert {rows[n]["parent"] for n in (host,whip,*ax.values(),*old)}=={"Shoulder 0 · support pivot"}
assert {rows[n]["parent"] for n in renew}=={whip}
d={i:1000*math.dist(rows[whip]["saved_parent_space_location"],rows[n]["saved_parent_space_location"]) for i,n in ax.items()}
assert d[6]<.7 and d[3]>140
assert q.measured(src)==q.MASTER
print(json.dumps({"source_master_sha256":q.MASTER,"scope":"saved parent-space origin distances and authored actions/markers only, not evaluated surface attachment",
 "native_late_calendar":dict(sorted(marks.items(),key=lambda x:x[1])),
 "common_parent_whip_to_axil_origin_distance_mm":d,"selected_objects":rows},indent=2,ensure_ascii=False))
