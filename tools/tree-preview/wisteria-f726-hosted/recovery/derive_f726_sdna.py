"""Derive new f726 witnesses from the exact R10 saved state, never from depsgraph or old digests.

Invocation: python3 -B derive_f726_sdna.py DECODED_MASTER EXACT_IDENTITY_SEEDS NEW_OUTPUT_DIR
Requires the checked-in/privately preserved read_blender_sdna.py next to this script.
Output serializers deliberately differ from the unavailable historical serializers.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import re

from read_blender_sdna import Blend, Row, need, hashlib, math

MASTER = "89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SEED = "4f2d605ca39246e17043099d0b4999dd4dbe5c8b271a727b486eea5a71986d80"
SCENE = "Ochiba • Japanese wisteria"
CAMERA = "20 · Wisteria | full specimen"
FRAME = 726
SHOULDERS = {f"Shoulder {i} · support pivot": i for i in range(6)}
LOADS = {f"Yuragi · raceme load {i:02}" for i in range(1,31)}
EXPECTED_COUNTS = [37,34,37,40,14,17]

def uint(b,row,n):
    return b.num(row,n,{1:"B",2:"H",4:"I"}[b.field(row,n).unit])

def clear(b,row,n):
    l=b.embed(row,n)
    return b.ptr(l,"first")==b.ptr(l,"last")==0

def get_action(b,o):
    adp=b.ptr(o,"adt")
    if not adp:return None, None
    ad=b.row(adp,"AnimData")
    need(clear(b,ad,"nla_tracks") and clear(b,ad,"overrides")
         and not any(b.ptr(ad,x) for x in ("tmpact","act_track","actstrip")),
         "NLA/override complex visibility: "+b.id(o))
    p=b.ptr(ad,"action")
    if not p:return ad, None
    a=b.row(p,"bAction")
    need(not any(uint(b,a,x) for x in ("layer_array_num","slot_array_num","strip_keyframe_data_array_num")),
         "Layered action outside exact legacy visibility reducer: "+b.id(o))
    b.id(a)
    return ad,a

def bool_keys(b,c):
    need(uint(b,c,"array_index")==0 and not b.ptr(c,"driver") and not b.ptr(c,"fpt")
         and clear(b,c,"modifiers"), "Unsupported saved hide curve")
    k=b._direct(b.ptr(c,"bezt"),"BezTriple")
    need(k.count==uint(b,c,"totvert") and k.size==k.count*b.sizes["BezTriple"] and 0<k.count<=64,
         "Unsupported saved hide key count")
    rows=[]
    for i in range(k.count):
        z=Row("BezTriple",k.start+i*b.sizes["BezTriple"],0)
        x,y=b.nums(z,"vec","f")[3:5]
        need(math.isfinite(x) and y in (0.,1.) and (not rows or x>rows[-1][0]) and uint(b,z,"ipo")==0,
             "Original hide key is not a sorted constant boolean")
        rows.append([x,int(y)])
    return rows

def visibility(b,owner,objects,lookup,floret):
    o=objects[owner]
    ad,a=get_action(b,o)
    hide={}; cflags={}
    if a:
        for c in b.list(a,"curves","FCurve",256):
            path=b.data_string(b.ptr(c,"rna_path"))
            if path not in ("hide_render","hide_viewport"):
                need("hide" not in path and not path.startswith("visible_"),
                     "Unhandled authored visibility channel: "+owner+" "+path)
                continue
            need(path not in hide and uint(b,c,"extend")==0,"Duplicate or nonconstant extrapolation hide action: "+owner)
            f=uint(b,c,"flag")
            need(not f&((1<<4)|(1<<10)),"Muted/disabled authored hide curve: "+owner)
            grp=b.ptr(c,"grp")
            if grp:
                need(not uint(b,b.row(grp,"bActionGroup"),"flag")&(1<<4),"Muted authored hide action group: "+owner)
            hide[path]=bool_keys(b,c)
            cflags[path]=f
    need(not hide or set(hide)=={"hide_render","hide_viewport"} and hide["hide_render"]==hide["hide_viewport"]
        ,
         "Nonidentical paired raw Object hide keys: "+owner)
    flags=uint(b,o,"restrictflag")
    hold={"hide_viewport":bool(flags&1),"hide_render":bool(flags&4),"hide_camera":bool(flags&8)}
    for path,kk in hide.items():
        hold[path]=bool(next((y for x,y in reversed(kk) if x<=FRAME),kk[0][1]))
    ds=list(b.list(ad,"drivers","FCurve",8)) if ad else []
    drow=None
    if ds:
        need(floret and len(ds)==1,"Unexpected saved Object driver: "+owner)
        c=ds[0]
        need(b.data_string(b.ptr(c,"rna_path"))=="delta_location" and uint(b,c,"array_index")==0,
             "Unexpected original driver target: "+owner)
        # Modifiers on this exact translation-only FCurve cannot change Object hide channels.
        # Preserve the stored modifiers, without attempting to evaluate its translation.
        driver_modifiers=[uint(b,m,"type") for m in b.list(c,"modifiers","FModifier",8)]
        need(bool(driver_modifiers),"Expected saved translation-only curve modifier")
        d=b.row(b.ptr(c,"driver"),"ChannelDriver")
        expr=b.string(d,"expression"); vv=list(b.list(d,"variables","DriverVar",2))
        need(re.fullmatch(r"bend\s*\*\s*[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?",expr,re.I)
             and math.isfinite(float(expr.split("*")[-1])) and len(vv)==1,
             "Unresolved original script expression: "+owner)
        v=vv[0]
        need(b.string(v,"name")=="bend" and uint(b,v,"num_targets")==1 and uint(b,v,"type")==0,
             "Unsupported original driver variable: "+owner)
        target_spec=b.field(v,"targets")
        t=Row("DriverTarget",v.off+target_spec.offset,0)
        controller=lookup[b.ptr(t,"id")]
        need(controller in LOADS and b.data_string(b.ptr(t,"rna_path"))=="location[0]"
             and uint(b,t,"flag")==0 and uint(b,t,"options")==0,
             "Unhandled original driver input: "+owner)
        ctrl=objects[controller]
        need(not b.ptr(ctrl,"data") and uint(b,ctrl,"type")==0,"Authored load ID is not the original Empty")
        drow={"owner":owner,"sole_saved_driver_target":"delta_location[0]","controller":controller,
              "controller_channel":"location[0]","saved_expression":expr,"authored_hide_state":"object_stored_enabled",
              "saved_translation_fmodifier_types":driver_modifiers,"nla_present":False}
    need(not any(hold.values()),"Original Object not enabled by saved flags/action at 726: "+owner+" "+str(hold))
    return {"restrictflag":flags,"visibility_action":b.id(a) if a and hide else None,
            "hold_keys":hide.get("hide_render",[]),"curve_flags":cflags,"stored_result":hold}, drow

def mods(b,o):
    rows=[];l=b.embed(o,"modifiers");p=b.ptr(l,"first");prev=0
    while p:
        need(len(rows)<16,"Oversized original floral modifier stack")
        m=b.row(p); md=b.embed(m,"modifier") if m.kind!="ModifierData" else m
        need(b.ptr(md,"prev")==prev,"Broken exact modifier stack")
        k={"type":m.kind,"name":b.string(md,"name"),"mode":uint(b,md,"mode")}
        if m.kind=="NodesModifierData":
            nt=b.row(b.ptr(m,"node_group"),"bNodeTree")
            k["node_group"]=b.id(nt)
            k["saved_node_count"]=sum(1 for _ in b.list(nt,"nodes","bNode",512))
        elif m.kind=="SubsurfModifierData":
            k.update(levels=uint(b,m,"levels"),render_levels=uint(b,m,"renderLevels"))
        else:
            raise ValueError("Unaccounted original floret modifier: "+m.kind)
        rows.append(k);prev=p;p=b.ptr(md,"next")
    need(prev==b.ptr(l,"last"),"Broken exact modifier tail")
    return rows

def generate(b,seeds):
    objects={b.id(o):o for o in b.refs("Object")}
    lookup={o.addr:n for n,o in objects.items()}
    need(len(objects)==len(lookup)==12703,"Object roster is not unique")
    parents={n:lookup.get(b.ptr(o,"parent")) for n,o in objects.items()}
    def chain(n):
        ps=[]; p=parents[n]
        while p:
            need(p not in ps and len(ps)<32,"Cycle in saved Object ancestry")
            ps.append(p);p=parents[p]
        return ps
    s=[z for z in b.refs("Scene") if b.id(z)==SCENE]
    need(len(s)==1,"Not the unique original Wisteria scene");s=s[0]
    need(lookup[b.ptr(s,"camera")]==CAMERA,"Original scene camera changed")
    markers=sorted(b.string(r,"name") for r in b.list(s,"markers","TimeMarker",256) if uint(b,r,"frame")==FRAME)
    need(markers==["Bloom","Noda canopy"],"Missing original f726 markers")
    need(not any(b.ptr(r,"camera") for r in b.list(s,"markers","TimeMarker",256)),
         "Original timeline camera-switch closure changed")
    root=b.ptr(s,"master_collection")
    v=[r for r in b.list(s,"view_layers","ViewLayer",16) if b.string(r,"name")=="ViewLayer"]
    need(len(v)==1,"Missing canonical stored ViewLayer")
    homes=defaultdict(list)
    def layer(l,path,stack,live):
        c=b.row(b.ptr(l,"collection"),"Collection")
        need(c.addr not in stack and len(path)<16,"Cycle in original collections")
        cn=b.id(c)
        next_path=path+[cn]; route_flags=[uint(b,l,"flag"),uint(b,c,"flag")]
        direct=list(b.list(c,"gobject","CollectionObject"))
        for r in direct:
            n=lookup[b.ptr(r,"ob")]
            homes[n].append((next_path,live+[route_flags]))
        children=list(b.list(l,"layer_collections","LayerCollection",64))
        saved={b.ptr(q,"collection") for q in b.list(c,"children","CollectionChild",64)}
        need(saved=={b.ptr(a,"collection") for a in children},"Mismatched original scene collection layer")
        for sub in children:layer(sub,next_path,stack|{c.addr},live+[route_flags])
    lr=list(b.list(v[0],"layer_collections","LayerCollection",16))
    need(len(lr)==1 and b.ptr(lr[0],"collection")==root,"Not the unique original scene collection")
    layer(lr[0],[],set(),[])
    K={n for n in objects if n.startswith("K • ")}
    axes={parents[n] for n in K}
    flowers={n for n in objects if parents[n] in axes}
    need(len(K)==3153 and len(axes)==179 and len(flowers)==6306,"Independent floral cohort mismatch")
    others=flowers-K
    need(all(re.fullmatch(r"[AB] · .*__raceme__9__fl[0-9]+",n) for n in others) and
         all(re.fullmatch(r"K • [0-9]{3}\.[0-9]{2}",n) for n in K) and
         all(re.fullmatch(r"[AB] · .*__raceme__9",n) for n in axes),
         "Unexpected members in original floral ownership")
    axes_sh=Counter(parents[n] for n in axes)
    need([axes_sh[n] for n in SHOULDERS]==EXPECTED_COUNTS and len(axes_sh)==6,
         "Wrong actual authored shoulder distribution")
    reps=Counter(parents[n] for n in K); paired=Counter(parents[n] for n in others)
    need(reps==paired,"Original paired direct ownership mismatch")
    # Exact support identity comes from the independently pinned source roster, not prefixes.
    support={n:r for n,r in seeds.items() if r.get("role832",r.get("role420")) in ("cedar","braid")}
    need(Counter(r.get("role832",r.get("role420")) for r in support.values())=={"cedar":32,"braid":3},
         "Wrong exact original support seed")
    roster=[]; ds=[]; sp=[]; mesh_address=set(); mod_count=Counter()
    stack_ids={}; stack_table=[]
    def stack_id(stack):
        key=json.dumps(stack,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        if key not in stack_ids:
            stack_ids[key]=len(stack_table); stack_table.append(stack)
        return stack_ids[key]
    for owner in sorted(flowers|axes|set(support)):
        obj=objects[owner]; p=chain(owner)
        paths=homes[owner]
        need(len(paths)==1,"No unique original direct collection: "+owner+" "+str(paths))
        path,cflags=paths[0]
        need(cflags[0]==[0,32] and all(f==[0,0] for f in cflags[1:]),"Unproved saved collection visibility flags: "+owner+" "+str(cflags))
        mesh=b.row(b.ptr(obj,"data"),"Mesh")
        g=b.id(mesh)
        on,d=visibility(b,owner,objects,lookup,owner in flowers)
        if d:ds.append(d)
        if owner in support:
            src=support[owner]; role=src.get("role832",src.get("role420"))
            need(src["geometry"]==g and src["parent_chain"]==p,"Original structural support identity changed: "+owner)
            sp.append(dict(name=owner,geometry_id=["Mesh",g],parents=p,path=path,role=role,hide=on))
            continue
        role="floret" if owner in flowers else "raceme_axis"
        mods_here=mods(b,obj)
        if role=="floret":
            need(mesh.addr not in mesh_address and g=="Corolla • "+owner,
                 "Wrong individual original floret geometry identity: "+owner)
            mesh_address.add(mesh.addr)
        mod_count.update((role,x["type"],x.get("node_group"),x.get("saved_node_count"),x.get("levels"),x.get("render_levels")) for x in mods_here)
        roster.append(dict(original_owner=owner,role=role,geometry=g,parent_chain=p,exact_direct_scene_collection=path,
                           shoulder=next(SHOULDERS[q] for q in p if q in SHOULDERS),hide=on,saved_geometry_modifier_stack=stack_id(mods_here)))
    need(len(ds)==1118,"Original 1,118 exclusively translation-driver visibility witnesses did not close")
    base=dict(master_sha256=MASTER,decoded_master_sha256=hashlib.sha256(b.data).hexdigest(),scene=SCENE,frame=FRAME,
              original_camera=CAMERA,original_markers=markers,
              scope="Exact saved Object ownership and authored hide channels; no evaluated visibility, flower count in frame, or native coverage.")
    return (dict(base,schema="wisteria.r10.f726-sdna-roster.v2",floral_rows=roster,original_supports=sp,
                 axis_counts_by_shoulder=EXPECTED_COUNTS, exact_saved_modifier_stack_table=stack_table,
                 actual_saved_floral_modifier_counts=[dict(role=k[0],kind=k[1],group=k[2],nodes=k[3],levels=k[4],render_levels=k[5],count=n)
                                                      for k,n in mod_count.items()]),
            dict(base,schema="wisteria.r10.f726-sdna-hide.v2",rows=ds,
                 resolved_driver_candidate_counts={"object_stored_enabled":len(ds)}))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("decoded_master",type=Path);ap.add_argument("identity_seeds",type=Path);ap.add_argument("new_output",type=Path)
    a=ap.parse_args()
    s=a.identity_seeds.read_bytes()
    need(hashlib.sha256(s).hexdigest()==SEED,"Unknown independent support identity seed")
    with a.decoded_master.open("rb") as fp:
        blend=Blend(fp)
        try:
            r,h=generate(blend,json.loads(s)["rows"])
        finally:blend.close()
    # Never overwrite old witnesses. Serialize both and check phase limits before creating output.
    out=[("f726-saved-source-eligibility-v2.json",r,5*2**20),
         ("f726-stored-hide-channel-closure-v2.json",h,512*1024)]
    bodies=[(p,(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode(),cap) for p,v,cap in out]
    need(all(0<len(v)<=cap for _,v,cap in bodies),"New compact witness exceeds reader caps "+str([(p,len(v),cap) for p,v,cap in bodies]))
    a.new_output.mkdir(mode=0o700)
    for p,v,_ in bodies:
        with (a.new_output/p).open("xb") as fh:fh.write(v)
        print(p,len(v),hashlib.sha256(v).hexdigest(),flush=True)
if __name__=="__main__":main()

