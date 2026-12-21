"""Emit exact Orchard donor shape keys in neutral space, not an evaluated seasonal pose."""
import hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source,SOURCE_SHA,SCENE

DONOR="Blade flex 01.25.5344 | original tissue"
MESH="Young lamina / trunk-0-0-0-0:n0-leaf"
CARRIER="Leaf • living calendar"
GROUP="Draw of Air · 01 / Leaf • living calendar"
COLLECTION="Draw of Air source mesh · 01 / 25 / 5344"
PREFIX="25 · 5344"
RANK=5344
N=343
EXPECTED={
 "Opening blade":"cf7e1b08324145667aba57e6d06885902d82fa3d98e49977b04dfa93aaea081d",
 "Summer spread":"027ac61c754b895d057e17ba383ade5b9a87ab285d8a4855314ba94f0190ec09",
 "Drying margins":"ba632627db639f4fe93ad8fcd7c1e81907fa9b8cf14a40b53c31f26aa115fa3a",
}
def need(ok,why):
    if not ok: raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if len(sys.argv)!=2:raise SystemExit("usage: emit_rank5344_leaf_endpoints.py EXACT_MAGNOLIA_R10.blend")
    s=Source(Path(sys.argv[1]))
    kinds={"Key","KeyBlock","bNode","bNodeSocket","bNodeLink","bNodeSocketValueInt",
           "bNodeSocketValueFloat","bNodeSocketValueCollection","NodesModifierData"}
    for _,p,t,n,b in s.blocks(lambda k,x,p,t,n:s.types.get(t) in kinds):
        s.raw[p]=(s.types[t],b)
    carrier=s.by_name("Object",CARRIER)
    group=s.named["bNodeTree",GROUP]
    need(group in [s.pointer(q,"NodesModifierData","node_group")
                   for q in s.entries(carrier,"Object","modifiers","NodesModifierData")],
         "original Orchard carrier group")
    scene=s.by_name("Scene",SCENE); fmarks={}
    for q in s.entries(scene,"Scene","markers","TimeMarker"):
        label=s.string(q,"TimeMarker","name")
        if label in {"First leaves","25 · Summer","First amber","Leaf flight"}:
            fmarks[label]=s.integer(q,"TimeMarker","frame")
    need(fmarks=={"First leaves":9651,"25 · Summer":9721,"First amber":9813,"Leaf flight":9835},"Orchard marker pin")
    cc=s.by_name("Collection",COLLECTION)
    need([s.pointer(x,"CollectionObject","ob") for x in s.entries(cc,"Collection","gobject","CollectionObject")]
         ==[s.named["Object",DONOR]] and not list(s.entries(cc,"Collection","children","CollectionChild")),
         "one original rank donor collection")
    g=s.resolve(group,"bNodeTree");T="bNode";U="bNodeSocket";L="bNodeLink"
    nodes={s.string(q,T,"name"):q for q in s.entries(g,"bNodeTree","nodes",T)}; links=set()
    for q in s.entries(g,"bNodeTree","links",L):
        def getter(field,ty,key):return s.string(s.resolve(s.pointer(q,L,field),ty),ty,key)
        links.add((getter("fromnode",T,"name"),getter("fromsock",U,"identifier"),
                   getter("tonode",T,"name"),getter("tosock",U,"identifier")))
    need({("Existing stable point position in the file","Index",PREFIX+" original raw point","A_INT"),
          (PREFIX+" original visibility controls still govern","Boolean",PREFIX+" original socket and complete old transform","Selection"),
          (PREFIX+" exact original mesh via local flex","Instances",PREFIX+" original socket and complete old transform","Instance"),
          ("Spring Span | leaf width catches up to length","Socket_4",PREFIX+" original socket and complete old transform","Scale")}<=links,
         "rank, visibility, donor or scale link drift")
    def default(n,sock,ty):
        q,=[x for x in s.entries(nodes[n],T,"inputs",U) if s.string(x,U,"identifier")==sock]
        return s.field(s.resolve(s.pointer(q,U,"default_value"),ty),ty,"value")
    need(struct.unpack("<i",default(PREFIX+" original raw point","B_INT","bNodeSocketValueInt"))[0]==RANK,
         "not saved rank5344")
    need(struct.unpack("<Q",default(PREFIX+" exact original mesh via local flex","Collection",
                                    "bNodeSocketValueCollection"))[0]==s.named["Collection",COLLECTION],
         "donor pointer")
    days=[]
    for suffix,op in ((" earlier than this is old",16),(" fall and litter stay old",15)):
        q=PREFIX+suffix
        need(s.integer(nodes[q],T,"custom1")==op,"season predicate drift")
        days.append(struct.unpack("<f",default(q,"Value_001","bNodeSocketValueFloat"))[0])
    need(days==[9669.5,9837.5],"season gate drift")
    mesh=s.by_name("Mesh",MESH);donor=s.by_name("Object",DONOR)
    need(s.pointer(donor,"Object","data")==s.named["Mesh",MESH] and s.integer(mesh,"Mesh","totvert")==N,
         "frozen leaf mesh binding")
    key=s.resolve(s.pointer(mesh,"Mesh","key"),"Key")
    need(s.string(s.field(key,"Key","id"),"ID","name")=="KEKey.1052"
         and s.integer(key,"Key","elemsize")==12,"key ID/layout")
    ptr={}
    for q in s.entries(key,"Key","block","KeyBlock"):
        label=s.string(q,"KeyBlock","name")
        if label in EXPECTED:
            need(label not in ptr and s.integer(q,"KeyBlock","totelem")==N,"endpoint count")
            ptr[label]=s.pointer(q,"KeyBlock","data")
    need(ptr.keys()==EXPECTED.keys(),"endpoint trio missing")
    cd=s.field(mesh,"Mesh","ldata")
    buf=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer");step=s.layout["CustomDataLayer"][1]
    q,=[buf[x:x+step] for x in range(0,len(buf),step)
        if s.string(buf[x:x+step],"CustomDataLayer","name")==".corner_vert"]
    need(s.integer(q,"CustomDataLayer","type")==11,"corner layout")
    ptr["corners"]=s.pointer(q,"CustomDataLayer","data")
    ptr["offsets"]=s.pointer(mesh,"Mesh","poly_offset_indices")
    attr=s.columns("Leaf • living calendar • anchors",23643,["form","born","retire","start","end"])
    need(s.pointer(carrier,"Object","data")==s.named["Mesh","Leaf • living calendar • anchors"],"original station mesh")
    all_ptr=set(ptr.values())|{p for p,_ in attr.values()}
    chunks={p:b for _,p,_,_,b in s.blocks(lambda c,x,p,t,n:p in all_ptr)}
    need(set(chunks)==all_ptr,"source buffer closure")
    vals={k:struct.unpack_from("<f",chunks[p],4*RANK)[0] for k,(p,_) in attr.items()}
    need(vals["form"]==10 and vals["start"]==125.13204193115234 and vals["end"]==305.558349609375,
         "station rank source fields")
    ls=[i for i, in struct.iter_unpack("<i",chunks[ptr["corners"]])]
    off=[i for i, in struct.iter_unpack("<i",chunks[ptr["offsets"]])]
    need(len(ls)==846 and len(off)==212 and off[0]==0 and off[-1]==len(ls) and
         all(0<=x<N for x in ls) and all(v-u>=3 for u,v in zip(off,off[1:])),"source polygon topology")
    print("# Magnolia Orchard rank5344 original foliage endpoints. Neutral shape-key study, not date-specific visibility.")
    print("# Three original frozen shape-key arrays, preserving all 343 vertices and 211 polygons each.")
    print("# Z up, metres, Y layout offsets -0.25 / 0 / +0.25 only.")
    print(f"# Original R10 {SOURCE_SHA} | {DONOR} | Key.1052 | form 10, raw index {RANK}")
    print("# Original source station POINT values "+json.dumps(vals,sort_keys=True))
    print("# Donor graph exclusive frame gate 9669.5 < frame < 9837.5 plus original visibility; not an observed interval.")
    print("# Original corners "+sha(chunks[ptr["corners"]])+"; polygon offsets "+sha(chunks[ptr["offsets"]]))
    for j,(p,name,y) in enumerate((("Opening blade","Opening_Blade",-.25),("Summer spread","Summer_Spread",0.),
                                    ("Drying margins","Drying_Margins",.25))):
        raw=chunks[ptr[p]]
        need(len(raw)==N*12 and sha(raw)==EXPECTED[p],"native archive shape-key bytes")
        print("# "+p+" source position bytes "+EXPECTED[p]);print("o Orchard5344_"+name)
        for x,a,z in struct.iter_unpack("<3f",raw):
            ps=(x,a+y,z);need(all(math.isfinite(v) for v in ps),"nonfinite original geometry")
            print("v "+" ".join(format(v,".17g") for v in ps))
        for a,b in zip(off,off[1:]):
            print("f "+" ".join(str(i+1+j*N) for i in ls[a:b]))
if __name__=="__main__":main()
