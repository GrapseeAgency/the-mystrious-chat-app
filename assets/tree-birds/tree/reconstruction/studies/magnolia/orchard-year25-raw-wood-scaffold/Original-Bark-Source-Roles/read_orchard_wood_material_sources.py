"""Static Orchard material ownership and source-field metadata; does not author a look."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct

from verify_orchard_station_ledger import Source,SOURCE_SHA,SCENE,need

WOOD_SHA="fd2c9d58329fd488dd2c3e547daca479f53963a3556cdcd3e31a3ad08033224e"
COMMON={"FW Cork born": (10,4), "FW Cork coordinates": (48,12), "FW Mature cortex": (48,12)}
ROLES={
 "Silver Skin • living bark":894, "Silver Skin • warm bearing tips":122,
 "Silver Skin • grain turns into this fork":1, "Imprint | Silver Skin • living bark":6,
 "Imprint | Silver Skin • warm bearing tips":2,
}
RUNTIME_FIELDS=("Velvet crease","Forkline guide normal","Forkline light mixture")

def sha(b): return hashlib.sha256(b).hexdigest()

def read(original,source_provenance):
    need(sha(source_provenance)==WOOD_SHA,"exact published wood reference")
    proof=json.loads(source_provenance)
    need(proof["master_sha256"]==SOURCE_SHA and proof["scene"]==SCENE,"exact Orchard wood reference")
    s=Source(original)
    extra={"Material","Image","bNode","bNodeSocket","bNodeLink","bNodeSocketValueString","NodeShaderAttribute"}
    for c,p,t,n,b in s.blocks(lambda c,z,p,t,n:s.types.get(t) in extra or "ModifierData" in s.types.get(t,"")):
        ty=s.types[t];s.raw[p]=ty,b
        if ty in {"Material","Image"}:
            name=s.string(s.field(b,ty,"id"),"ID","name")[2:]
            need((ty,name) not in s.named,"ambiguous material/Image name")
            s.named[ty,name]=p
    names={p:(t,n) for (t,n),p in s.named.items()}
    t="Scene"; sc=s.by_name(t,SCENE); members,seen=set(),set()
    def walk(p):
        if p in seen:return
        seen.add(p)
        c=s.resolve(p,"Collection")
        members.update(s.pointer(z,"CollectionObject","ob") for z in s.entries(c,"Collection","gobject","CollectionObject"))
        for e in s.entries(c,"Collection","children","CollectionChild"):
            walk(s.pointer(e,"CollectionChild","collection"))
    walk(s.pointer(sc,t,"master_collection"))
    want={name for (t,name),p in s.named.items() if t=="Object" and p in members
          and re.fullmatch(r"(?:trunk(?:-[A-Za-z0-9]+)*|Root flare [0-9]{2})",name)}
    need(len(want)==1025 and want=={r["object"] for r in proof["members"]},"exact Orchard owner set")

    def layers(mesh,domain):
        cd=s.field(mesh,"Mesh",domain);p=s.pointer(cd,"CustomData","layers")
        if p==0:return {}
        b=s.resolve(p,"CustomDataLayer");w=s.layout["CustomDataLayer"][1]
        need(len(b)==w*s.integer(cd,"CustomData","totlayer"),"complete correct attribute table")
        out={}
        for i in range(0,len(b),w):
            q=b[i:i+w];name=s.string(q,"CustomDataLayer","name")
            need(name not in out,"ambiguous serialized attribute")
            out[name]=(s.integer(q,"CustomDataLayer","type"),s.pointer(q,"CustomDataLayer","data"))
        return out

    def slot(b,ty):
        n=s.integer(b,ty,"totcol"); p=s.pointer(b,ty,"mat")
        need(n==1 and p in s.raw and len(s.raw[p][1])>=8,"not one exact archived slot")
        return struct.unpack_from("<Q",s.raw[p][1])[0]

    def nodes(p):
        b=s.resolve(p,"bNodeTree")
        return list(s.entries(b,"bNodeTree","nodes","bNode"))

    def linked_graph(p,visited):
        if p in visited:return
        visited.add(p)
        graph=s.resolve(p,"bNodeTree");typ="bNode";sock="bNodeSocket";nodes0=nodes(p)
        attrs=set();groups=set();images=set();kinds=Counter();links=[]
        for x in nodes0:
            node=s.string(x,typ,"name"); k=s.string(x,typ,"idname")
            kinds[k]+=1
            pointer=s.pointer(x,typ,"id")
            if k=="ShaderNodeAttribute":
                a=s.resolve(s.pointer(x,typ,"storage"),"NodeShaderAttribute")
                attrs.add((s.string(a,"NodeShaderAttribute","name"),s.integer(a,"NodeShaderAttribute","type")))
            if k=="ShaderNodeGroup":
                need(names[pointer][0]=="bNodeTree","shader group dependency")
                groups.add(names[pointer][1]);yield from linked_graph(pointer,visited)
            if k in ("ShaderNodeTexImage","ShaderNodeTexEnvironment") and pointer:
                need(names[pointer][0]=="Image","shader image dependency")
                images.add(names[pointer][1])
        def port(link,end):
            n=s.resolve(s.pointer(link,"bNodeLink",end+"node"),typ)
            sk=s.resolve(s.pointer(link,"bNodeLink",end+"sock"),sock)
            return (s.string(n,typ,"name"),s.string(sk,sock,"identifier"))
        for q in s.entries(graph,"bNodeTree","links","bNodeLink"):
            links.append((port(q,"from"),port(q,"to")))
        yield {"named_attribute_reads":sorted(attrs),"shader_groups":sorted(groups),"image_ids":sorted(images),
               "node_type_inventory":dict(kinds),"connected_socket_names_sha256":sha(json.dumps(sorted(links),ensure_ascii=False,separators=(",",":")).encode())}

    def writes(p):
        output=[]
        for x in nodes(p):
            if s.string(x,"bNode","idname")!="GeometryNodeStoreNamedAttribute":continue
            for q in s.entries(x,"bNode","inputs","bNodeSocket"):
                if s.string(q,"bNodeSocket","identifier")!="Name":continue
                ptr=s.pointer(q,"bNodeSocket","default_value")
                n=s.string(s.resolve(ptr,"bNodeSocketValueString"),"bNodeSocketValueString","value")
                if n in RUNTIME_FIELDS:output.append(n)
        return sorted(set(output))

    groups=defaultdict(list);meta={};roles=Counter();fields=defaultdict(dict);mod_writes={};override_names={}
    needed_fields={}
    for i,r in enumerate(proof["members"]):
        name,mesh=r["object"],r["mesh"]
        need(i==r["owner_index"],"exact published owner index")
        o=s.by_name("Object",name);m=s.by_name("Mesh",mesh)
        need(s.pointer(o,"Object","data")==s.named["Mesh",mesh] and s.integer(m,"Mesh","totvert")==r["nv"]
             and s.integer(m,"Mesh","totpoly")==r["nf"],"owner mesh changed")
        base=slot(m,"Mesh"); override=slot(o,"Object")
        flags=s.raw[s.pointer(o,"Object","matbits")][1]
        f=flags[0]
        need(f in (0,1) and bool(override)==bool(f),"ambiguous object versus data slot")
        got=override if f else base
        need(names[base][0]==names[got][0]=="Material","unresolved Material owner slot")
        fallback,style=names[base][1],names[got][1]
        roles[style]+=1
        groups[(style,fallback,"OBJECT" if f else "DATA")].append(i)
        if f:override_names[name]=style
        need("material_index" not in layers(m,"pdata"),"unexpected original per-face slot buffer")
        vm=layers(m,"vdata")
        for fld,(kind,width) in COMMON.items():
            ft,p=vm[fld]
            need(ft==kind and p,"exact common POINT input field")
            needed_fields.setdefault(p,[]).append((fld,i,r["nv"]*width))
        for fld,(ft,p) in vm.items():
            if fld in COMMON:continue
            if fld.startswith("Imprint ") or fld=="Bearing Wood • terminal location":
                width={10:4,48:12}[ft]
                needed_fields.setdefault(p,[]).append((fld,i,r["nv"]*width))
        q=struct.unpack_from("<Q",s.field(o,"Object","modifiers"))[0]
        seen0=set()
        while q:
            need(q not in seen0,"wood modifier cycle");seen0.add(q);ty,x=s.raw[q]
            if ty=="NodesModifierData":
                gp=s.pointer(x,ty,"node_group")
                if gp not in mod_writes:mod_writes[gp]=(names[gp][1],writes(gp),[])
                mod_writes[gp][2].append(i)
            q=struct.unpack_from("<Q",x)[0]
    need(dict(roles)==ROLES and len(override_names)==8,"exact archived role totals")
    for _,p,_,_,b in s.blocks(lambda c,z,p,t,n:p in needed_fields):
        for name,i,nbytes in needed_fields[p]:
            need(len(b)==nbytes and i not in fields[name],"exact field byte and owner check")
            fields[name][i]=sha(b)
    need(sum(map(len,fields.values()))==sum(map(len,needed_fields.values())),"missing exact FIELD arrays")
    def field_receipt(d):
        digest=hashlib.sha256()
        for i,h in sorted(d.items()):digest.update(struct.pack("<H",i)+bytes.fromhex(h))
        return {"owner_count":len(d),"owner_plus_field_sha256_records_sha256":digest.hexdigest()}
    for name in ROLES:
        b=s.by_name("Material",name)
        meta[name]=list(linked_graph(s.pointer(b,"Material","nodetree"),set()))
    return {
      "schema":"magnolia.orchard.year25.wood-surface-source-metadata.v1","source_archive_sha256":SOURCE_SHA,
      "scene":SCENE,"wood_provenance_sha256":WOOD_SHA,"owner_count":1025,
      "nine_flares_have_original_role":"Silver Skin • living bark",
      "scope":"Exact raw material role and shader inputs only; no native evaluation, style, appearance, or render.",
      "roles":[{"effective":style,"original_mesh_fallback":base,"slot_binding":binding,"owner_indices":owners}
               for (style,base,binding),owners in sorted(groups.items())],
      "one_slot_per_owner_no_face_index_layer":True,"object_override_names":override_names,
      "admissible_raw_input_digests":{n:field_receipt(v) for n,v in sorted(fields.items())},
      "node_modifier_stored_input_candidates":[{"node_group":n,"stored_names":w,"owner_indices":v}
                for n,w,v in sorted(mod_writes.values()) if w],
      "original_shader_bindings":meta,
      "appearance_blocker":"Raw PLY has none of the shader attribute channels. Some depend on original modifier output, native shading context, and immutable node routing not reconstructed by this metadata.",
    }

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("published_wood_provenance",type=Path)
    a=p.parse_args()
    print(json.dumps(read(a.original,a.published_wood_provenance.read_bytes()),ensure_ascii=False,sort_keys=True,separators=(",",":")))
