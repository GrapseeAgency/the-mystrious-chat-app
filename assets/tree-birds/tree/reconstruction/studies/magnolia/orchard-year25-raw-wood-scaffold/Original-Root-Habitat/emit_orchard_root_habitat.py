"""Original detached Orchard grade + complete raw verge components within a root-centred window."""
import argparse,gzip,hashlib,json,math,struct
from pathlib import Path
from verify_orchard_station_ledger import Source,SOURCE_SHA,SCENE

GRADE="Orchard floor • 01 only"
VERGE="Hummocks • 01 only"
R=1.25
WOOD_WORLD_SHA="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
GRASS_POSITION_SHA="19d5905c9c4188d6640d6b9bf10ea71929909ea208e62c4ff966547ec928d4b1"
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()

def archive(path):
    s=Source(path)
    scene=s.by_name("Scene",SCENE); seen=set(); obs=set()
    def walk(p):
        if p in seen:return
        seen.add(p);b=s.resolve(p,"Collection")
        obs.update(s.pointer(q,"CollectionObject","ob") for q in s.entries(b,"Collection","gobject","CollectionObject"))
        for q in s.entries(b,"Collection","children","CollectionChild"):
            walk(s.pointer(q,"CollectionChild","collection"))
    walk(s.pointer(scene,"Scene","master_collection"))
    types={"ModifierData","NodesModifierData","FCurve","BezTriple","AnimData"}
    for _,p,t,n,b in s.blocks(lambda c,x,p,t,n:s.types.get(t) in types or t==0 and x<256):
        s.raw[p]=(s.types[t],b)
    need(all(s.named["Object",n] in obs for n in (GRADE,VERGE,"Magnolia • specimen origin")),"original Scene object scope")
    def vec(ob,key):return struct.unpack("<3f",s.field(ob,"Object",key))
    g=s.by_name("Object",GRADE); v=s.by_name("Object",VERGE)
    zero=(0.,0.,0.);one=(1.,1.,1.)
    for ob in (g,v):
        need(vec(ob,"rot")==vec(ob,"dloc")==vec(ob,"drot")==zero and vec(ob,"dscale")==one and
             not any(s.field(ob,"Object","constraints")) and s.pointer(ob,"Object","parent")==0,"potential original transform drift")
    need(vec(g,"loc")== (0.,0.,-0.0020000000949949026) and vec(g,"size")== (9.,9.,1.) and
         vec(v,"loc")==zero and vec(v,"size")==one,"exact grade/verge transforms")
    need(s.pointer(g,"Object","adt")==0 and not any(s.field(g,"Object","modifiers")),"grade not truly static")
    lm,=[q for q in s.entries(v,"Object","modifiers","NodesModifierData")]
    mod=s.field(lm,"NodesModifierData","modifier")
    tree=s.resolve(s.pointer(lm,"NodesModifierData","node_group"),"bNodeTree")
    need(s.string(mod,"ModifierData","name")=="Grass • travelling breeze" and
         s.string(s.field(tree,"bNodeTree","id"),"ID","name")=="NTBreeze • in the orchard grass","unaccounted geometry modifier")
    ad=s.resolve(s.pointer(v,"Object","adt"),"AnimData")
    need(not any(s.field(ad,"AnimData","nla_tracks")) and not any(s.field(ad,"AnimData","drivers")),"verge transform dependencies")
    a=s.resolve(s.pointer(ad,"AnimData","action"),"bAction")
    need(s.integer(a,"bAction","layer_array_num")==0,"unexpected verge action layers")
    last={}
    for c in s.entries(a,"bAction","curves","FCurve"):
        path=s.raw[s.pointer(c,"FCurve","rna_path")][1].split(b"\0",1)[0]
        i=s.integer(c,"FCurve","array_index")
        need(path==b"delta_scale" and i in (0,1,2) and i not in last and
             s.integer(c,"FCurve","extend")==0 and not any(s.field(c,"FCurve","modifiers"))
             and s.pointer(c,"FCurve","driver")==0,"unsupported verge transform channel")
        b=s.resolve(s.pointer(c,"FCurve","bezt"),"BezTriple");n=s.layout["BezTriple"][1]
        bs=struct.unpack("<9f",s.field(b[-n:],"BezTriple","vec"))
        last[i]=bs[3:5]
    need(last=={i:(1145.,1.) for i in range(3)},"verge terminal unit delta scale")
    def layer(m,dom,key,ty):
        cd=s.field(m,"Mesh",dom)
        b=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer");w=s.layout["CustomDataLayer"][1]
        q,=[b[i:i+w] for i in range(0,len(b),w) if s.string(b[i:i+w],"CustomDataLayer","name")==key]
        need(s.integer(q,"CustomDataLayer","type")==ty,"source geometry datatype mismatch")
        return s.pointer(q,"CustomDataLayer","data")
    req={}
    for ob,name in ((g,"Plane.001"),(v,"Verge • tapered leaves")):
        p=s.pointer(ob,"Object","data")
        need(p==s.named["Mesh",name],"original Object to Mesh binding")
        m=s.resolve(p,"Mesh");need(s.pointer(m,"Mesh","key")==0,"unexpected shape channels")
        req[name]={"v":layer(m,"vdata","position",48),"e":layer(m,"edata",".edge_verts",46),
                   "l":layer(m,"ldata",".corner_vert",11),"o":s.pointer(m,"Mesh","poly_offset_indices")}
    needed={j for d in req.values() for j in d.values()}
    arrays={p:b for _,p,_,_,b in s.blocks(lambda c,x,p,t,n:p in needed)}
    need(set(arrays)==needed,"required source geometry closure")
    def part(name):
        d={k:arrays[p] for k,p in req[name].items()}
        v=list(struct.iter_unpack("<3f",d["v"]));e=list(struct.iter_unpack("<2i",d["e"]))
        ids=[q for q, in struct.iter_unpack("<i",d["l"])]
        off=[q for q, in struct.iter_unpack("<i",d["o"])]
        need(off[0]==0 and off[-1]==len(ids) and all(3<=b-a<=4 for a,b in zip(off,off[1:])),"original face layout")
        return d,v,e,[ids[a:b] for a,b in zip(off,off[1:])]
    gd,gv,ge,gf=part("Plane.001")
    need(len(gv)==4 and len(ge)==4 and len(gf)==1,"full original grade quad")
    grade_pts=[(x*9,y*9,z+vec(g,"loc")[2]) for x,y,z in gv]
    need(min(x for x,y,z in grade_pts)==-900 and max(x for x,y,z in grade_pts)==900 and
         min(y for x,y,z in grade_pts)==-900 and max(y for x,y,z in grade_pts)==900,"unexpected world grade extent")
    grade=["# Original Magnolia Orchard grade Plane.001, complete world-space object. Z up metres.",
           "# Original material/UV not exported. No evaluated plant footing or image claim.",
           "# Bind raw wood using its own specimen-to-world matrix before contextualizing grade.",
           "o Original_Orchard_Grade"]
    for p in grade_pts:grade.append("v "+" ".join(format(x,".17g") for x in p))
    grade.append("f "+" ".join(str(i+1) for i in gf[0]))
    grade_bytes=("\n".join(grade)+"\n").encode()
    vd,vv,ve,vf=part("Verge • tapered leaves")
    need(sha(vd["v"])==GRASS_POSITION_SHA and len(vv)==634140 and len(ve)==760968 and len(vf)==253656,"original verge source counts")
    n=len(vv)//5
    ranks=[j for j in range(n) if all(x*x+y*y<=R*R for x,y,z in vv[5*j:5*j+5])]
    need(len(ranks)==11760,"reviewed complete component selection changed")
    new={j:i for i,j in enumerate(ranks)}
    faces=[];counts=[0]*n;used=[0]*n;edge_count=[0]*n
    for e0,e1 in ve:
        i=e0//5;need(0<=e0<len(vv) and 0<=e1<len(vv) and e1//5==i,"raw component edge crosses selection unit")
        edge_count[i]+=1
    for face in vf:
        i=face[0]//5
        need(all(0<=v<len(vv) and v//5==i for v in face),"raw component polygon crosses selection unit")
        counts[i]+=1
        for k in face:used[i]|=1<<(k%5)
        if i in new:faces.append((i,face))
    need(all(counts[i]==2 and edge_count[i]==6 and used[i]==31 for i in range(n)),"raw five-vertex/two-face component partition")
    vb=b"".join(vd["v"][j*60:(j+1)*60] for j in ranks)
    fb=bytearray()
    for i,face in faces:
        fb.extend(struct.pack("<B"+"i"*len(face)+"I",len(face),*(new[i]*5+(v%5) for v in face),i))
    h=(f"ply\nformat binary_little_endian 1.0\n"
       "comment Magnolia Orchard original unmodified verge base in world axes; complete components within the 1.25m root window.\n"
       f"element vertex {len(ranks)*5}\nproperty float x\nproperty float y\nproperty float z\n"
       f"element face {len(faces)}\nproperty list uchar int vertex_indices\nproperty uint source_blade_index\nend_header\n").encode()
    ply=h+vb+fb
    gz=gzip.compress(ply,compresslevel=9,mtime=0)
    return {"Orchard-Original-Grade.obj":grade_bytes,"Orchard-Root-Verge-Raw.ply.gz":gz}, {
       "schema":"magnolia.orchard.root-habitat.raw.v1","master_sha256":SOURCE_SHA,"scene":SCENE,
       "scope":"Original complete grade; unchanged raw pre-breeze verge components subset, not evaluated pose or footing.",
       "coordinate_system":"Orchard original world, Z up metres. Align prior wood using its separate specimen-to-world matrix.",
       "prior_wood_world_matrix_sha256":WOOD_WORLD_SHA,
       "grade":{"object":GRADE,"mesh":"Plane.001","world_vertices_m":grade_pts,"source_face":gf[0],
                "world_loc_m":vec(g,"loc"),"world_scale":vec(g,"size"),"source_buffers_sha256":{k:sha(b) for k,b in gd.items()},
                "obj_sha256":sha(grade_bytes)},
       "verge":{"object":VERGE,"mesh":"Verge • tapered leaves","source_total_components":n,
                "selected_complete_components":len(ranks),"selected_vertices":len(ranks)*5,"selected_faces":len(faces),
                "scope_radius_world_m":R,"selection":"all 5 vertices satisfy X²+Y² <= radius², root origin (0,0); no cut polygons",
                "original_buffers_sha256":{k:sha(b) for k,b in vd.items()},
                "pre_modifier":True,"excluded_modifier":"Grass • travelling breeze","terminal_delta_scale_key":[1145,1,1,1],
                "sha256_decoded_ply":sha(ply),"sha256_gzip":sha(gz),"ply_bytes":len(ply),"gzip_bytes":len(gz)},
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("new_output_directory",type=Path);a=p.parse_args()
    files,report=archive(a.archive)
    files["Orchard-Root-Habitat.provenance.json"]=(json.dumps(report,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
    a.new_output_directory.mkdir(exist_ok=False)
    for name,b in files.items():
        with (a.new_output_directory/name).open("xb") as f:f.write(b)
if __name__=="__main__":main()
