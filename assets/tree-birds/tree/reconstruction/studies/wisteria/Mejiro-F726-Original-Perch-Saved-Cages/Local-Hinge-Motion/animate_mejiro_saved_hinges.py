"""Independent branch-local rotation clip from saved R10 Mejiro action channels."""
import argparse,copy,hashlib,importlib.util,json,math,struct
from pathlib import Path
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
PARENT="4038e218707bd3c5df67a18136bc88a4a7b804cf836648d2dd6f548cf62bc365"
PREFIX="Fujidana · Mejiro · ";BRANCH="A · arm2.side0";ROOT=PREFIX+"native perch frame";BODY=PREFIX+"small feathered body"
WINGS=(PREFIX+"wing hinge -1",PREFIX+"wing hinge +1")
NAMES=(BODY,*WINGS); WINDOW=(720.,749.);FPS=30.
FILE="Wisteria-Mejiro-Saved-Body-and-Wing-Hinge-Motion.glb"
WITNESS="d56adc7c47b7d8854b252908cce3aa7adfe8e7d4f845f53aa3e9e9f21080947f"
REF_726=((2.6682290250405647e-08,.6768075002813831,1.5953311264212864),
         (0.,-1.1172679370004053,-.2864784909557126),(0.,1.1172682571655226,.28647923800765307))
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p):
    req(not p.is_symlink() and digest(p)==SDNA,"wrong exact saved DNA helper")
    s=importlib.util.spec_from_file_location("sdna",p);o=importlib.util.module_from_spec(s);s.loader.exec_module(o);return o
def dump(j):return json.dumps(j,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def f32(v):return struct.unpack("<f",struct.pack("<f",v))[0]

def read(src,D):
    types,L=D.parse_dna(next(d for c,_,_,_,_,d in D.files(src) if c==b"DNA1"))
    req(all(L[k][0]==L[k][2] for k in ("Object","AnimData","bAction","FCurve","BezTriple","Scene","RenderData")),
        "unsupported saved schema")
    g=lambda t,b,k,f:D.mp(L,t,b,k,f)
    lb=lambda t,b,k:struct.unpack("<QQ",D.slice_field(L,t,b,k))
    obj={};pool={};frame=None
    for c,_,a,s,n,b in D.files(src):
        t=types[s]
        if t in ("AnimData","bAction","FCurve"):
            req(a not in pool and n==1,"unsupported animation record")
            pool[a]=(t,b)
        if c==b"DATA":continue
        if t=="Object":
            nm=D.nname(L,t,b)
            if nm in {ROOT,BRANCH,*NAMES}:obj[nm]=(a,b)
        if t=="Scene" and D.nname(L,t,b)=="Ochiba • Japanese wisteria":
            frame=g("RenderData",D.slice_field(L,t,b,"r"),"cfra","i")
    req(frame==726 and set(obj)=={ROOT,BRANCH,*NAMES},"wrong original saved frame or rig actors")
    parent={ROOT:BRANCH,BODY:ROOT,**{n:BODY for n in WINGS}}
    def take(a,t):
        k,b=pool[a];req(k==t,"unsupported saved action binding");return b
    wanted=set(); records={}
    for n in (ROOT,*NAMES):
        o=obj[n][1]
        req(g("Object",o,"parent","Q")==obj[parent[n]][0] and g("Object",o,"rotmode","h")==1 and
            not lb("Object",o,"constraints")[0] and g("Object",o,"drot","f")==[0.]*3 and g("Object",o,"dloc","f")==[0.]*3,
            "rig parent or authored local rotations changed")
        d=take(g("Object",o,"adt","Q"),"AnimData")
        req(not lb("AnimData",d,"nla_tracks")[0] and not lb("AnimData",d,"drivers")[0] and
            g("AnimData",d,"act_influence","f")==1.,"unowned extra action mix")
        b=take(g("AnimData",d,"action","Q"),"bAction")
        req(D.nname(L,"bAction",b)==n+"Action" and g("bAction",b,"layer_array_num","i")==0,
            "wrong separately owned original Action")
        head,tail=lb("bAction",b,"curves");seen=set(); rows=[]
        while head:
            req(head not in seen and len(seen)<6,"unexpected original action")
            seen.add(head);r=take(head,"FCurve")
            G=lambda k,f:g("FCurve",r,k,f)
            p,z=G("rna_path","Q"),G("bezt","Q");wanted.update((p,z))
            req(G("extend","h")==0 and not G("driver","Q") and not lb("FCurve",r,"modifiers")[0],
                "unsupported or ambiguous saved FCurve")
            rows.append((p,z,G("array_index","i"),G("flag","h"),G("totvert","i")))
            head=G("next","Q")
        req(len(seen)==5 and tail in seen,"unexpected stored action channels")
        records[n]=rows
    req(0 not in wanted and len(wanted)<=40,"saved motion capture size")
    data={a:(types[t],n,d) for c,_,a,t,n,d in D.files(src) if a in wanted}
    req(set(data)==wanted,"saved motion channel data omitted")
    output={}
    for name,rows in records.items():
        result={}
        for p,z,ix,flag,n in rows:
            prop=D.txt(data[p][2]);t,sz,buf=data[z]
            req(t=="BezTriple" and sz==n and 0<n<=30 and len(buf)==72*n and
                (prop,ix) not in result and not flag&((1<<4)|(1<<10)),
                "unresolved disabled or malformed authored bone action")
            k=[]
            for i in range(n):
                r=buf[72*i:72*(i+1)];v=g(t,r,"vec","f")
                req(all(math.isfinite(x) for x in v),"invalid authored control point")
                k.append((tuple(v[:2]),tuple(v[3:5]),tuple(v[6:8]),g(t,r,"ipo","B")))
            req(all(a[1][0]<b[1][0] for a,b in zip(k,k[1:])),"invalid knot order")
            result[prop,ix]=k
        track="location" if name==ROOT else "rotation_euler"
        req(set(result)=={*( (track,i) for i in range(3)),("hide_render",0),("hide_viewport",0)},
            "extra scale/rotation/location track in staged assembly")
        h=result["hide_render",0];v=result["hide_viewport",0]
        req([k[1] for k in h]==[k[1] for k in v]==[(1.,1.),(708.,0.),(763.,1.)] and all(k[3]==0 for k in h+v),
            "authored display window not pinned")
        output[name]=[result[track,i] for i in range(3)]
    root_hold=[]
    for i,rows in enumerate(output[ROOT]):
        seg=[(a,b) for a,b in zip(rows,rows[1:]) if (a[1][0],b[1][0])==WINDOW]
        req(len(seg)==1,"no exactly authored held-root source interval")
        a,b=seg[0];y=a[1][1]
        req(a[3]==2 and all(x==y for x in (a[2][1],b[0][1],b[1][1])) and
            y==g("Object",obj[ROOT][1],"loc","f")[i],"root moves in saved branch-relative study window")
        root_hold.append(y)
    return output,root_hold

def clip_segments(keys):
    seq=[]
    to_seconds=lambda p:((p[0]-WINDOW[0])/FPS,p[1])
    for a,b in zip(keys,keys[1:]):
        if b[1][0]<=WINDOW[0] or a[1][0]>=WINDOW[1]:continue
        p=tuple(map(to_seconds,(a[1],a[2],b[0],b[1])))
        xs=[3*(y[0]-x[0]) for x,y in zip(p,p[1:])]
        ys=[3*(y[1]-x[1]) for x,y in zip(p,p[1:])]
        req(min(xs)>0. and a[3]==2 and WINDOW[0]<=a[1][0] and b[1][0]<=WINDOW[1],
            "unknown clipping/interpolation at original action boundary")
        seq.append((p,max(map(abs,ys))/min(xs)))
    req(seq[0][0][0][0]==0. and seq[-1][0][-1][0]==(WINDOW[1]-WINDOW[0])/FPS
        and all(a[0][-1][0]==b[0][0][0] for a,b in zip(seq,seq[1:])),"missing exact original segment coverage")
    return seq
def bezier(p,t):
    w=(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3
    return tuple(sum(a*q[i] for a,q in zip(w,p)) for i in range(2))
def values(seqs,t):
    result=[]; residual=0.
    for sq in seqs:
        p=next(p for p,_ in sq if p[0][0]<=t<=p[-1][0])
        if t in (p[0][0],p[-1][0]):
            y=p[0 if t==p[0][0] else -1][1]
        else:
            lo,hi=0.,1.
            for _ in range(54):
                m=(lo+hi)*.5
                if bezier(p,m)[0]<t:lo=m
                else:hi=m
            x,y=bezier(p,(lo+hi)*.5);residual=max(residual,abs(x-t))
        result.append(y)
    return result,residual
def convert(a):
    x,y,z=(k*.5 for k in a);c=math.cos;s=math.sin
    X=s(x)*c(y)*c(z)-c(x)*s(y)*s(z)
    Y=c(x)*s(y)*c(z)+s(x)*c(y)*s(z)
    Z=c(x)*c(y)*s(z)-s(x)*s(y)*c(z)
    W=c(x)*c(y)*c(z)+s(x)*s(y)*s(z)
    return (X,Z,-Y,W)
def rad_between(q,b):
    # Unit quaternion chord; sign-neutral and stable for minute f32 differences.
    nn=lambda x:tuple(a/math.hypot(*x) for a in x)
    q,b=nn(q),nn(b)
    d=min(math.dist(q,b),math.dist(q,tuple(-x for x in b)))
    return 4*math.asin(min(1.,d*.5))
def parse(blob):
    m,v,n=struct.unpack_from("<4sII",blob);j,s=struct.unpack_from("<I4s",blob,12);b,t=struct.unpack_from("<I4s",blob,20+j)
    req((m,v,n,s,t)==(b"glTF",2,len(blob),b"JSON",b"BIN\0") and j+b+28==len(blob),"unexpected GLB closure")
    return json.loads(blob[20:20+j]),blob[28+j:]

def build(parent,axes,root_hold):
    req(sha(parent)==PARENT,"wrong exact published branch-local Mejiro cages")
    old,orig=parse(parent)
    nodes={r["name"]:i for i,r in enumerate(old["nodes"])}
    req(all(n in nodes for n in NAMES) and ROOT in nodes and BRANCH in nodes and
        "animations" not in old,"unexpected predecessor rig closure")
    seq={n:[clip_segments(rows) for rows in axes[n]] for n in NAMES}
    span=(WINDOW[1]-WINDOW[0])/FPS
    # Join actual authored key times to a common sufficiently dense watch grid;
    # use saved Bezier handles, not invented layout/easing.
    rates={n:sum(max(v for _,v in row) for row in seq[n]) for n in NAMES}
    # Subdivide each common authored interval by its own rigorous angular
    # derivative bound. The fastest 3-frame wing cue does not set the rate
    # for the entire slower 29-frame held interval.
    authored=sorted({i[0] for n in NAMES for a in seq[n] for p,_ in a for i in (p[0],p[-1])})
    audit=[];rawset={*authored,(726.-WINDOW[0])/FPS}
    chord={n:0. for n in NAMES}
    for a,b in zip(authored,authored[1:]):
        mid=(a+b)/2.
        local={n:sum(next(L for p,L in seq[n][i] if p[0][0]<=mid<=p[-1][0]) for i in range(3)) for n in NAMES}
        steps=max(1,math.ceil((b-a)*max(local.values())/math.radians(.035)))
        req(steps<1100,"one original segment exceeds sampling budget")
        rawset.update(a+(b-a)*i/steps for i in range(1,steps))
        audit.append({"seconds":[a,b],"steps":steps,
                      "per_channel_angular_rate_bound_rad_s":local})
        for n in NAMES:chord[n]=max(chord[n],local[n]*(b-a)/steps)
    rawts=sorted(rawset)
    # Do not emit duplicate float32 knots: retain the exact authored knot
    # where coincident, otherwise keep the earliest ideal knot.
    tagged={}
    for t in rawts:
        q=f32(t)
        if q not in tagged or t in authored: tagged[q]=t
    times=tuple(sorted(tagged)); req(times[0]==0 and len(times)>4 and len(times)<1800,"invalid encoded time grid")
    dt=max(tagged[b]-tagged[a] for a,b in zip(times,times[1:]))
    shift=max(abs(q-t) for q,t in tagged.items())
    rquant={}; residual=0.; output={}; raw_ref_err={}
    for j,n in enumerate(NAMES):
        vv,rs=values(seq[n],(726.-WINDOW[0])/FPS)
        raw_ref_err[n]=math.dist(tuple(map(math.degrees,vv)),REF_726[j])
        req(raw_ref_err[n]<1e-4 and rad_between(convert(vv),old["nodes"][nodes[n]]["rotation"])<2e-6,
            "stored f726 action doesn't match predecessor and prior local witness")
        vals=[]; error=0.
        for t in times:
            v,rs=values(seq[n],tagged[t]);residual=max(residual,rs);raw=convert(v)
            qp=tuple(map(f32,raw))
            req(not vals or sum(a*b for a,b in zip(vals[-1],qp))>0.98,"unexpected quaternion branch/sign flip")
            error=max(error,rad_between(raw,qp));vals.append(qp)
        rquant[n]=error;output[n]=vals
    # Angular speed is bounded by the sum of the three source Euler speeds.
    # Distances from true evolution to the nearest ideal edge, plus that edge's
    # shortest spherical chord arc, give ≤ speed*dt. Quantisation of nearby
    # endpoint quaternions is compensated conservatively (factor 4, all dot>0.98).
    bounds={n:math.degrees(chord[n]+rates[n]*(shift+residual)+4*rquant[n]+1e-10) for n in NAMES}
    req(max(bounds.values())<.045,"archived-curve angular bound exceeds threshold")
    g=copy.deepcopy(old);pay=bytearray(orig)
    def put(vals,width):
        vals=list(vals);req(len(pay)%4==0,"unaligned animation data")
        raw=struct.pack(f"<{len(vals)}f",*vals);i=len(g["bufferViews"])
        g["bufferViews"].append({"buffer":0,"byteOffset":len(pay),"byteLength":len(raw)});pay.extend(raw)
        j=len(g["accessors"]);x={"bufferView":i,"componentType":5126,"count":len(vals)//width,"type":"SCALAR" if width==1 else "VEC4"}
        if width==1:x.update(min=[min(vals)],max=[max(vals)])
        g["accessors"].append(x);return (j,raw)
    ia,clock=put(times,1);s=[];ch=[];streams={ia:clock}
    for n in NAMES:
        qo,raw=put((x for v in output[n] for x in v),4);streams[qo]=raw
        j=len(s);s.append({"input":ia,"output":qo,"interpolation":"LINEAR"})
        ch.append({"sampler":j,"target":{"node":nodes[n],"path":"rotation"}})
    g["animations"]=[{"name":"Mejiro | original saved local body and wing cues, f720-f749",
        "samplers":s,"channels":ch,
        "extras":{"authoredFrameInterval":list(WINDOW),"fps":FPS,"parentCageSHA256":PARENT,
                  "scope":"local saved rotation channel approximation; no flight, legs, attachment, or evaluated Blender claim"}}]
    g["buffers"]=[{"byteLength":len(pay)}]
    j=dump(g);j+=b" "*((-len(j))%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(pay))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(pay),b"BIN\0")+pay
    read,payload=parse(out)
    req(payload[:len(orig)]==orig and all(read[k]==v for k,v in old.items() if k not in ("buffers","accessors","bufferViews")),
        "predecessor geometry or nonanimated transforms changed")
    for a,b in streams.items():
        view=read["bufferViews"][read["accessors"][a]["bufferView"]];i=view["byteOffset"]
        req(payload[i:i+view["byteLength"]]==b,"encoded rotation channel readback mismatch")
    return out,{"asset":FILE,"asset_bytes":len(out),"asset_sha256":sha(out),"exact_predecessor":PARENT,"source_master":MASTER,
      "source_original_witness_sha256":WITNESS,"source_interval_frames":WINDOW,"fps":FPS,
      "duration_seconds":times[-1],"keys_per_channel":len(times),"rotation_channels":list(NAMES),
      "explicit_authoring_knots":{n:sorted({round(720.+30.*x[0],8) for a in seq[n] for p,_ in a for x in (p[0],p[-1])}) for n in NAMES},
      "authored_root_location_constant_all_axes":root_hold,"unchanged_geometry_bytes":len(orig),
      "saved_f726_angle_crosscheck_error_deg":raw_ref_err,"analytic_local_shortest_slerp_error_bound_deg":bounds,
      "adaptive_archived_intervals":audit,"ideal_max_grid_interval_seconds":dt,"float32_clock_shift_seconds":shift,
      "scope":"stored Bezier-to-portable local channel approximation; no flight, grips, live seating, original rendering or viewer validation"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("original","sdna","published_perch_cages","fresh_output"):p.add_argument(k,type=Path)
    a=p.parse_args();req(a.original.stat().st_size==104719949 and digest(a.original)==MASTER,"wrong original R10")
    D=load(a.sdna);axes,hold=read(a.original,D);glb,rec=build(a.published_perch_cages.read_bytes(),axes,hold)
    d=a.fresh_output;req(digest(a.original)==MASTER and not d.exists() and d.parent.is_dir(),"unchanged original and fresh output only")
    d.mkdir(mode=0o700)
    for n,b in ((FILE,glb),("saved-hinge-motion.receipt.json",json.dumps(rec,ensure_ascii=False,allow_nan=False,indent=2).encode()+b"\n")):
        with (d/n).open("xb") as f:f.write(b)
    print(json.dumps(rec,ensure_ascii=False,indent=2))
