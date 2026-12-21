"""Source-only stock Blender 4.3.2 recipe: create a detached branchlet material from portable data.

No original file, native append, renderer, save, or broader scene binding.
Call build_branchlet_material(portable_json_gz) in an empty factory process.
The returned material is not assigned; failure leaves no created material/group/action.
"""
import gzip,hashlib,json,struct
from pathlib import Path
import bpy

ARCHIVE="af2122140a502d66c369b0e6a0eb0ad293b870332351b251f34f9346cdc9f053"
DECODED="38107a99830247e8d1fccb104f321a9526c644e083328585f7b41ce1769a0648"
BLENDER="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
HGRAPH=("80c739a8e586cc37dcd55ea96f90904011b245909182c5a7978bc5cca364bcec","54561e84b12c428f1d9d7da1e01df12a35911871a609e400db7b2b64428adedc")
HKEYS="d167c6c9d31e297374e7ad3ab10e5fbe9efd11dc0860926cb8264ac73ea5399f"
CORK="Yoshino | cork lines"
MAT="Fine reddish cherry branchlet"
ACTION="Yoshino | cork linesAction"
GROUP_TYPES={"NodeSocketColor","NodeSocketFloat","NodeSocketVector"}
DEFAULT_TYPES={"bNodeSocketValueRGBA":4,"bNodeSocketValueFloat":1,"bNodeSocketValueVector":3}

def need(ok,why):
    if not ok:raise ValueError(why)

def sha(b):return hashlib.sha256(b).hexdigest()
def plain(a):return a["value"] if isinstance(a,dict) else a
def plain_result(x):return tuple(x) if not isinstance(x,(int,float,str,bool)) else x
def setter(o,k,v):
    if isinstance(v,list):v=tuple(v)
    if plain_result(getattr(o,k))!=v:setattr(o,k,v)
    need(plain_result(getattr(o,k))==v,"RNA setting changed: "+k)

def exact_default(o,k,r,n):
    value=r["value"];seq=[value] if n==1 else value
    need(seq is not None and struct.pack("<"+"f"*n,*seq).hex()==r["little_endian_hex"],"invalid saved float descriptor")
    actual=getattr(o,k)
    check=lambda v:struct.pack("<"+"f"*n,*([v] if n==1 else list(v))).hex()
    if check(actual)!=r["little_endian_hex"]:setattr(o,k,value)
    need(check(getattr(o,k))==r["little_endian_hex"],"RNA changed exact saved value: "+k)
def default(sock,descriptor):
    if descriptor is None:
        need(not hasattr(sock,"default_value"),"unaccounted default-value socket")
        return
    n=DEFAULT_TYPES[descriptor["dna_type"]]
    exact_default(sock,"default_value",descriptor["saved_fields"]["value"],n)

def ramp(native,r):
    need((r["ipotype"],r["color_mode"],r["ipotype_hue"])==(0,0,0) and 2<=r["tot"]<=32,"unsupported saved ramp encoding")
    setter(native,"interpolation","LINEAR");setter(native,"color_mode","RGB");setter(native,"hue_interpolation","NEAR")
    want=r["data"][:r["tot"]]
    while len(native.elements)>2:native.elements.remove(native.elements[-1])
    for k in want[2:]:native.elements.new(plain(k["pos"]))
    # Edit starting from indices and preserve RNA object references while position reorders the elements.
    spots=list(native.elements)
    for elem,k in zip(spots,want):
        exact_default(elem,"position",k["pos"],1)
        color=[k[x] for x in ("r","g","b","a")]
        exact_default(elem,"color",{"value":[plain(x) for x in color],"little_endian_hex":"".join(x["little_endian_hex"] for x in color)},4)
    # The originally stored order, not just a set of equal positions, is required.
    for elem,k in zip(native.elements,want):
        need(struct.pack("<f",elem.position).hex()==k["pos"]["little_endian_hex"]
             and struct.pack("<4f",*elem.color).hex()=="".join(k[x]["little_endian_hex"] for x in ("r","g","b","a")),
             "saved ramp order/equal-position ties could not be preserved")
def tex_base(n,base):
    t=base["tex_mapping"];c=base["color_mapping"]
    need((t["flag"],t["mapping"],t["ob"],t["projx"],t["projy"],t["projz"],t["type"])==(0,0,None,1,2,3,0)
         and plain(t["mat"])==[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.],"unsupported saved derived mapping context")
    for prop,key in {"translation":"loc","rotation":"rot","scale":"size","min":"min","max":"max"}.items():
        exact_default(n.texture_mapping,prop,t[key],3)
    for key,value in {"mapping":"FLAT","mapping_x":"X","mapping_y":"Y","mapping_z":"Z","vector_type":"POINT",
                      "use_min":False,"use_max":False}.items():setter(n.texture_mapping,key,value)
    need((c["blend_type"],c["flag"])==(0,0),"unsupported saved color mapping")
    setter(n.color_mapping,"use_color_ramp",False);setter(n.color_mapping,"blend_type","MIX")
    for prop,key in {"brightness":"bright","contrast":"contrast","saturation":"saturation","blend_factor":"blend_factor"}.items():
        exact_default(n.color_mapping,prop,c[key],1)
    exact_default(n.color_mapping,"blend_color",c["blend_color"],3)
    ramp(n.color_mapping.color_ramp,c["coba"])

def configure(n,r,group):
    typ=r["type"];one,two=r["custom1"],r["custom2"]
    st=r["storage"];z=st["saved_fields"] if st else None
    need(r["parent_node"] is None and plain(r["custom3"])==plain(r["custom4"])==0,"unsupported opaque original node state")
    need(r["flag"] in {65539,65619,65603},"unexpected native node flags")
    setter(n,"mute",False);setter(n,"hide",False)
    if typ=="ShaderNodeGroup":
        need(r["linked_id"]==CORK and group is not None and (one,two)==(0,0),"wrong group relationship");n.node_tree=group
    elif typ=="ShaderNodeMath":
        need(two==0,"unknown Math controls");setter(n,"operation",{0:"ADD",1:"SUBTRACT",2:"MULTIPLY"}[one]);setter(n,"use_clamp",False)
    elif typ=="ShaderNodeVectorMath":
        need((one,two)==(2,0),"unknown vector controls");setter(n,"operation","MULTIPLY")
    elif typ=="ShaderNodeMixRGB":
        need(two==0,"unsupported Mix flags");setter(n,"blend_type",{0:"MIX",2:"MULTIPLY"}[one])
        setter(n,"use_alpha",False);setter(n,"use_clamp",False)
    elif typ=="ShaderNodeMapRange":
        need(st["dna_type"]=="NodeMapRange" and (one,two,z["clamp"],z["data_type"])==(1,0,1,10),"wrong saved map-range controls")
        setter(n,"data_type","FLOAT");setter(n,"interpolation_type",{2:"SMOOTHSTEP",3:"SMOOTHERSTEP"}[z["interpolation_type"]])
        setter(n,"clamp",True)
    elif typ=="ShaderNodeTexNoise":
        need(st["dna_type"]=="NodeTexNoise" and (one,two,z["dimensions"],z["normalize"],z["type"])==(0,0,3,1,1),"wrong noise controls")
        setter(n,"noise_dimensions","3D");setter(n,"noise_type","FBM");setter(n,"normalize",True);tex_base(n,z["base"])
    elif typ=="ShaderNodeTexVoronoi":
        need(st["dna_type"]=="NodeTexVoronoi" and (one,two,z["dimensions"],z["distance"],z["coloring"],z["normalize"])==(0,0,3,0,0,0),"wrong Voronoi controls")
        setter(n,"voronoi_dimensions","3D");setter(n,"feature",{0:"F1",3:"DISTANCE_TO_EDGE"}[z["feature"]])
        setter(n,"distance","EUCLIDEAN");setter(n,"normalize",False);tex_base(n,z["base"])
    elif typ=="ShaderNodeAttribute":
        need(st["dna_type"]=="NodeShaderAttribute" and (one,two,z["type"])==(0,0,0) and z["name"] in {"yd_cork_chart","yd_cork_tissue"},"wrong authored field identity")
        setter(n,"attribute_type","GEOMETRY");setter(n,"attribute_name",z["name"])
    elif typ=="ShaderNodeValToRGB":
        need(st["dna_type"]=="ColorBand" and (one,two)==(0,0),"wrong original ramp settings");ramp(n.color_ramp,z)
    elif typ=="ShaderNodeBump":
        need((one,two)==(0,0),"unsupported bump flags");setter(n,"invert",False)
    elif typ=="ShaderNodeBsdfPrincipled":
        need((one,two)==(4,4),"wrong original BSDF parameters");setter(n,"distribution","MULTI_GGX");setter(n,"subsurface_method","RANDOM_WALK")
    elif typ=="ShaderNodeOutputMaterial":
        need((one,two)==(0,0) and r["flag"]&64,"wrong original material output");setter(n,"target","ALL");setter(n,"is_active_output",True)
    elif typ=="NodeGroupOutput":
        need((one,two)==(0,0) and r["flag"]&64,"wrong original group output");setter(n,"is_active_output",True)
    elif typ=="ShaderNodeTexCoord":
        need((one,two)==(0,0) and n.object is None,"unexpected mapped-object coordinate context");setter(n,"from_instancer",False)
    elif typ in {"NodeGroupInput","ShaderNodeValue","ShaderNodeSeparateXYZ","ShaderNodeNewGeometry"}:
        need((one,two)==(0,0) and st is None,"unknown native node state")
    else:raise ValueError("unmapped exact node type "+typ)

def interface(tree,rows):
    need(len(rows)==9,"wrong source interface count")
    # Native Socket_N identifiers originate in original creation UID order,
    # not the display order. Require exact IDs, then move by recorded interface order.
    old={}
    for r in sorted(rows,key=lambda x:int(x["identifier"].split("_")[-1])):
        need(r["flag"] in {1,2} and r["socket_type"] in GROUP_TYPES and
             r["default_input"]==r["attribute_domain"]==0 and r["default_attribute_name"] is None,"unsupported interface semantics")
        item=tree.interface.new_socket(name=r["name"],in_out={1:"INPUT",2:"OUTPUT"}[r["flag"]],socket_type=r["socket_type"],
                                       description=r["description"] or "")
        need(item.identifier==r["identifier"],"stock interface did not recreate exact UID")
        old[r["identifier"]]=item
        default(item,r["data"])
        sd=r["data"]["saved_fields"]
        if "min" in sd:
            need(sd.get("subtype")==0,"unproved interface subtype")
            for key in ("min","max"):
                v=sd[key]
                if hasattr(item,key+"_value"):exact_default(item,key+"_value",v,1)
                else:need(abs(v["value"])==3.4028234663852886e38,"omitted interface bounds are nondefault")
    for idx,r in enumerate(rows):
        if tree.interface.items_tree[idx].identifier!=r["identifier"]:tree.interface.move(old[r["identifier"]],idx)
    need([i.identifier for i in tree.interface.items_tree]==[r["identifier"] for r in rows],"original interface display order differs")

def graph(tree,source,group,pin):
    by={}
    for i,r in enumerate(source["nodes"]):
        n=tree.nodes.new(r["type"]);n.name=f"Temp original node {i}";by[r["name"]]=n
    for r in source["nodes"]:
        n=by[r["name"]];n.name=r["name"];n.label=r["label"]
        need(n.name==r["name"],"original node name collision")
        configure(n,r,group)
    sockets={}
    for r in source["nodes"]:
        n=by[r["name"]]
        for wing in ("inputs","outputs"):
            actual=getattr(n,wing); s0=r[wing]
            need(len(actual)==len(s0),"stock socket count differs: "+n.name)
            for s,c in zip(actual,s0):
                need((s.identifier,s.name,s.bl_idname)==(c["identifier"],c["name"],c["idname"]),
                     "stock socket correspondence differs: "+n.name)
                k=(n.name,wing,s.identifier)
                need(k not in sockets,"source socket identifier ambiguous")
                default(s,c["default"]);sockets[k]=s
    for x in source["links"]:
        f,fs,t,ts=x["link"]
        need(x["flag"]==2 and x.get("multi_input_sort_id",0)==0,"unsupported original muted/multi-link")
        a,b=sockets[(f,"outputs",fs)],sockets[(t,"inputs",ts)]
        need(not b.is_linked and not b.is_multi_input,"stock link layout differs")
        link=tree.links.new(a,b,verify_limits=True)
        need(link.from_socket==a and link.to_socket==b,"stock link remapped")
    actual=[sorted((n.name,n.bl_idname) for n in tree.nodes),
            sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in tree.links)]
    need(sha(json.dumps(actual,separators=(",",":"),ensure_ascii=False).encode())==pin==source["structure_sha256"],
         "final exact graph/socket digest differs")

def add_action(group,action,a):
    need(a["name"]==ACTION and a["rna_path"]=='nodes["Value"].outputs[0].default_value' and
         a["fcurve_settings"]=={"array_index":0,"auto_smoothing":1,"color_mode":0,"extend":0,"flag":7},
         "stock authored action settings out of scope")
    f=action.fcurves.new(a["rna_path"],index=0)
    setter(f,"auto_smoothing","CONT_ACCEL");setter(f,"extrapolation","CONSTANT");setter(f,"color_mode","AUTO_RAINBOW")
    rows=a["bezier_triple_control_records"];need(len(rows)==30,"source key count changed")
    f.keyframe_points.add(len(rows))
    for key,r in zip(f.keyframe_points,rows):
        need((r["ipo"],r["h1"],r["h2"],r["easing"])==(1,4,4,0),"unmapped source animation modes")
        v=plain(r["vec"])
        key.co=(v[3],v[4]);key.interpolation="LINEAR";key.easing="AUTO";key.handle_left_type="AUTO_CLAMPED";key.handle_right_type="AUTO_CLAMPED"
        for k in ("amplitude","back","period"):exact_default(key,k,r[k],1)
        key.handle_left=(v[0],v[1]);key.handle_right=(v[6],v[7])
    f.update()
    valid=sha(b"".join(struct.pack("<6f",*key.handle_left,*key.co,*key.handle_right) for key in f.keyframe_points))
    need(valid==HKEYS==a["key_and_handle_xy_sha256"],"stock key update changed original keys/handles; reconstruction held")
    track=group.animation_data_create();track.action=action
    need(track.action==action and not track.drivers and not track.nla_tracks,"original shader action not owned by cork group")

def build_branchlet_material(portable_json_gz):
    need(not bpy.data.filepath and bpy.app.version==(4,3,2) and not bpy.data.materials and not bpy.data.node_groups and
         not bpy.data.actions and not bpy.data.libraries,"requires unmodified empty factory process")
    with Path(bpy.app.binary_path).open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==BLENDER,"wrong stock 4.3.2 executable")
    b=Path(portable_json_gz).read_bytes();need(sha(b)==ARCHIVE,"wrong approved archive")
    raw=gzip.decompress(b);need(sha(raw)==DECODED,"wrong decoded original source")
    p=json.loads(raw)
    clock=p["clock"]["saved_fields"]
    need((clock["sfra"],clock["efra"],clock["frs_sec"],plain(clock["frs_sec_base"]))==(1,1702,24,1.)
         and p["original_material"]==MAT and p["original_source_part"]==2,"wrong original clock or branchlet")
    a,b=p["material_root_graph"],p["original_cork_group_graph"]
    need((len(a["nodes"]),len(a["links"]),len(b["nodes"]),len(b["links"]))==(35,43,86,120),"wrong original graph sizes")
    mat=group=action=None
    try:
        mat=bpy.data.materials.new(MAT);mat.use_nodes=True
        group=bpy.data.node_groups.new(CORK,"ShaderNodeTree")
        action=bpy.data.actions.new(ACTION)
        s=p["material_stored_settings"]
        need((s["blend_flag"],s["blend_method"],s["displacement_method"],s["surface_render_method"],s["use_nodes"])==(64,0,0,0,1),
             "unknown original material settings")
        setter(mat,"surface_render_method","DITHERED")
        setter(mat,"displacement_method","BUMP")
        setter(mat,"use_transparent_shadow",True)
        for key in ("use_backface_culling","use_backface_culling_shadow","use_thickness_from_shadow","use_raytrace_refraction"):
            setter(mat,key,False)
        setter(mat,"use_transparency_overlap",True)
        setter(mat,"use_backface_culling_lightprobe_volume",True)
        for key in ("metallic","roughness"):exact_default(mat,key,s[key],1)
        interface(group,b["group_interface_in_saved_order"])
        graph(group,b,None,HGRAPH[1])
        need(not a["group_interface_in_saved_order"],"unaccounted material root interface")
        mat.node_tree.nodes.clear(); graph(mat.node_tree,a,group,HGRAPH[0])
        add_action(group,action,p["cork_action"])
        return mat,{"original_frame_start":1,"original_frame_end":1702,"fps":24,"fps_base":1.0,
                    "visible_or_procedural_parity_verified":False,"not_bound_to_original_placement":True}
    except BaseException:
        if mat is not None:bpy.data.materials.remove(mat,do_unlink=True)
        if group is not None:bpy.data.node_groups.remove(group,do_unlink=True)
        if action is not None:bpy.data.actions.remove(action,do_unlink=True)
        raise
