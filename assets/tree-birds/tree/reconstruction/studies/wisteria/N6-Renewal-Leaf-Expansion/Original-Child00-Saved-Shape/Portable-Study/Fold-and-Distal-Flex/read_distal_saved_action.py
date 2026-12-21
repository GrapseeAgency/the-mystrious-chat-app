"""Read exact original child00 Key and Object FCurves. Stdout only, no Blender."""
import hashlib, importlib.util, json, math, struct, sys
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
HELPER="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
LEAF="Renewal · arm0.side0.shoot0 · 00"
WHIP="Whip · arm0.side0.shoot0"
MESH="arm5.side1__n2__leaf__9.002"
FOLD='key_blocks["Folded primordium"].value'
AIR='key_blocks["Air · distal flex"].value'

def req(ok,why):
    if not ok:raise ValueError(why)
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def bezier(points,u):
    v=1.-u
    w=(v*v*v,3*v*v*u,3*v*u*u,u*u*u)
    return tuple(sum(a*b[i] for a,b in zip(w,points)) for i in (0,1))
def estimate(keys,x):
    """Pure monotone-x control-point estimate; no Blender graph evaluation."""
    exact=[r["key"][1] for r in keys if r["key"][0]==x]
    if exact:return exact[0]
    for a,b in zip(keys,keys[1:]):
        if a["key"][0]<x<b["key"][0]:
            p=(a["key"],a["right"],b["left"],b["key"])
            req(a["interp"]==2 and all(a[0]<=b[0] for a,b in zip(p,p[1:])),
                "no safe raw monotone-time Bézier segment")
            lo,hi=0.,1.
            for _ in range(54):
                mid=(lo+hi)*.5
                if bezier(p,mid)[0]<x:lo=mid
                else:hi=mid
            return bezier(p,(lo+hi)*.5)[1]
    raise ValueError("refuse unstored extrapolation")

def read(master,helper):
    req(master.stat().st_size==104719949 and sha(master)==MASTER,"wrong original pin")
    req(helper.is_file() and not helper.is_symlink() and sha(helper)==HELPER,"wrong static helper pin")
    spec=importlib.util.spec_from_file_location("saved_sdna",helper)
    q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
    typ,L=q.parse_dna(next(t for c,_,_,_,_,t in q.files(master) if c==b"DNA1"))
    need=("Key","Mesh","Object","AnimData","bAction","FCurve","BezTriple")
    req(all(L[k][0]==L[k][2] for k in need),"unsupported saved DNA offsets")
    fields=lambda t,b,k,f:q.mp(L,t,b,k,f)
    listb=lambda t,b,k:struct.unpack("<QQ",q.slice_field(L,t,b,k))
    pool={}; found={}; msh={}; key_ids={}
    for c,n,a,v,num,d in q.files(master):
        t=typ[v]
        if t in ("Key","AnimData","bAction","FCurve"):
            req(a not in pool and num==1,"unsupported saved animation block")
            pool[a]=(t,d)
        if t in ("Object","Mesh","Key") and c!=b"DATA":
            name=q.nname(L,t,d)
            if t=="Object" and name in (LEAF,WHIP):found[name]=(a,d)
            if t=="Mesh" and name==MESH:msh[a]=d
            if t=="Key" and name=="Key.490":key_ids[a]=name
    req(set(found)=={LEAF,WHIP} and len(msh)==len(key_ids)==1,"exact identities unavailable")
    addr,mesh=next(iter(msh.items()));leaf=found[LEAF][1]; kaddr=fields("Mesh",mesh,"key","Q")
    req(fields("Object",leaf,"data","Q")==addr and fields("Object",leaf,"parent","Q")==found[WHIP][0] and kaddr in key_ids,
        "native same mesh/key/parent chain mismatch")
    def node(ptr,k):
        found,b=pool[ptr];req(found==k,"saved animation pointer type mismatch");return b
    key=node(kaddr,"Key")
    req(fields("Key",key,"from","Q")==addr,"saved key data ownership mismatch")
    raw_actions={}
    def action_records(t,b,expected_owner=None):
        a=node(fields(t,b,"adt","Q"),"AnimData")
        req(not listb("AnimData",a,"nla_tracks")[0] and not listb("AnimData",a,"drivers")[0]
            and fields("AnimData",a,"act_influence","f")==1.0,"modified blend, NLA or driver prevents inference")
        act=node(fields("AnimData",a,"action","Q"),"bAction")
        req(fields("bAction",act,"layer_array_num","i")==0,"no layered action inference")
        name=q.nname(L,"bAction",act)
        if expected_owner:req(name==expected_owner,"wrong owning key Action")
        head,tail=listb("bAction",act,"curves");seen=set();prior=0;out=[]
        while head:
            req(head not in seen and len(seen)<25,"unexpected curve inventory")
            seen.add(head)
            r=node(head,"FCurve")
            req(fields("FCurve",r,"prev","Q")==prior,"unsafe list continuity")
            get=lambda k,f:fields("FCurve",r,k,f)
            out.append((get("rna_path","Q"),get("bezt","Q"),get("totvert","i"),get("array_index","i"),
                get("flag","h"),get("extend","h"),bool(listb("FCurve",r,"modifiers")[0] or get("driver","Q"))))
            prior=head;head=get("next","Q")
        req(tail==prior,"incomplete source curve list")
        return name,out
    raw_actions["Key.490"]=action_records("Key",key,"Key.490Action")
    raw_actions[LEAF]=action_records("Object",leaf)
    needs={p for _,rows in raw_actions.values() for row in rows for p in row[:2] if p}
    req(len(needs)<=80,"bounded curve data")
    buf={}
    for c,n,a,v,num,d in q.files(master):
        if a in needs:buf[a]=(typ[v],num,d)
    req(set(buf)==needs,"saved curve payload missing")
    results={}
    for owner,(action,rows) in raw_actions.items():
        selected={}
        for p,b,count,ix,flag,ext,mod in rows:
            path=q.txt(buf[p][2])
            if path not in (FOLD,AIR,"hide_render","hide_viewport","scale"):continue
            req(not mod and 0<count<=128 and b in buf,"selected curve has modifier, driver or no stored keys")
            t,n,raw=buf[b];step=L["BezTriple"][0]
            req(t=="BezTriple" and n==count and len(raw)==n*step,"unproven Bézier storage")
            k=[]
            for i in range(count):
                item=raw[step*i:step*(i+1)]; v=fields(t,item,"vec","f")
                r={"left":v[:2],"key":v[3:5],"right":v[6:8],"interp":fields(t,item,"ipo","B")}
                req(all(math.isfinite(x) for x in v),"invalid saved key")
                k.append(r)
            req(all(a["key"][0]<b["key"][0] for a,b in zip(k,k[1:])),"unsorted shape action keys")
            req((path,ix) not in selected,"duplicate native curve")
            selected[path,ix]={"keys":k,"raw_flags":flag,"raw_extend":ext}
        results[owner]=(action,selected)
    _,ca=results["Key.490"];oa,ob=results[LEAF]
    req(set(ca)=={(FOLD,0),(AIR,0)} and len(ca[FOLD,0]["keys"])==12 and len(ca[AIR,0]["keys"])==81,
        "wrong exact key action channels")
    fold=ca[FOLD,0]["keys"];air=ca[AIR,0]["keys"]
    req(ca[FOLD,0]["raw_extend"]==0,"wrong raw final extension; no final estimate")
    sh=ob["hide_render",0]["keys"]; sv=ob["hide_viewport",0]["keys"]
    req(sh==sv and all(r["interp"]==0 for r in sh),"nonconstant actual child visibility")
    last_fold=fold[-4:]
    req([r["key"][1] for r in last_fold]==[1.,.8100000023841858,.12999999523162842,0.],
        "authored renewal curve does not monotonically open")
    shown=sh[-1]["key"]; onset=last_fold[0]["key"][0]; zero=last_fold[-1]["key"][0]
    req(shown[1]==0 and 0<shown[0]-onset<.05 and 80<zero-onset<83,"separate object visibility and shape do not coincide")
    a,b=last_fold[1:3];p=(a["key"],a["right"],b["left"],b["key"])
    req(all(x[1]>=y[1] and x[0]<=y[0] for x,y in zip(p,p[1:])),
        "cannot solve saved midpoint monotonically")
    lo,hi=0.,1.
    for _ in range(54):
        m=(lo+hi)*.5
        if bezier(p,m)[1]>.5:lo=m
        else:hi=m
    mid=bezier(p,(lo+hi)*.5)[0]
    sample=(1005.,1016.,round(mid),1073.,1087.)
    req(sha(master)==MASTER,"original changed")
    return {"source":MASTER,"saved_identity":[LEAF,WHIP,MESH,"Key.490","Key.490Action"],
      "scope":"saved owned curves and separate object visibility; numerics approximate stored handles, not evaluated Blender",
      "fold_curve":ca[FOLD,0],"distal_flex_key_count":len(air),"distal_curve":ca[AIR,0],"child_object_action":oa,
      "both_visibility_keyframes":[r["key"] for r in sh],
      "renewal_fold_1_frame":onset,"child_visibility_frame":shown[0],"renewal_fold_0_frame":zero,
      "fold_1_to_0_frames":zero-onset,"first_visible_to_zero_fold_frames":zero-shown[0],
      "zero_fold_does_not_disable_distal_flex":True,"half_fold_raw_polynomial_frame":mid,
      "separate_raw_bezier_estimates":[{"frame":x,"fold":estimate(fold,x) if x<=zero else 0.0,
          "fold_after_final_key_assumed_constant_only_if_raw_extend_0":x>zero,
          "distal_flex":estimate(air,x)} for x in sample],
      "object_scale_action_key_counts":{str(ix):len(row["keys"]) for (path,ix),row in ob.items() if path=="scale"},
      "awase_direction_inferred":False}

if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: read_child00_saved_timing.py MASTER PINNED_SDNA_HELPER")
    print(json.dumps(read(Path(sys.argv[1]),Path(sys.argv[2])),ensure_ascii=False,allow_nan=False,indent=2))
