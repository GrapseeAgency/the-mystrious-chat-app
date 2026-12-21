"""Read unmodified archived donor geometry. Candidate edges/faces, not native contacts."""
import hashlib,json,math,struct,sys
from pathlib import Path
from verify_orchard_station_ledger import Source

ATLAS_SHA="8d973c5921d6ab330565828b7e9935536aec990a1ce765ddcd33dabef245bf85"
if len(sys.argv)!=3:raise SystemExit("usage: read_source_seat_candidates.py R10.blend Orchard-Cup-Anatomy.source.json")
src=Source(Path(sys.argv[1])); b=Path(sys.argv[2]).read_bytes()
if hashlib.sha256(b).hexdigest()!=ATLAS_SHA:raise ValueError("anatomy pin")
atlas=json.loads(b); request={}; metadata={}
def layer(m,domain,name,typ):
 cd=src.field(m,"Mesh",domain); data=src.resolve(src.pointer(cd,"CustomData","layers"),"CustomDataLayer")
 stride=src.layout["CustomDataLayer"][1]
 hit,=[data[i:i+stride] for i in range(0,len(data),stride)
        if src.string(data[i:i+stride],"CustomDataLayer","name")==name]
 if src.integer(hit,"CustomDataLayer","type")!=typ:raise ValueError("attribute dtype")
 return src.pointer(hit,"CustomDataLayer","data")
for case in atlas["candidates"]:
 f=case["form"]
 for name in [case["authored_heart_donor_reference"]]+[f"Tepal {f:02}.{i:02} • attached to ground" for i in range(9)]:
  o=src.by_name("Object",name)
  if src.pointer(o,"Object","data")!=src.named["Mesh",name]:raise ValueError("object→mesh mismatch")
  m=src.by_name("Mesh",name)
  p={"vertices":layer(m,"vdata","position",48),"edges":layer(m,"edata",".edge_verts",46)}
  if name.startswith("Cup"):
   p["corners"]=layer(m,"ldata",".corner_vert",11);p["poly"]=src.pointer(m,"Mesh","poly_offset_indices")
  request[name]=p
  metadata[name]=[src.integer(m,"Mesh",n) for n in ("totvert","totedge","totloop","totpoly")]
want={v for p in request.values() for v in p.values()}
cells={p:b for _,p,_,_,b in src.blocks(lambda k,x,p,t,n:p in want)}
if set(cells)!=want:raise ValueError("missing requested archive buffers")
def rows(ptr,fmt):return list(struct.iter_unpack(fmt,cells[ptr]))
result={}
for name,p in request.items():
 nv,ne,nl,np=metadata[name]
 vs=rows(p["vertices"],"<3f"); edges=rows(p["edges"],"<2i")
 if len(vs)!=nv or len(edges)!=ne:raise ValueError("native topology counts")
 hp={k:hashlib.sha256(cells[v]).hexdigest() for k,v in p.items()}
 if not name.startswith("Cup"):
  # Deterministic selection restricted to edges whose two vertices are near the local hinge.
  # Minimize maximum endpoint norm, then edge index; do not replace the edge with the pivot.
  d,e,ab=min((max(math.hypot(*vs[a]),math.hypot(*vs[b])),i,[a,b])
            for i,(a,b) in enumerate(edges))
  result[name]={"feature":"proximal_tepal_edge_candidate","edge_id":e,"vertices":ab,
                "endpoints_local_m":[vs[i] for i in ab],"max_endpoint_norm_m":d,
                "buffer_sha256":hp}
 else:
  corners=[x[0] for x in rows(p["corners"],"<i")]
  offsets=[x[0] for x in rows(p["poly"],"<i")]
  if len(corners)!=nl or len(offsets)!=np+1 or offsets[-1]!=nl:raise ValueError("polygon storage")
  faces=[corners[a:b] for a,b in zip(offsets,offsets[1:])]
  # Basal face index candidates and signed z station; not an insertion classification.
  chosen=sorted((max(vs[i][2] for i in face),j,face) for j,face in enumerate(faces))[:7]
  result[name]={"feature":"lower_receptacle_face_candidates","candidates":[
    {"polygon_id":j,"vertices":ids,"upper_z_local_m":z,"corners_local_m":[vs[i] for i in ids]}
    for z,j,ids in chosen],"buffer_sha256":hp}
print(json.dumps({"schema":"anuxeve.magnolia.archived-seat-candidates.v1",
 "scope":"Actual authored donor points, edge indices, and face indices from R10. No Blender, branch contact, activation or evaluated correspondence.",
 "anatomy_sha256":ATLAS_SHA,"donors":result},ensure_ascii=False,sort_keys=True,indent=2))
