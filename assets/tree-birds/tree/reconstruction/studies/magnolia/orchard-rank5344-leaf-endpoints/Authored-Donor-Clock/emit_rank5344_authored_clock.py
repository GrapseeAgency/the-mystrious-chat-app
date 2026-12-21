"""Clock an isolated leaf donor using its original FCurves, not interpolated editorial timing."""
import base64,hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source,SCENE,SOURCE_SHA

MESH="Young lamina / trunk-0-0-0-0:n0-leaf"
DONOR="Blade flex 01.25.5344 | original tissue"
START,STOP=9635.,9845.5
FPS=30.
N=343
ENDPOINTS={
 "Opening blade":"cf7e1b08324145667aba57e6d06885902d82fa3d98e49977b04dfa93aaea081d",
 "Summer spread":"027ac61c754b895d057e17ba383ade5b9a87ab285d8a4855314ba94f0190ec09",
 "Drying margins":"ba632627db639f4fe93ad8fcd7c1e81907fa9b8cf14a40b53c31f26aa115fa3a",
}
CORNERS="2b42a918703d3f0dda6ac1708650e38cd17a353e3eb15115019bb69a2d485911"
OFFSETS="7ad6ddec017f90ef95e4ddb544c19e13b1f3c7f6323257b19fa2637003935a59"
CHANNELS=("Opening blade","Drying margins")
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]

def main():
    if len(sys.argv)!=2:raise SystemExit("usage: emit_rank5344_authored_clock.py ORIGINAL_R10.blend")
    s=Source(Path(sys.argv[1]))
    types={"Key","KeyBlock","AnimData","FCurve","BezTriple"}
    for _,p,t,n,b in s.blocks(lambda c,x,p,t,n:s.types.get(t) in types or (t==0 and x<256)):
        s.raw[p]=(s.types[t],b)
    m=s.by_name("Mesh",MESH)
    need(s.pointer(s.by_name("Object",DONOR),"Object","data")==s.named["Mesh",MESH],"leaf donor identity")
    rd=s.field(s.by_name("Scene",SCENE),"Scene","r")
    need(s.integer(rd,"RenderData","frs_sec")==30 and struct.unpack("<f",s.field(rd,"RenderData","frs_sec_base"))==(1.,)
         and s.integer(rd,"RenderData","framapto")==s.integer(rd,"RenderData","images"),"original FPS/remap")
    key=s.resolve(s.pointer(m,"Mesh","key"),"Key")
    need(s.string(s.field(key,"Key","id"),"ID","name")=="KEKey.1052"
         and s.integer(key,"Key","type")==1 and s.integer(key,"Key","elemsize")==12,"relative source shape keys")
    blocks={s.string(q,"KeyBlock","name"):q for q in s.entries(key,"Key","block","KeyBlock")}
    need(tuple(blocks)==("Summer spread","Opening blade","Drying margins") and
         all(s.integer(q,"KeyBlock","relative")==0 and not s.string(q,"KeyBlock","vgroup") and
             s.integer(q,"KeyBlock","flag")==0 and s.integer(q,"KeyBlock","totelem")==N for q in blocks.values()),
         "unsupported shape masks, flags, relative reference or topology")
    ad=s.resolve(s.pointer(key,"Key","adt"),"AnimData")
    need(all(not any(s.field(ad,"AnimData",k)) for k in ("nla_tracks","drivers","overrides"))
         and s.integer(ad,"AnimData","slot_handle")==0,"animated shape driver/NLA dependency")
    act=s.resolve(s.pointer(ad,"AnimData","action"),"bAction")
    need(s.string(s.field(act,"bAction","id"),"ID","name")=="ACKey.1052Action"
         and s.integer(act,"bAction","layer_array_num")==0,"exact owned action")
    curves={}
    for c in s.entries(act,"bAction","curves","FCurve"):
        paths=s.raw[s.pointer(c,"FCurve","rna_path")][1].split(b"\0",1)[0].decode()
        names=[n for n in CHANNELS if paths==f'key_blocks["{n}"].value']
        need(len(names)==1 and names[0] not in curves and s.integer(c,"FCurve","array_index")==0
             and s.integer(c,"FCurve","extend")==0 and s.pointer(c,"FCurve","driver")==0
             and not any(s.field(c,"FCurve","modifiers")),"unsupported owned curve")
        buf=s.resolve(s.pointer(c,"FCurve","bezt"),"BezTriple");step=s.layout["BezTriple"][1]
        need(len(buf)==step*s.integer(c,"FCurve","totvert"),"curve point buffer")
        rows=[]
        for i in range(0,len(buf),step):
            q=buf[i:i+step];x=struct.unpack("<9f",s.field(q,"BezTriple","vec"))
            rows.append((x[3],x[4],s.integer(q,"BezTriple","ipo")))
        need(all(a[0]<b[0] for a,b in zip(rows,rows[1:])),"source keys out of order")
        active=tuple(a for a,b in zip(rows,rows[1:]) if a[0]<STOP and b[0]>START)
        need(active and all(v[2]==1 for v in active),"non-linear source curve within clip")
        curves[names[0]]=rows
    need(set(curves)==set(CHANNELS),"missing original channels")
    times=sorted({START,STOP}|{x for r in curves.values() for x,y,i in r if START<x<STOP})
    def weight(row,f):
        for t,v,e in row:
            if t==f:return v
        a,b=next((a,b) for a,b in zip(row,row[1:]) if a[0]<f<b[0])
        need(a[2]==1,"not exact source LINEAR interpolation")
        return a[1]+(f-a[0])/(b[0]-a[0])*(b[1]-a[1])
    weights=[[weight(curves[k],f) for k in CHANNELS] for f in times]
    need(weights[0]==[1.,0.] and weights[-1]==[0.,1.] and all(0<=w<=1 for row in weights for w in row),
         "original start/end or weight range")
    def layer(dom,label,typ):
        cd=s.field(m,"Mesh",dom);raw=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        j=s.layout["CustomDataLayer"][1]
        b,=[raw[i:i+j] for i in range(0,len(raw),j) if s.string(raw[i:i+j],"CustomDataLayer","name")==label]
        need(s.integer(b,"CustomDataLayer","type")==typ,"source corner attribute layout")
        return s.pointer(b,"CustomDataLayer","data")
    ptr={n:s.pointer(q,"KeyBlock","data") for n,q in blocks.items()}
    ptr.update(corners=layer("ldata",".corner_vert",11),offsets=s.pointer(m,"Mesh","poly_offset_indices"))
    raw={p:b for _,p,_,_,b in s.blocks(lambda c,x,p,t,n:p in ptr.values())}
    need(len(raw)==len(ptr),"position/topology closure")
    for n,h in ENDPOINTS.items():
        need(len(raw[ptr[n]])==N*12 and sha(raw[ptr[n]])==h,"endpoint geometry digest")
    need(sha(raw[ptr["corners"]])==CORNERS and sha(raw[ptr["offsets"]])==OFFSETS,"polygon digests")
    corners=[x for x, in struct.iter_unpack("<i",raw[ptr["corners"]])]
    offsets=[x for x, in struct.iter_unpack("<i",raw[ptr["offsets"]])]
    polys=[corners[a:b] for a,b in zip(offsets,offsets[1:])]
    need(len(polys)==211 and all(len(f)>=3 and all(0<=i<N for i in f) for f in polys),"polygon closure")
    tri=[j for f in polys for k in range(1,len(f)-1) for j in (f[0],f[k],f[k+1])]
    # Convert the original Z-up coordinates to glTF Y-up via proper rotation (x,z,-y).
    def coords(n):return [(x,z,-y) for x,y,z in struct.iter_unpack("<3f",raw[ptr[n]])]
    basis=coords("Summer spread"); bv=[k for v in basis for k in v]
    displacements=[]
    for n in CHANNELS:
        other=coords(n);delta=[f32(b-a) for a,b in zip(bv,(x for v in other for x in v))]
        err=max(abs(f32(a+d)-b) for a,d,b in zip(bv,delta,(x for v in other for x in v)))
        need(err<3e-8,"portable float32 morph quantization exceeds 30 nm")
        displacements.append(delta)
    t=[f32((f-START)/FPS) for f in times]
    err=max(abs(f-(tt*FPS+START)) for f,tt in zip(times,t))
    need(err<.00004 and all(a<b for a,b in zip(t,t[1:])),"time float bound")
    data=bytearray();views=[];acc=[]
    def push(nums,pack,component,shape,n,target=None,limits=None):
        while len(data)%4:data.append(0)
        b=struct.pack("<"+pack*len(nums),*nums)
        v={"buffer":0,"byteOffset":len(data),"byteLength":len(b)}
        if target:v["target"]=target
        data.extend(b);views.append(v)
        a={"bufferView":len(views)-1,"componentType":component,"count":n,"type":shape}
        if limits:a.update(min=limits[0],max=limits[1])
        acc.append(a);return len(acc)-1
    pos=push(bv,"f",5126,"VEC3",N,34962,([min(v[j] for v in basis) for j in range(3)],
                                          [max(v[j] for v in basis) for j in range(3)]))
    index=push(tri,"H",5123,"SCALAR",len(tri),34963)
    targets=[]
    for d in displacements:
        targets.append({"POSITION":push(d,"f",5126,"VEC3",N,34962,
             ([min(d[j::3]) for j in range(3)],[max(d[j::3]) for j in range(3)]))})
    ti=push(t,"f",5126,"SCALAR",len(t),limits=([min(t)],[max(t)]))
    wt=push([v for w in weights for v in w],"f",5126,"SCALAR",len(t)*2)
    spec={"asset":{"version":"2.0","generator":"Archived Magnolia rank5344 donor clock"},
          "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"Neutral_rank5344_donor"}],
          "meshes":[{"primitives":[{"attributes":{"POSITION":pos},"indices":index,"targets":targets}],
                     "weights":weights[0],"extras":{"targetNames":CHANNELS,"originalPolygonIndices":polys}}],
          "animations":[{"name":"Archived_Y25_donor_clock_only","samplers":[{"input":ti,"output":wt,"interpolation":"LINEAR"}],
                         "channels":[{"sampler":0,"target":{"node":0,"path":"weights"}}]}],
          "buffers":[{"byteLength":len(data),"uri":"data:application/octet-stream;base64,"+base64.b64encode(data).decode()}],
          "bufferViews":views,"accessors":acc,
          "extras":{"scope":"Detached donor clock; no evaluated Orchard occurrence, rendering, material or app linkage.",
                    "source_sha256":SOURCE_SHA,"donor":DONOR,"raw_shape_key_sha256":ENDPOINTS,
                    "key_action":"Key.1052Action","sourceFps":30,"sourceStartFrame":START,
                    "sourceFrames":times,"sourceWeightsOpeningThenDrying":weights,
                    "routingGateFrameExclusive":[9669.5,9837.5],
                    "routingNote":"Original Orchard additionally gates live visibility; the complete portable donor clip intentionally extends outside the dedicated branch window.",
                    "maxGlTFTimeRepresentationErrorFrames":err,
                    "topology":"Original n-gons in extras, triangle fan for portable display; no materials or lighting."}}
    print(json.dumps(spec,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main()
