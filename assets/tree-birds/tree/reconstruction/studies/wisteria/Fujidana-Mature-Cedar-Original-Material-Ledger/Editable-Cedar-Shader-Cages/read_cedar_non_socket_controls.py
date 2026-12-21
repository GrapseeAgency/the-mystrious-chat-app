"""Static R10 Cedar non-socket authored fields; no bpy."""
import hashlib,importlib.util,json,sys
from pathlib import Path
M="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
D="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
L="222e7d8e3ee4ec00507b9ade889e699826ec35f8f49cb01950de431f1e35575f"
def sha(b):return hashlib.sha256(b).hexdigest()
def file(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(v,s):
    if not v:raise ValueError(s)
def read(p,d,ledger):
    need(p.stat().st_size==104719949 and file(p)==M and file(ledger)==L,"bad exact source")
    roles=set(json.loads(ledger.read_bytes())["exact_saved_shader_controls"])
    types,l=d.parse_dna(next(b for c,_,_,_,_,b in d.files(p) if c==b"DNA1"))
    sl=lambda t,b,k:d.slice_field(l,t,b,k)
    g=lambda t,b,k,f:d.mp(l,t,b,k,f)
    tx=lambda t,b,k:d.txt(sl(t,b,k))
    def hexfields(t,b,keys):return {k:sl(t,b,k).hex() for k in keys.split()}
    out={};role=None
    for c,_,a,it,n,b in d.files(p):
        t=types[it]
        if c!=b"DATA":
            role=None
            if t=="Material":
                key=d.nname(l,t,b)
                if key in roles:
                    need(key not in out and n==1,"duplicate target Material")
                    role=key
                    out[role]={"material_non_socket_bits":hexfields(t,b,"flag surface_render_method displacement_method thickness_mode blend_flag volume_intersection_method inflate_bounds alpha_threshold refract_depth"),
                               "nodes":{}}
        if not role or t not in ("bNodeTree","bNode","NodeTexNoise"):continue
        need(n==1 and l[t][0]==l[t][2],"unsupported selected type")
        r=out[role]
        if t=="bNodeTree":r["tree_flags_bits"]=hexfields(t,b,"flag type execution_mode precision")
        elif t=="bNode":
            k=tx(t,b,"idname")
            need(k not in r["nodes"] and not g(t,b,"id","Q") and not g(t,b,"parent","Q") and not g(t,b,"prop","Q"),"unowned/duplicated shader node")
            r["nodes"][k]=hexfields(t,b,"flag custom1 custom2 custom3 custom4")
        else:
            r["noise_control_bits"]=hexfields(t,b,"dimensions type normalize")
            bas=sl(t,b,"base")
            txm=sl("NodeTexBase",bas,"tex_mapping")
            cm=sl("NodeTexBase",bas,"color_mapping")
            need(not g("TexMapping",txm,"ob","Q"),"Noise mapping has object pointer")
            r["noise_mapping_bits"]=hexfields("TexMapping",txm,"loc rot size flag projx projy projz mapping type mat min max")
            r["noise_legacy_color_mapping_bits"]=hexfields("ColorMapping",cm,"bright contrast saturation flag blend_color blend_factor blend_type")
            r["noise_legacy_disabled_color_ramp_sha256"]=sha(sl("ColorMapping",cm,"coba"))
    need(set(out)==roles and all(len(v["nodes"])==7 and len(v["noise_mapping_bits"])==12 for v in out.values()),"outstanding graph controls")
    need(len({json.dumps(v,sort_keys=True) for v in out.values()})==1 and file(p)==M,"non-socket controls unexpectedly differ or master changed")
    return {"source_sha256":M,"exact_public_ledger_sha256":L,"cedar_non_socket_original_le_bits":out,
            "statement":"static stored non-socket controls, not visual, runtime or complete scene parity"}
if __name__=="__main__":
    p,h,receipt=map(Path,sys.argv[1:]);sys.dont_write_bytecode=True
    need(file(h)==D,"wrong known SDNA helper")
    s=importlib.util.spec_from_file_location("d",h);d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
    print(json.dumps(read(p,d,receipt),ensure_ascii=False,indent=2))
