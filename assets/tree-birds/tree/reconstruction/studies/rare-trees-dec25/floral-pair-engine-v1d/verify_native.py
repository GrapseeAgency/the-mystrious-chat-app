"""Read-only native Blender verification. Does not render or save."""
import bpy,sys,json,hashlib,argparse,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True)
a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);q=Path(a.input)
assert hashlib.sha256(q.read_bytes()).hexdigest()==a.sha256
bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False)
s=bpy.context.scene;assert s["taxon"].startswith(("Rhododendron","Camellia"))
G=json.loads(bpy.data.texts["Living tree axial graph.json"].as_string())
wo=[o for o in s.objects if "axis_id" in o];fol=[o for o in s.objects if o.name.startswith("Evergreen leaf cohort")]
pi=[o for o in s.objects if o.name.startswith("Juvenile pioneer foliage")]
bl=[o for o in s.objects if o.name.startswith("Open flower")];bd=[o for o in s.objects if o.name.startswith("Resting bud")];fr=[o for o in s.objects if o.name.startswith("Fruit capsule")]
assert len(wo)==len(G["axes"]) and len(fol)==sum(not x.get("interim",False) for x in G["sites"]) and len(pi)==sum(x.get("interim",False) for x in G["sites"])
assert len(bl)==sum(1 for x in G["sites"] if x["flower"])
assert len(bl)==len(bd)==len(fr)
wo.sort(key=lambda o:o["axis_id"])
for o,g in zip(wo,G["axes"]):
 pts=o.data.splines[0].points;assert len(pts)==len(g["points"])
 assert max(math.dist(tuple(p.co)[:3],tuple(q)) for p,q in zip(pts,g["points"]))<2e-6
 assert o["parent_axis"]==g["parent"] and abs(o["arc_station"]-g["station"])<1e-7
 assert o.data.dimensions=='3D' and o.data.use_fill_caps and o.data.materials
organs=[m for m in bpy.data.meshes if ' | ' in m.name or m.name.startswith("Seedling")]
geo={};tot=0
for m in organs:
 assert m.vertices and m.polygons and m.materials
 assert all(math.isfinite(c) for v in m.vertices for c in v.co)
 m.calc_loop_triangles();tot+=len(m.loop_triangles)
 assert m.loop_triangles
 geo[m.name]={"vertices":len(m.vertices),"faces":len(m.polygons),"triangles":len(m.loop_triangles)}
states={}
for f in (1,85,180,365,400,533,648,710):
 s.frame_set(f);bpy.context.view_layer.update()
 x=dict(trunk_fraction=float(wo[0].data.bevel_factor_end),trunk_bevel_depth=float(wo[0].data.bevel_depth),grown_axes=sum(o.data.bevel_factor_end>.999 for o in wo),evergreen_cohorts=sum(o.scale.x>.85 for o in fol),pioneer_leaves=sum(o.scale.x>.45 for o in pi),open_flowers=sum(o.scale.x>.45 for o in bl),buds=sum(o.scale.x>.4 for o in bd),fruit=sum(o.scale.x>.3 for o in fr))
 states[str(f)]=x
 if f>=365:assert x['grown_axes']==len(wo) and x['evergreen_cohorts']>=.95*len(fol)
 if f==180:assert x["pioneer_leaves"]>20
 if f==1:assert x['trunk_fraction']<.05 and x['open_flowers']==0
 if f==400:assert x['open_flowers']>len(bl)*.35
 if f==533:assert x['fruit']>0 and x['open_flowers']==0
 if f==648:assert x['buds']>0 and x['open_flowers']==0
assert states["1"]["trunk_fraction"]<states["85"]["trunk_fraction"]<states["180"]["trunk_fraction"]<states["365"]["trunk_fraction"]
assert s.camera.name=="Main fixed root portrait"
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert hashlib.sha256(q.read_bytes()).hexdigest()==a.sha256
print("NATIVE_REOPEN_VERIFIED",json.dumps(dict(taxon=s["taxon"],sha256=a.sha256,axis_count=len(wo),organ_prototypes=len(organs),prototype_triangles=tot,mesh_inventory=geo,states=states,camera=s.camera.name,editor_native=True,scope="native read-only source/animation state; no frame render or app parity"),separators=(',',':')))
