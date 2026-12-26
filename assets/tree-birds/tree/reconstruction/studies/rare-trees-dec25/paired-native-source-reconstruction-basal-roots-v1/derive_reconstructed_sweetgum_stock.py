#!/usr/bin/env python3
"""Derive new independent native static and lifecycle stock from immutable
original Sweetgum V4 reopen. Original full 11-date native lifecycle conditions
remain; separate exact raw-source stock proves actual 20 shape keys, geometry
loops/materials, packed bark and metric chart attribute byte equality."""
import argparse,hashlib
from pathlib import Path
OLD="efeca5bd74e32693407d907b971d8a81a8a78c7ef87069489508a37f8ef82695"
TAIL=r'''
CACHE_SHA="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK_SHA="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
KEYAGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.)
def digest_arr(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def source_members(path,name,expected):
 p=path/name;need(p.is_file() and not p.is_symlink() and sha(p)==expected,"actual exact source cache manifest")
 j=json.loads(p.read_bytes())
 for k,r in j["members"].items():
  q=path/k;need(q.is_file() and not q.is_symlink() and q.stat().st_size==r["bytes"] and sha(q)==r["sha256"],"actual exact input source member "+k)
 return j
def static_stock(s,cache,bark):
 cm=source_members(cache,"Reconstructed-Cambial-Source-Cache.json",CACHE_SHA)
 bm=source_members(bark,"Reconstructed-Living-Bark-Source.json",BARK_SHA)
 tree=s.objects[NAME];m=tree.data;nv=290461
 note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string())
 need(note["edition"]=="native-source-reconstruction-basal-roots-v1" and note["exact_new_source_cache_sha256"]==CACHE_SHA and note["actual_rooted_bark_source"]["source_bark_cache_sha256"]==BARK_SHA,"actual authored candidate source proof")
 topo=native_cambial_topology(tree,note,nv)
 need(topo["native_surface_faces"]==308409 and topo["native_closed_edges"]==598868 and topo["native_connected_components"]==1,"actual source-gated welded geometry")
 kb=m.shape_keys.key_blocks;need(len(kb)==20,"all original exact 20 native shape keys")
 keyproof=[]
 for i,a in enumerate(KEYAGES):
  n="Wood-Age-"+format(a,".3f").replace(".","p")+".f32le"
  x=np.empty(nv*3,dtype="<f4");kb[i].data.foreach_get("co",x)
  need(x.nbytes==cm["members"][n]["bytes"] and digest_arr(x)==cm["members"][n]["sha256"],"actual native coordinate array equal to new pure source "+n)
  keyproof.append({"index":i,"name":kb[i].name,"age":a,"sha256":digest_arr(x)})
 nf=len(m.polygons);N=len(m.loops)
 lo=np.empty(N,dtype="<i4");m.loops.foreach_get("vertex_index",lo)
 need(digest_arr(lo)==cm["members"]["Face-Indices.i32le"]["sha256"],"exact native source face indices")
 starts=np.empty(nf,dtype="<i4");m.polygons.foreach_get("loop_start",starts)
 offsets=np.r_[starts,N].astype("<i4")
 need(digest_arr(offsets)==cm["members"]["Face-Offsets.i32le"]["sha256"],"exact native source face offsets")
 roles=np.empty(nf,dtype="<i4");m.polygons.foreach_get("material_index",roles)
 need(digest_arr(roles)==cm["members"]["Face-Material-Roles.i32le"]["sha256"],"exact native source original per-face material")
 attrproof={}
 for n,p,c in (("cambial_bark_axis_flow","Flow.f32le",3),("cambial_bark_birth_age","Birth.f32le",1),("living_bark_radial_metres","Radial.f32le",3),("living_bark_axial_metres","Axial.f32le",1)):
  at=m.attributes[n];need(at.domain=="POINT" and len(at.data)==nv,"actual native exact physical chart domain")
  x=np.empty(nv*c,dtype="<f4");at.data.foreach_get("vector" if c==3 else "value",x)
  h=digest_arr(x);need(h==bm["members"][p]["sha256"],"actual persisted exact native physical bark chart "+n)
  attrproof[n]={"sha256":h,"float_count":len(x)}
 img=bpy.data.images[note["actual_rooted_bark_source"]["native_atlas_name"]]
 need(img.packed_file is not None and tuple(img.size)==(640,1152) and img.colorspace_settings.name=="Non-Color","actual self-contained packed authored analytic bark atlas")
 f=np.empty(640*1152*4,dtype=np.float32);img.pixels.foreach_get(f);rgba=np.rint(np.clip(f,0,1)*255).astype(np.uint8)
 need(digest_arr(rgba)==bm["members"]["Stratified-RGBA.u8"]["sha256"],"actual native packed source pixels equal authored data")
 for role in (0,1):
  mat=m.materials[role];tex=[n for n in mat.node_tree.nodes if n.bl_idname=="ShaderNodeTexImage"]
  need(len(tex)==3 and all(n.image==img for n in tex) and not any(n.bl_idname in ("ShaderNodeTexNoise","ShaderNodeTexVoronoi") for n in mat.node_tree.nodes),"actual role0/1 curvilinear stratified material")
 return {"native_topology":topo,"actual_20_native_shape_keys":keyproof,"actual_native_face_indices_sha256":digest_arr(lo),
 "actual_native_face_offsets_sha256":digest_arr(offsets),"actual_native_face_roles_sha256":digest_arr(roles),
 "actual_native_metric_bark_fields":attrproof,"actual_native_packed_atlas_sha256":digest_arr(rgba),"actual_native_role_materials_preserved":True}
def main():
 q=argparse.ArgumentParser();q.add_argument("--scope",choices=("static","lifecycle"),required=True);q.add_argument("--species",choices=tuple(PINS),required=True);q.add_argument("--master-sha",required=True);q.add_argument("--cache",type=Path,required=True);q.add_argument("--bark",type=Path,required=True);q.add_argument("--out",type=Path,required=True)
 a=q.parse_args(sys.argv[sys.argv.index("--")+1:]);f=Path(bpy.data.filepath).resolve();s=bpy.context.scene;n,title,nv,l=PINS[a.species]
 need(bpy.app.version==(4,3,2) and f.name==n and sha(f)==a.master_sha and s.name==title and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact new independent native source candidate")
 need(a.out.is_dir() and not list(a.out.iterdir()) and not a.out.is_symlink(),"fresh independent stock output")
 if a.scope=="static":
  proof=static_stock(s,a.cache,a.bark);frames=[0];out={"actual_static_source_stock":proof};name="Native-Static-Readback.json"
 else:
  x,micro=check(s,a.species,nv);frames=[v["frame"]for v in x];out={"anatomy_in_editable":micro,"frames":x};name="Native-Lifecycle-Readback.json"
 need(sha(f)==a.master_sha,"native actual editable unchanged")
 out.update({"scope":a.scope,"master_sha256":a.master_sha,"species":a.species,"source_unchanged":True,"edition":"native-source-reconstruction-basal-roots-v1","actual_source_cache_sha256":CACHE_SHA,"actual_source_bark_cache_sha256":BARK_SHA,"no_render_or_app_claim":True})
 with (a.out/name).open("x") as o:json.dump(out,o,indent=2,sort_keys=True);o.write("\n")
 print("RARE_NATIVE_READBACK",json.dumps({"frames":frames,"species":a.species},sort_keys=True),flush=True)
if __name__=="__main__":main()
'''
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();b=a.stock.read_bytes()
 if hashlib.sha256(b).hexdigest()!=OLD:raise RuntimeError("exact immutable V4 stock script")
 s=b.decode();s=s[:s.index("def main():")]
 for o,n in [('American-Sweetgum-Cambial-Crown-v4.blend','American-Sweetgum-Rooted-Reconstruction-v1.blend'),
 ('American Sweetgum | Cambial Crown','American Sweetgum | Rooted Reconstruction V1'),('290447','290461'),
 ('note["edition"]=="native-v4"','note["edition"]=="native-source-reconstruction-basal-roots-v1"'),('308379','308409'),('598824','598868')]:
  if s.count(o)!=1:raise RuntimeError("unique source anchor "+o)
  s=s.replace(o,n)
 s+=TAIL
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(hashlib.sha256(a.out.read_bytes()).hexdigest())
if __name__=="__main__":main()
