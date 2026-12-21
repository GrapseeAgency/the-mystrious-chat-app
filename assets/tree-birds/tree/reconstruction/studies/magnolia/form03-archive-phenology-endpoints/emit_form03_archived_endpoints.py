"""Export two exact archived Form03 endpoint KeyBlocks; no interpolation or Blender."""
from pathlib import Path
import hashlib,math,struct,sys
from verify_orchard_station_ledger import Source,SOURCE_SHA

ARCHIVE="Cup 03 • nine tepals"
MESH="Double tepals / trunk-0-0-2:n4-flower"
SHA={
 "Open":"19290f22d52e3df5cc7b2dcb19c74a48fce57d8ad61c006e750d03e620f3225f",
 "Tightly furled":"b3e0aecfce996bd5cc9ea98193fe09cb941ab88bf1dfab45a2042df8da2790d9",
}
N=1620
F=1518
def need(v,message):
    if not v:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()

def main():
    if len(sys.argv)!=2:raise SystemExit("usage: emit_form03_archived_endpoints.py ORIGINAL_R10.blend")
    s=Source(Path(sys.argv[1]))
    ob=s.by_name("Object",ARCHIVE); mid=s.pointer(ob,"Object","data")
    need(mid==s.named["Mesh",MESH],"exact archived mesh binding")
    m=s.resolve(mid,"Mesh");kid=s.pointer(m,"Mesh","key")
    for _,p,j,_,b in s.blocks(lambda c,x,p,t,n:p==kid or s.types.get(t)=="KeyBlock"):
        s.raw[p]=(s.types[j],b)
    k=s.resolve(kid,"Key")
    need(s.string(s.field(k,"Key","id"),"ID","name")=="KEKey.1028"
         and s.integer(k,"Key","elemsize")==12,"exact shape-key datablock/layout")
    keys={}
    for b in s.entries(k,"Key","block","KeyBlock"):
        name=s.string(b,"KeyBlock","name")
        if name in SHA:
            need(name not in keys and s.integer(b,"KeyBlock","totelem")==N,"unexpected endpoint layout")
            keys[name]=s.pointer(b,"KeyBlock","data")
    need(keys.keys()==SHA.keys(),"missing exact endpoints")
    def layer(dom,name,typ):
        cd=s.field(m,"Mesh",dom)
        buf=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer");step=s.layout["CustomDataLayer"][1]
        row,=[buf[i:i+step] for i in range(0,len(buf),step)
              if s.string(buf[i:i+step],"CustomDataLayer","name")==name]
        need(s.integer(row,"CustomDataLayer","type")==typ,"mesh property type drift")
        return s.pointer(row,"CustomDataLayer","data")
    p={"corners":layer("ldata",".corner_vert",11),"offsets":s.pointer(m,"Mesh","poly_offset_indices"),
       "basis_position":layer("vdata","position",48),**keys}
    wanted=set(p.values())
    raw={j:b for _,j,_,_,b in s.blocks(lambda c,x,j,t,n:j in wanted)}
    need(set(raw)==wanted,"endpoint/topology closure")
    st={k:raw[v] for k,v in p.items()}
    need(st["Open"]==st["basis_position"],"saved Open does not match actual archive Position")
    for name,expected in SHA.items():
        need(len(st[name])==N*12 and sha(st[name])==expected,"endpoint bytes mismatch")
    a,b=st["Open"],st["Tightly furled"]
    need(a[1134*12:]==b[1134*12:],"non-tepal vertices changed in authored endpoint")
    loops=[j for j, in struct.iter_unpack("<i",st["corners"])]
    offs=[j for j, in struct.iter_unpack("<i",st["offsets"])]
    need(len(offs)==F+1 and offs[0]==0 and offs[-1]==len(loops) and
         all(0<=j<N for j in loops) and all(b-a>=3 for a,b in zip(offs,offs[1:])),"archive polygon topology")
    print("# Magnolia R10 Form03 frozen shape-key comparison; not an Orchard frame or beauty result")
    print("# Blender Z up, metres. Tightly furled at X=-0.125m; Open at X=+0.125m. Layout only.")
    print(f"# Immutable master SHA256 {SOURCE_SHA}; mesh {MESH}; Key.1028")
    print(f"# Untouched shared topology offsets SHA256 {sha(st['offsets'])}; corners SHA256 {sha(st['corners'])}")
    for i,(name,obj,x) in enumerate((("Tightly furled","Cup03_Original_Tightly_Furled",-.125),
                                      ("Open","Cup03_Original_Open",.125))):
        print(f"# Raw {name} endpoint SHA256 {SHA[name]}")
        print("o "+obj)
        for v in struct.iter_unpack("<3f",st[name]):
            q=(v[0]+x,v[1],v[2]);need(all(math.isfinite(j) for j in q),"nonfinite endpoint")
            print("v "+" ".join(format(j,".17g") for j in q))
        for lo,hi in zip(offs,offs[1:]):
            print("f "+" ".join(str(j+1+i*N) for j in loops[lo:hi]))
if __name__=="__main__":main()
