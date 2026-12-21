"""Separate signed distal-flex layer on the exact stored-cage fold clip; no Blender."""
import argparse,bisect,copy,hashlib,importlib.util,json,math,struct
from pathlib import Path
PINNED_FOLD="20e17d2299662b63659cbcd92f45714da7063d1fdc9bef3d80a1ecfe078fbbcd"
NEUTRAL="029748eeb487d44f87ba834763a154fc4043569ba905c744e381d9560b70d9aa"
PINS={"animate_saved_fold.py":"ce27d5785a62d21cb7392a1b13f2def0868def9a7dd520422c467c4b7d4244b5",
      "read_distal_saved_shape.py":"9245eb879d9146824e501a5a3379809fb8828a3024f3ca1175375c35bf2b140e",
      "read_distal_saved_action.py":"28ce6f3f9c13bcc376ffefebbb2bb8be02b0272246e873991ec8f0bef3251681"}
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
NAME="Wisteria-Renewal00-Saved-Fold-and-Distal-Flex.glb"
WEIGHT_CAP=.00018
TARGET=.00016
GEOMETRY_BYTES=36792

def req(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):
    req(p.is_file() and not p.is_symlink() and p.name in PINS and sha(p.read_bytes())==PINS[p.name],"source reader pin")
    s=importlib.util.spec_from_file_location("exact_"+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def bounds(p):
    xs=[3*(b[0]-a[0]) for a,b in zip(p,p[1:])]
    ys=[3*(b[1]-a[1]) for a,b in zip(p,p[1:])]
    low,high=min(xs),max(xs)
    req(low>0,"nonmonotone saved time handles")
    dy=max(map(abs,ys)); ax=2*max(abs(b-a) for a,b in zip(xs,xs[1:]));ay=2*max(abs(b-a) for a,b in zip(ys,ys[1:]))
    return dy/low,(ay*high+dy*ax)/low**3

def build(raw,shape,action,F):
    req(sha(raw)==PINNED_FOLD and shape["source"]==action["source"]==MASTER and
        shape["object"]==action["saved_identity"][0] and shape["saved_signed_slider_minmax"]["Air · distal flex"]==[-1.,1.],
        "mismatched exact original child00 shape, clock or clip")
    old,src=F.model_from(raw)
    sa=old["animations"][0]["samplers"][0];oldsrc=old["animations"][0]["extras"]
    start=action["renewal_fold_1_frame"];stop=action["renewal_fold_0_frame"]
    req((start,stop,oldsrc["fps"],oldsrc["neutralParentGLBSHA256"])==
        (oldsrc["t0SourceFrame"],oldsrc["lastSourceFrame"],30.,NEUTRAL),"anchor clock drift")
    tx=F.read_accessor(old,src,sa["input"],"f",1);fw=F.read_accessor(old,src,sa["output"],"f",1)
    req(len(tx)==len(fw)==90 and fw[0]==1 and fw[-1]==0 and tx[0]==0,"wrong published exact fold keys")
    keys=action["distal_curve"]["keys"]
    req(len(keys)==81 and action["distal_curve"]["raw_extend"]==0 and all(k["interp"]==2 for k in keys),
        "unexpected signed curve source")
    sec=lambda pt:((pt[0]-start)/30.,pt[1])
    last=(stop-start)/30.
    seg=[];slope=0.;lens=[]
    for a,b in zip(keys,keys[1:]):
        p=tuple(map(sec,(a["key"],a["right"],b["left"],b["key"])))
        l,h=max(0.,p[0][0]),min(last,p[-1][0])
        if l>=h:continue
        req(all(-1<=q[1]<=1 for q in p),"unknown signed key clamp outside native sliders")
        lip,curv=bounds(p);slope=max(slope,lip)
        n=max(1,math.ceil((h-l)*math.sqrt(curv/(8*TARGET))))
        req(n<=500,"uncertain derivative exceeds budget")
        seg.append((l,h,p,n,curv));lens.append((h-l)/n)
    req(seg and seg[0][0]==0 and seg[-1][1]==last and
        all(a[1]==b[0] for a,b in zip(seg,seg[1:])),"saved flex does not cover exact fold clock")
    encoded=sorted({*tx,*[F.f32(l+(h-l)*i/n) for l,h,_,n,_ in seg for i in range(n+1)]})
    req(encoded[0]==tx[0] and encoded[-1]==tx[-1] and len(encoded)<3000,"combined float grid scope")
    # Build the combined curve on exact published fold times + adaptive flex times.
    # Existing fold keys remain byte-identical. New interior values lie on the
    # already-published LINEAR fold interpolation, rounded once to float32.
    known=dict(zip(tx,fw)); pairs=[]; extra_fold_error=0.; rootres=0.
    for t in encoded:
        if t in known:f=known[t]
        else:
            i=bisect.bisect_right(tx,t)-1
            ideal=fw[i]+(fw[i+1]-fw[i])*(t-tx[i])/(tx[i+1]-tx[i])
            f=F.f32(ideal);extra_fold_error=max(extra_fold_error,abs(f-ideal))
        j=min(last,t)
        p=next(p for l,h,p,_,_ in seg if l<=j<=h)
        air,z=F.invert(p,j); rootres=max(rootres,z)
        pairs.append((f,F.f32(air)))
    # Ideal adaptive chord bound + extra knot rounding/interpolation bound.
    # Adding exact-source internal points cannot lengthen a bracket unless an
    # authored breakpoint rounded. Compare to a time warp of the ideal grid;
    # a second Lipschitz budget conservatively covers direct resampling on
    # the rounded union rather than copying the ideal breakpoint value.
    time_shift=max(abs(F.f32(l+(h-l)*i/n)-(l+(h-l)*i/n))
                   for l,h,_,n,_ in seg for i in range(n+1))
    bound=max(curv*((h-l)/n)**2/8 for l,h,_,n,curv in seg)+slope*(2*time_shift+rootres)+3e-8+5e-11
    req(bound<=WEIGHT_CAP and min(b for _,b in pairs)<0<max(b for _,b in pairs),
        "unverified bound or lost signed flex")
    req(all(pairs[encoded.index(t)][0]==w for t,w in known.items()),"original fold slots changed")
    a=shape["saved_static_not_evaluated"];full=a["full_form"];flex=a["distal_flex"]
    req(len(full)==len(flex)==1102 and a["positions"]==full and len(a["polygons"])==878,
        "unsupported original authored target")
    r=lambda x:(x[0],x[2],-x[1])
    full=[r(x) for x in full]; flex=[r(x) for x in flex]
    req(F.read_accessor(old,src,0,"f",3)==tuple(F.f32(x) for p in full for x in p),
        "saved Basis does not match portable parent")
    dv=[tuple(F.f32(b-a) for a,b in zip(p,q)) for p,q in zip(full,flex)]
    maxd=max(math.hypot(*v) for v in dv);req(maxd>1e-3,"no original distal geometry")
    roundoff=max(math.dist(tuple(F.f32(a+b) for a,b in zip(p,v)),q) for p,v,q in zip(full,dv,flex))
    req(roundoff<2e-7,"signed shape delta precision loss")
    # Copy exact neutral geometry bytes, removing only the parent's animation
    # accessors. The old file itself is never written or overwritten.
    g=copy.deepcopy(old); g.pop("animations")
    req(sa["input"]==4 and sa["output"]==5 and
        old["bufferViews"][4]["byteOffset"]==GEOMETRY_BYTES,"portable parent layout changed")
    g["accessors"]=g["accessors"][:4];g["bufferViews"]=g["bufferViews"][:4]
    hold=src[:GEOMETRY_BYTES];pay=bytearray(hold)
    def add(flat,typ,count,width,target=None):
        vals=list(flat);req(len(vals)==width*count,"accessor dimensions")
        raw=struct.pack(f"<{len(vals)}f",*vals)
        v={"buffer":0,"byteOffset":len(pay),"byteLength":len(raw)}
        if target:v["target"]=target
        i=len(g["bufferViews"]);g["bufferViews"].append(v);pay.extend(raw)
        mins=[min(vals[k::width]) for k in range(width)];maxs=[max(vals[k::width]) for k in range(width)]
        ac=len(g["accessors"]);g["accessors"].append({"bufferView":i,"componentType":5126,"count":count,
            "type":typ,"min":mins,"max":maxs})
        return ac
    flex_accessor=add((x for p in dv for x in p),"VEC3",len(dv),3,34962)
    ti=add(encoded,"SCALAR",len(encoded),1)
    wi=add((v for p in pairs for v in p),"SCALAR",len(encoded)*2,1)
    mesh=g["meshes"][0]
    for p in mesh["primitives"]:p["targets"].append({"POSITION":flex_accessor})
    mesh["weights"]=[0.,0.];mesh["extras"]["targetNames"].append("Air · distal flex (saved)")
    g["animations"]=[{"name":"Renewal 00 | saved fold + signed distal flex",
                    "samplers":[{"input":ti,"output":wi,"interpolation":"LINEAR"}],
                    "channels":[{"sampler":0,"target":{"node":0,"path":"weights"}}],
                    "extras":{"authoredFrameInterval":[start,stop],"sourceFps":30.,
                              "exactFoldOnlyParentSHA256":PINNED_FOLD,"scope":"saved two relative weights, not evaluated scene"}}]
    g["buffers"]=[{"byteLength":len(pay)}]
    j=F.dump(g);j+=b" "*((-len(j))%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(pay))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(pay),b"BIN\0")+pay
    model,b=F.model_from(out)
    req(b[:GEOMETRY_BYTES]==hold and model["materials"]==old["materials"] and
        F.read_accessor(model,b,flex_accessor,"f",3)==tuple(x for p in dv for x in p) and
        F.read_accessor(model,b,ti,"f",1)==tuple(encoded) and
        F.read_accessor(model,b,wi,"f",1)==tuple(x for p in pairs for x in p),
        "assembled shared geometry/signed animation changed")
    return out,{"asset":NAME,"asset_bytes":len(out),"asset_sha256":sha(out),"parent_fold_glb":PINNED_FOLD,
       "source_master":MASTER,"saved_signed_flex_key_sha256":shape["saved_shape_hashes"]["Air · distal flex"],
       "source_key_action":"Key.490Action","total_original_distal_action_keys":len(keys),"distal_action_segments_used":len(seg),
       "source_clock_interval":[start,stop],"stored_fps":30.,"duration_seconds":encoded[-1],
       "original_fold_keys_unchanged":len(tx),"combined_key_count":len(encoded),"retained_geometry_bytes":GEOMETRY_BYTES,
       "signed_sample_weight_range":[min(b for _,b in pairs),max(b for _,b in pairs)],
       "distal_curve_weight_error_bound":bound,"additional_fold_resampling_weight_error":extra_fold_error,
       "distal_vertex_error_curve_only_mm":1000*maxd*bound,"distal_exact_delta_rounding_error_mm":1000*roundoff,
       "scope":"saved cage and two signed model-space weights; no object scale, visibility, native evaluation, attachment, materials or playback QA"}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("original","sdna","fold_assembler","published_fold_glb","fresh_destination"):
        ap.add_argument(n,type=Path)
    x=ap.parse_args(); local=Path(__file__).resolve().parent
    S=load(local/"read_distal_saved_shape.py");A=load(local/"read_distal_saved_action.py");F=load(x.fold_assembler)
    data,report=build(x.published_fold_glb.read_bytes(),S.read(x.original,x.sdna,True),A.read(x.original,x.sdna),F)
    d=x.fresh_destination;req(not d.exists() and d.parent.is_dir(),"fresh destination only")
    d.mkdir(mode=0o700)
    for n,b in ((NAME,data),("saved-fold-flex.receipt.json",F.dump(report)+b"\n")):
        with (d/n).open("xb") as v:v.write(b)
    print(json.dumps(report,ensure_ascii=False,indent=2))
