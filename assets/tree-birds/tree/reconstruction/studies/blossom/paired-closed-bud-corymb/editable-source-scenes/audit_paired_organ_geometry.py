"""Static serialized geometry/path custody for the two original local templates."""
import json,struct,sys
from pathlib import Path
import zstandard
from paired_organs_inputs import inputs
from audit_paired_organ_paths import audit,load_sdna,need,sha
def serialized_geometry(blend,bud,bloom):
    exact=inputs(bud,bloom)
    with blend.open("rb") as c,zstandard.ZstdDecompressor().stream_reader(c,read_across_frames=True) as f:
        b=f.read(10_000_001)
    need(len(b)<=10_000_000,"decoded derivative exceeds policy")
    blocks,order,types=load_sdna(b)
    # Recover serialized addresses from the same block headers. No Blender data or handle is opened.
    addrmap={}
    scenes={}
    oblocks=set()
    meshes=set()
    images=[]
    cursor=12
    for code,idx,n,x in blocks:
        p=struct.unpack_from("<Q",b,cursor+8)[0]
        cursor+=24+len(x)
        if p and code not in {b"REND",b"GLOB"}:
            need(p not in addrmap,"ambiguous saved block pointer")
            addrmap[p]=x,order[idx]
        if code==b"SC":
            scenes[p]=x
        if code==b"OB":
            oblocks.add(p)
        if code==b"ME":
            meshes.add(p)
        if code==b"IM":
            images.append(x)
        need(code not in {b"LI",b"MA",b"CA",b"LA",b"AC"},"unplanned external or appearance data block")
    def field(kind,path,x):
        offset=0
        for name in path.split("."):
            a,actual,fields=types[kind]
            need(a==actual,"unexpected alignment of "+kind)
            p,kind,n,m,ptr=fields[name]
            offset+=p
        return x[offset:offset+n],kind,n,m,ptr
    def pointer(kind,path,x):
        q,_,n,m,ptr=field(kind,path,x)
        need(n==8 and m==1 and ptr,"expected one saved pointer")
        return struct.unpack("<Q",q)[0]
    def fixed_str(kind,path,x):
        q,k,n,m,ptr=field(kind,path,x)
        need(k=="char" and n==m and not ptr,"expected original inline text")
        return bytes(q).split(b"\0",1)[0].decode("utf-8")
    def scalar(kind,path,x,fmt="i"):
        q,k,n,m,ptr=field(kind,path,x)
        need(not ptr and n==struct.calcsize("<"+fmt),"expected fixed saved scalar")
        return struct.unpack("<"+fmt,q)[0]
    def saved(p):
        return addrmap[p][0]
    def linked(start,kind):
        visited=set()
        while start:
            need(start not in visited,"unexpected saved pointer cycle")
            visited.add(start)
            x=saved(start)
            yield x
            start=pointer(kind,"next",x)
    def props(o,wanted):
        d=saved(pointer("Object","id.properties",o))
        source={}
        for q in linked(pointer("IDProperty","data.group.first",d),"IDProperty"):
            name=fixed_str("IDProperty","name",q)
            if name not in wanted:
                continue
            ty=scalar("IDProperty","type",q,"b")
            if ty==0:
                val=bytes(saved(pointer("IDProperty","data.pointer",q))).split(b"\0",1)[0].decode("utf-8")
            else:
                need(ty==1,"unexpected source role property type")
                val=scalar("IDProperty","data.val",q)
            need(name not in source,"duplicate source property")
            source[name]=val
        need(set(source)==wanted,"missing source object/key labels")
        return source
    def attribute(mesh,domain,name,bytes_expected):
        p=pointer("Mesh",domain+".layers",mesh)
        rows=saved(p)
        n=scalar("Mesh",domain+".totlayer",mesh)
        size=types["CustomDataLayer"][0]
        need(n*size<=len(rows),"short saved attribute table")
        out=[]
        for k in range(n):
            a=rows[k*size:(k+1)*size]
            if fixed_str("CustomDataLayer","name",a)==name:
                out.append(saved(pointer("CustomDataLayer","data",a)))
        q,=out
        need(len(q)>=bytes_expected and all(v==0 for v in q[bytes_expected:]),"attribute size or padding mismatch")
        return bytes(q[:bytes_expected])
    need(len(images)==1,"unexpected saved factory image inventory")
    empty_preview,=images
    need(fixed_str("Image","id.name",empty_preview)=="IMRender Result"
         and scalar("Image","source",empty_preview,"h")==5
         and not any(field("Image","name",empty_preview)[0])
         and not pointer("Image","packedfile",empty_preview)
         and not pointer("Image","packedfiles.first",empty_preview),"factory Render Result must be empty and internal")
    found=[]
    seen_o=set();seen_m=set()
    for spec,xyz,faces in exact:
        scene,name,bank,index,_,_,ply_pin,nv,nf,*_=spec
        sc,=[x for x in scenes.values() if fixed_str("Scene","id.name",x)=="SC"+scene]
        master=saved(pointer("Scene","master_collection",sc))
        child,=list(linked(pointer("Collection","children.first",master),"CollectionChild"))
        coll=saved(pointer("CollectionChild","collection",child))
        need(fixed_str("Collection","id.name",coll)=="GR"+bank and not pointer("Collection","gobject.first",master)
             and not pointer("Collection","children.first",coll),"wrong original collection ownership")
        q,=list(linked(pointer("Collection","gobject.first",coll),"CollectionObject"))
        op=pointer("CollectionObject","ob",q)
        need(op not in seen_o and op in oblocks,"missing independent editable organ object")
        seen_o.add(op); ob=saved(op)
        need(fixed_str("Object","id.name",ob)=="OB"+name,"wrong original template object")
        pr=props(ob,{"original_source_template","original_template_bank","original_template_bank_index","original_template_ply_sha256"})
        need((pr["original_source_template"],pr["original_template_bank"],pr["original_template_bank_index"],pr["original_template_ply_sha256"])==
             (name,bank,index,ply_pin),"saved original template provenance changed")
        need(not pointer("Object","parent",ob) and not pointer("Object","adt",ob) and not pointer("Object","modifiers.first",ob),
             "saved duplicate timeline, placement or modifier")
        for fld,v in {"loc":(0.,0.,0.),"rot":(0.,0.,0.),"size":(1.,1.,1.)}.items():
            need(struct.unpack("<3f",field("Object",fld,ob)[0])==v,"saved transform changed")
        mp=pointer("Object","data",ob)
        need(mp not in seen_m and mp in meshes,"missing independent editable mesh")
        seen_m.add(mp); mesh=saved(mp)
        nc=scalar("Mesh","totloop",mesh)
        need((scalar("Mesh","totvert",mesh),scalar("Mesh","totpoly",mesh),nc)==(nv,nf,sum(map(len,faces))),"saved counts differ")
        need(attribute(mesh,"vdata","position",12*nv)==xyz,"saved original vertex bytes differ")
        end=saved(pointer("Mesh","poly_offset_indices",mesh))
        off=struct.unpack_from("<"+"i"*(nf+1),end)
        ids=struct.unpack("<"+"i"*nc,attribute(mesh,"ldata",".corner_vert",4*nc))
        need(off[0]==0 and off[-1]==nc and list(ids[i:j] for i,j in zip(off[:-1],off[1:]))==faces,"saved face loops changed")
        found.append({"scene":scene,"template":name,"bank":bank,"bank_index":index,"vertices":nv,"polygons":nf})
    need(len(scenes)==2 and oblocks==seen_o and meshes==seen_m,"unaccounted saved organ or scene")
    return {"per_scene":found,"exact_serialized_original_vertices_and_polygon_loops":True,"opened_with_blender":False}
if __name__=="__main__":
    need(len(sys.argv)==5,"usage: python audit_paired_organ_geometry.py DERIVATIVE AUTHOR_RECEIPT BUD_DIR BLOOM_DIR")
    blend,receipt,bud,bloom=map(Path,sys.argv[1:])
    out=audit(blend.read_bytes(),receipt.read_bytes())
    out["serialized_geometry"]=serialized_geometry(blend,bud,bloom)
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False))
