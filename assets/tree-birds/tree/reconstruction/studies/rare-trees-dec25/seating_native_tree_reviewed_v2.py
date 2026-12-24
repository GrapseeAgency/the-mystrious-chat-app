"""Optional geometry-only follow-up: an actual stem surface, not ring ordinal, determines seating."""
from pathlib import Path
import bpy, json, hashlib, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(bpy.data.filepath);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h==a['sha256'] and not bpy.data.libraries
S=bpy.context.scene;d=bpy.data;A=a['species'].startswith('Albizia')
outf=Path(sys.argv[sys.argv.index('--')+1]);assert not outf.exists()
struct={x['id']:x for x in a['stable_axis_history']}
depth={0:0}
for k,z in struct.items():
 if k:depth[k]=depth[z['parent']]+1
organs={'leaf':a['leaf_anchor_witnesses'],'flower':a['flower_anchor_witnesses'],'fruit':a['fruit_anchor_witnesses']}
def evaluated_axis(i,g):
 n=d.objects[struct[i]['native_object']].evaluated_get(g);verts=[n.matrix_world@v.co for v in n.data.vertices]
 p=[tuple(f.vertices) for f in n.data.polygons]
 surf=BVHTree.FromPolygons(verts,p,all_triangles=False,epsilon=.00001)
 side=11 if depth[i]<=1 else 7
 ncenter=len(verts)//side;assert ncenter in (9,13)
 c=[sum(verts[j*side:(j+1)*side],Vector())/side for j in range(ncenter)]
 return surf,c
def actual_polyline(x,centers):
 near=None
 for p,q in zip(centers,centers[1:]):
  d=q-p
  t=min(1.,max(0.,(x-p).dot(d)/d.length_squared))if d.length_squared>1.e-14 else 0.
  f=(x-p-t*d).length
  near=f if near is None else min(near,f)
 return near
def states(f):
 S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 cached={}; out={}
 for organ,rows in organs.items():
  W=[(r,d.objects[r['name']]) for r in rows]
  W=[(r,n)for r,n in W if not n.hide_render and n.scale.x>.06 and struct[r['axis']]['born']<=f]
  W=W if len(W)<65 else W[::max(1,len(W)//51)]
  receipts=[];hidden_parent=0;unusable_normal=0
  for r,n in W:
   i=r['axis'];o=d.objects[struct[i]['native_object']]
   if o.hide_render:hidden_parent+=1;continue
   if i not in cached:cached[i]=evaluated_axis(i,g)
   b,centers=cached[i];x=n.evaluated_get(g).matrix_world.translation
   q,normal,face,dist=b.find_nearest(x)
   if q is None or normal is None or normal.length<.3:unusable_normal+=1;continue
   probe=(x-q).dot(normal)
   # Solid-surface distance is signed only at a usable nearest normal. A tiny
   # positive value is not declared a failure without occlusion/render proof.
   receipts.append(dict(actor=n.name,parent_axis=i,inside_or_on_native_surface=probe<=.0001,
      nearest_wood_centerline_mm=actual_polyline(x,centers)*1000.,
      signed_normal_displacement_mm=probe*1000.,nearest_face_mm=dist*1000.))
  assert len(receipts)+hidden_parent+unusable_normal==len(W)
  worst=max(receipts,key=lambda r:r['signed_normal_displacement_mm'])if receipts else None
  out[organ]=dict(count=len(receipts),selected_candidate_count=len(W),skipped_hidden_parent_count=hidden_parent,unusable_native_surface_normal_count=unusable_normal,inside_or_on_native_surface=sum(q['inside_or_on_native_surface']for q in receipts),worst_surface_normal_probe=worst,
      largest_nearest_centerline_mm=max((q['nearest_wood_centerline_mm']for q in receipts),default=0.0))
 return out
frames=(15,30,48,175,380,534 if A else 510,594,666,738 if A else 774,822)
z=dict(native_master_sha256=h,identity=a['species'],stock=bpy.app.version_string,stock_dates={f:states(f) for f in frames},
    scope="Nearest actual Blender-evaluated polygon and centerline segment from sampled attached organs, not interpolation by ring index. Signed nearest-normal distance is a geometric witness, not a full watertight collision simulation. Does not write changes or render.")
with outf.open('x')as f:f.write(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
print("NATIVE SURFACE SEAT MEASUREMENTS SAVED",outf.name,flush=True)
