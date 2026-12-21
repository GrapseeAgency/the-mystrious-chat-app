"""Exact saved R11 bird/seat dependency inventory, never an evaluated perch.
Usage: python read_original_perch_dependencies.py EXACT.blend audit_first_leader.py wood-scaffold-receipt.json[.gz]
"""
import contextlib,gzip,hashlib,io,json,sys
from pathlib import Path
import numpy as np
AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
WOOD_RECEIPT="dd34181bc60eb8f4b68cec39bbd74205138e844b8419e0fd6c7bcc4d9e13152f"
SEAT="Ordinary chaffinch | verified Yoshino branch seat"
LATERAL="Yoshino R9 | Living outer lateral"
SKIN="Articulated Common chaffinch"
RIG="BirdAsset"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(a):return (json.dumps(a,sort_keys=True,allow_nan=False,ensure_ascii=False,indent=2)+"\n").encode()
if sys.flags.optimize or len(sys.argv)!=4:raise SystemExit(__doc__)
src=Path(sys.argv[2]).read_bytes();assert sha(src)==AUDIT
wood=Path(sys.argv[3]).read_bytes()
if wood.startswith(b"\x1f\x8b"):wood=gzip.decompress(wood)
assert sha(wood)==WOOD_RECEIPT
published=json.loads(wood)
g={}
with contextlib.redirect_stdout(io.StringIO()) as s:
    exec(compile(src,"<exact stored R11 source helper>","exec"),g)
baseline=json.loads(s.getvalue());assert baseline["master_sha256"]==published["source_master_sha256"]==MASTER
P,U,L,B,O,I,S=(g[n] for n in ("p","ub","lb","nodes","offset","intr","lit"))
def one(code,t,prefix,name):
    row,=[b for b in g["blocks"] if b[0]==code and g["name"](t,b[-1])==prefix+name]
    return row[2],row[-1]
def members(c):return {P("CollectionObject",x,"ob") for _,x in B(L(c,"Collection","gobject"),"CollectionObject")}
def textptr(c):return S(U(c),256) if c else None
def idn(p):return g["targetid"](p)[2:] if p else None
def prop(a,name):
    root=U(P("ID",a+O("Object","id"),"properties"))
    assert root
    lb=P("ListBase",root+O("IDProperty","data")+O("IDPropertyData","group"),"first")
    result,=[v for _,v in B(lb,"IDProperty") if S(v+O("IDProperty","name"),64)==name]
    assert I(result,"IDProperty","type","b")==0
    return S(U(P("IDPropertyData",result+O("IDProperty","data"),"pointer")),I(result,"IDProperty","len"))
p={n:one(b"OB\0\0","Object","OB",n) for n in (SEAT,LATERAL,SKIN,RIG,"B04","Icosphere","EditableBird")}
_,pcol=one(b"GR\0\0","Collection","GR","Yoshino R9 | Verified mature woodland perch")
_,hcol=one(b"GR\0\0","Collection","GR","Yoshino R9 | Crown renewal and habitat")
assert members(pcol)=={p[n][0] for n in (SEAT,SKIN,RIG,"Icosphere","EditableBird")} and p[LATERAL][0] in members(hcol)
parent={n:idn(P("Object",a,"parent")) for n,(_,a) in p.items()}
assert parent[SEAT] is None and parent[RIG]==SEAT and parent[SKIN]==RIG
assert prop(p[SEAT][1],"native_branch")==LATERAL and prop(p[SEAT][1],"verified_window")=="1374-1397"
asset=prop(p[SEAT][1],"source_asset_sha256")
assert asset=="4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08"
smesh=U(P("Object",p[SKIN][1],"data"));assert g["name"]("Mesh",smesh)=="ME"+SKIN
assert (I(smesh,"Mesh","totvert"),I(smesh,"Mesh","totpoly"))==(3893,5944)
xyz,_=g["raw_attribute"](smesh,"position",3*3893,"<f4")
key=U(P("Mesh",smesh,"key"))
keys=[S(x+O("KeyBlock","name"),64) for _,x in B(L(key,"Key","block"),"KeyBlock")]
assert keys==["Basis","wing_spread.L","wing_spread.R","toes_open.L","toes_open.R","blink.L","blink.R",
              "tail_spread","grip_narrow","grip_wide","call"]
target,=[P("ArmatureModifierData",m,"object") for _,m in B(L(p[SKIN][1],"Object","modifiers"),"ModifierData")
         if I(m,"ModifierData","type")==8]
assert target==p[RIG][0]
pose=U(P("Object",p[RIG][1],"pose"))
bones={S(c+O("bPoseChannel","name"),64):idn(P("bPoseChannel",c,"custom"))
       for _,c in B(L(pose,"bPose","chanbase"),"bPoseChannel")}
assert len(bones)==11 and set(bones.values())=={"Icosphere"} and {"Foot.L","Foot.R"}<=set(bones)
assert parent["Icosphere"]==SEAT and I(p["Icosphere"][1],"Object","restrictflag","h")&4
latm=U(P("Object",p[LATERAL][1],"data"))
assert (I(latm,"Mesh","totvert"),I(latm,"Mesh","totpoly"))==(636,626)
owner_ptr,=[P("NodesModifierData",m,"node_group") for _,m in B(L(p[LATERAL][1],"Object","modifiers"),"ModifierData")
            if I(m,"ModifierData","type")==57]
assert idn(owner_ptr)=="Yoshino R9 | Native bark attachment"
q=U(owner_ptr); refs=[]
for _,n in B(L(q,"bNodeTree","nodes"),"bNode"):
    if S(n+O("bNode","idname"),64)!="GeometryNodeObjectInfo":continue
    for _,s in B(L(n,"bNode","inputs"),"bNodeSocket"):
        if S(s+O("bNodeSocket","idname"),64)!="NodeSocketObject":continue
        v=U(P("bNodeSocket",s,"default_value"));refs.append(P("bNodeSocketValueObject",v,"value"))
assert refs==[p["B04"][0]]
part,=[(i,r) for i,r in enumerate(published["source_parts_in_face_part_index_order"]) if r["source_object"]=="B04"]
assert not any(r["source_object"]==LATERAL for r in published["source_parts_in_face_part_index_order"])
def info(ty,a):
    ad=U(P(ty,a,"adt"));assert ad
    action=U(P("AnimData",ad,"action"))
    channel=[]; strips=[]; drivers=[]
    if action:
        for _,f in B(L(action,"bAction","curves"),"FCurve"):
            channel.append([textptr(P("FCurve",f,"rna_path")),I(f,"FCurve","array_index")])
    for _,t in B(L(ad,"AnimData","nla_tracks"),"NlaTrack"):
        for _,f in B(L(t,"NlaTrack","strips"),"NlaStrip"):
            strips.append({"name":S(f+O("NlaStrip","name"),64),"action":idn(P("NlaStrip",f,"act")),
                           "saved_span":[I(f,"NlaStrip",k,"f") for k in ("start","end")],
                           "track_flags":I(t,"NlaTrack","flag"),"strip_flags":I(f,"NlaStrip","flag")})
    for _,f in B(L(ad,"AnimData","drivers"),"FCurve"):
        c=U(P("FCurve",f,"driver"))
        for _,v in B(L(c,"ChannelDriver","variables"),"DriverVar"):
            for i in range(I(v,"DriverVar","num_targets","b")):
                m=v+O("DriverVar","targets")+i*g["D"]["DriverTarget"][0]
                drivers.append({"driven":textptr(P("FCurve",f,"rna_path")),
                                "real_source_id":idn(P("DriverTarget",m,"id")),
                                "source_path":textptr(P("DriverTarget",m,"rna_path"))})
    return {"saved_action":g["name"]("bAction",action)[2:] if action else None,
            "legacy_action_channels":channel,"raw_nla_not_evaluated":strips,"raw_driver_targets_not_run":drivers}
anim={n:info("Object",p[n][1]) for n in (SEAT,SKIN,RIG,LATERAL)}
ka=info("Key",key)
assert len(ka["raw_driver_targets_not_run"])==2 and all(x["real_source_id"]==SEAT for x in ka["raw_driver_targets_not_run"])
assert any(t["saved_span"][0]==1374 and t["saved_span"][1]>1397 for t in anim[RIG]["raw_nla_not_evaluated"])
assert any(t["saved_span"][0]==1374 and t["saved_span"][1]>1397 for t in ka["raw_nla_not_evaluated"])
result={"scope":"Exact stored dependency inventory of the current original Yoshino perch, no geometry exported or pose evaluated",
        "master_sha256":MASTER,"master_commit":baseline["master_commit"],
        "perch_association":{"seat_original_datablock":SEAT,"authored_native_branch_name":LATERAL,
            "association_type":"original custom native_branch string; no hard Blender parent link from seat to wood",
            "seat_label_window_authored_only":"1374-1397","source_bird_asset_sha256":asset},
        "original_object_parent_pointers":parent,"rig_custom_shape_objects":bones,
        "original_skin":{"vertices":3893,"polygons":5944,"source_unposed_xyz_sha256":sha(xyz.tobytes()),
                         "armature_modifier_target":RIG,"original_shape_keys":keys},
        "wood_bridge":{"actual_branch_gn":"Yoshino R9 | Native bark attachment","actual_Object_Info_target":"B04",
            "authored_lateral_stored_vertices":636,"authored_lateral_stored_faces":626,
            "wood_scaffold_linked_commit":"46bd11f602bcb2717f8701a71c013f18f5c17d5c",
            "wood_scaffold_B04_source_part_zero_based":part[0],"wood_scaffold_B04_xyz_sha256":part[1]["last_saved_key_xyz_sha256"],
            "perch_lateral_is_not_in_wood_scaffold":True},
        "original_motion_inputs":anim,"original_skin_key_motion_inputs":ka,
        "hold":"No same-frame stored final feather/foot and evaluated bark mesh pair. Authentic perch evidence needs a common-frame final rig/NLA + seat grip drivers and the B04-driven bark-attachment surface. Never use the custom Icosphere or B04 endpoint itself as the perch.",
        "no_native_geometry_render_or_app":True}
print(enc(result).decode(),end="")
