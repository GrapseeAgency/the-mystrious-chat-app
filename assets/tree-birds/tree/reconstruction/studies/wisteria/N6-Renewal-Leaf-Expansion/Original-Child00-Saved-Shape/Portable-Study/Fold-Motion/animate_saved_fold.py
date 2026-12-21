"""Author a timed glTF child00 fold-only derivative from exact saved source.

No Blender, no inferred attachment/flex/scale/visibility, no mutation of the
original export. A stdlib-only assembler verifies the saved mesh payload and
bounds interpolation on the exact serialised float32 keys, not viewer timing.
"""
import argparse, copy, hashlib, json, math, struct
from pathlib import Path

BASE="029748eeb487d44f87ba834763a154fc4043569ba905c744e381d9560b70d9aa"
TIMING="7abe36b54e5624d27119f8bd843fd8f2f3ea8195e6865e18734e3525b7e573d7"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
FILE="Wisteria-Renewal00-Saved-Fold-Motion.glb"
FPS=30.
LINEAR_LIMIT=.00012
WEIGHT_LIMIT=.00013
SOLVER_SLACK=5e-11

def require(ok,reason):
    if not ok: raise ValueError(reason)
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(data):return json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def bezier(p,u):
    v=1-u; w=(v**3,3*v*v*u,3*v*u*u,u**3)
    return tuple(sum(w[i]*p[i][k] for i in range(4)) for k in range(2))
def derivative_bounds(p):
    xs=[3*(b[0]-a[0]) for a,b in zip(p,p[1:])]
    ys=[3*(b[1]-a[1]) for a,b in zip(p,p[1:])]
    low,high=min(xs),max(xs); dy=max(map(abs,ys))
    require(low>0 and max(ys)<=1e-12,"source is not monotone in time and fold")
    ax=2*max(abs(b-a) for a,b in zip(xs,xs[1:]))
    ay=2*max(abs(b-a) for a,b in zip(ys,ys[1:]))
    # Bounds follow derivative control-point convex hulls:
    # w'(t)=y'/x'; w''(t)=(y''x'-y'x'')/(x')³.
    return dy/low,(ay*high+dy*ax)/(low**3)
def invert(p,t):
    if t==p[0][0]: return p[0][1],0.
    if t==p[-1][0]: return p[-1][1],0.
    lo,hi=0.,1.
    for _ in range(56):
        u=(lo+hi)*.5
        if bezier(p,u)[0]<t:lo=u
        else:hi=u
    x,y=bezier(p,(lo+hi)*.5)
    return y,abs(x-t)
def model_from(blob):
    magic,v,length=struct.unpack_from("<4sII",blob)
    ln,tag=struct.unpack_from("<I4s",blob,12)
    bl,btag=struct.unpack_from("<I4s",blob,20+ln)
    require((magic,v,length,tag,btag)==(b"glTF",2,len(blob),b"JSON",b"BIN\0")
            and len(blob)==28+ln+bl,"unexpected GLB structure")
    g=json.loads(blob[20:20+ln])
    pay=blob[28+ln:]
    require(g.get("buffers")==[{"byteLength":len(pay)}],"bad binary buffer closure")
    return g,pay
def read_accessor(g,pay,i,fmt,width):
    a=g["accessors"][i];b=g["bufferViews"][a["bufferView"]]
    start=b.get("byteOffset",0)+a.get("byteOffset",0); n=a["count"]*width
    size=struct.calcsize(fmt)*n
    require(not a.get("sparse") and not b.get("byteStride") and size<=b["byteLength"],
            "unsupported contiguous accessor")
    return struct.unpack_from(f"<{n}{fmt}",pay,start)

def build(parent,receipt):
    require(sha(parent)==BASE and sha(receipt)==TIMING,"wrong exact published parent or timing")
    old,original_bytes=model_from(parent)
    r=json.loads(receipt)
    require(r["source"]==MASTER and r["saved_identity"]==[
        "Renewal · arm0.side0.shoot0 · 00","Whip · arm0.side0.shoot0",
        "arm5.side1__n2__leaf__9.002","Key.490","Key.490Action"] and "animations" not in old,
        "unexpected saved original chain")
    keys=r["fold_curve"]["keys"][-4:]
    src_start=keys[0]["key"][0];src_end=keys[-1]["key"][0]
    duration=(src_end-src_start)/FPS
    require(src_start==r["renewal_fold_1_frame"] and src_end==r["renewal_fold_0_frame"]
            and [a["key"][1] for a in keys]==[1.,.8100000023841858,.12999999523162842,0.]
            and all(a["interp"]==2 for a in keys),"unexpected authored renewal curve")
    ff=lambda k:((k[0]-src_start)/FPS,k[1])
    ts=[];ws=[]; segments=[]
    interp=0.; slope=0.; residual=0.
    for j,(a,b) in enumerate(zip(keys,keys[1:])):
        p=list(map(ff,(a["key"],a["right"],b["left"],b["key"])))
        lip,bend=derivative_bounds(p)
        length=p[-1][0]-p[0][0]
        steps=max(1,math.ceil(length/math.sqrt(8*LINEAR_LIMIT/max(bend,1e-100))))
        error=bend*(length/steps)**2/8
        require(1<=steps<=1500,"sampling exceeded neutral asset cap")
        interp=max(interp,error);slope=max(slope,lip)
        for i in range(bool(j),steps+1):
            t=p[0][0] if i==0 else p[-1][0] if i==steps else p[0][0]+i*length/steps
            w,root=invert(p,t);residual=max(residual,root)
            ts.append(t);ws.append(w)
        segments.append({"original_frame_interval":[a["key"][0],b["key"][0]],
            "line_segments":steps,"maximum_raw_interpolation_weight_error":error,
            "weight_slope_bound_per_second":lip,"weight_curvature_bound_per_second_squared":bend})
    qts=tuple(map(f32,ts));qws=tuple(map(f32,ws))
    require(qts[0]==0 and qws[0]==1 and qws[-1]==0 and
            all(a<b for a,b in zip(qts,qts[1:])) and all(a>=b for a,b in zip(qws,qws[1:])),
            "float32 key times or fold weights lost ordering")
    tchange=max(abs(a-b) for a,b in zip(ts,qts));wchange=max(abs(a-b) for a,b in zip(ws,qws))
    # The knot time warp piecewise maps each quantised interval back to its
    # exact ideal interval. Its displacement is bounded by the largest
    # endpoint quantisation, including stationary end clamp. Moving along
    # the continuous source curve changes weight at most global slope*warp.
    bound=interp+slope*(tchange+residual)+wchange+SOLVER_SLACK
    require(bound<=WEIGHT_LIMIT,"serialised curve exceeds interpolation bound")
    prim=old["meshes"][0]["primitives"];targets={p["targets"][0]["POSITION"] for p in prim}
    require(len(prim)==2 and all(len(p["targets"])==1 for p in prim) and len(targets)==1
            and old["meshes"][0]["weights"]==[0.] and old["nodes"][0]["mesh"]==0,
            "unexpected exact original neutral morph")
    vect=read_accessor(old,original_bytes,next(iter(targets)),"f",3)
    largest=max(math.hypot(*vect[i:i+3]) for i in range(0,len(vect),3))
    require(len(vect)==3306 and .105<largest<.107,"unexpected original authored fold magnitude")
    g=copy.deepcopy(old); pay=bytearray(original_bytes)
    def scalar(vals):
        i=len(g["bufferViews"]); offset=len(pay)
        require(offset%4==0,"unaligned animation payload")
        raw=struct.pack(f"<{len(vals)}f",*vals);pay.extend(raw)
        g["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(raw)})
        j=len(g["accessors"])
        g["accessors"].append({"bufferView":i,"componentType":5126,"count":len(vals),"type":"SCALAR",
                               "min":[min(vals)],"max":[max(vals)]})
        return j
    ia=scalar(qts);oa=scalar(qws)
    g["animations"]=[{"name":"Renewal 00 | original saved fold progression only",
        "samplers":[{"input":ia,"output":oa,"interpolation":"LINEAR"}],
        "channels":[{"sampler":0,"target":{"node":0,"path":"weights"}}],
        "extras":{"sourceShapeAction":"Key.490Action",
                  "t0SourceFrame":src_start,"lastSourceFrame":src_end,
                  "fps":FPS,"sourceTimingSHA256":TIMING,"neutralParentGLBSHA256":BASE,
                  "scope":"saved original fold only; no distal flex, scale, visibility, shader or attached native scene"}}]
    g["buffers"]=[{"byteLength":len(pay)}]
    js=dump(g);js+=b" "*((-len(js))%4)
    result=struct.pack("<4sII",b"glTF",2,28+len(js)+len(pay))
    result+=struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(pay),b"BIN\0")+pay
    doc,binread=model_from(result)
    require(binread[:len(original_bytes)]==original_bytes and
            all(doc[k]==v for k,v in old.items() if k not in ("buffers","accessors","bufferViews"))
            and doc["accessors"][:len(old["accessors"])]==old["accessors"]
            and doc["bufferViews"][:len(old["bufferViews"])]==old["bufferViews"]
            and read_accessor(doc,binread,ia,"f",1)==qts and read_accessor(doc,binread,oa,"f",1)==qws,
            "encoded animation or original mesh payload range changed")
    audit={"asset":FILE,"bytes":len(result),"sha256":sha(result),
           "base_neutral_glb_sha256":BASE,"source_timing_sha256":TIMING,"unchanged_original_geometry_bytes":len(original_bytes),
           "authored_frame_interval":[src_start,src_end],"source_fps":FPS,"source_duration_seconds":duration,
           "serialised_duration_seconds":qts[-1],"serialized_weights":[qws[0],qws[-1]],
           "key_count":len(qts),"segments":segments,"ideal_linear_weight_bound":interp,
           "time_quantisation_seconds_bound":tchange,"weight_quantisation_bound":wchange,
           "solver_max_time_residual_seconds":residual,
           "analytic_serialised_weight_bound":bound,
           "source_interp_position_error_from_weight_only_mm":1000*largest*bound,
           "scope":"weight-only interpolation approximation of saved raw handle graph, not viewer, native scene or playback QA",
           "omits":["Air · distal flex","object scale","visibility gating","native evaluated attachment","native animation/export"]}
    return result,audit

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("published_standalone_glb",type=Path); ap.add_argument("published_timing_receipt",type=Path)
    ap.add_argument("fresh_output_directory",type=Path)
    x=ap.parse_args()
    data,report=build(x.published_standalone_glb.read_bytes(),x.published_timing_receipt.read_bytes())
    d=x.fresh_output_directory
    require(not d.exists() and d.parent.is_dir(),"fresh output only")
    d.mkdir(mode=0o700)
    for name,b in ((FILE,data),("fold-motion.receipt.json",dump(report)+b"\n")):
        with (d/name).open("xb") as f:f.write(b)
    print(json.dumps(report,ensure_ascii=False,indent=2))
