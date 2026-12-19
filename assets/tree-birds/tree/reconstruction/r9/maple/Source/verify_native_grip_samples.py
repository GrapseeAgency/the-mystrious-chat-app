"""Bounded read-only native toe-contact audit on the published Maple R9 master.

Run Blender 4.3 in background on exact 85df5b96c… master with one thread.
Arguments after --: the exact fit_whiteeye_grip.py source and summer|autumn.
No output file or scene is saved; capture stdout for a reproducible receipt.
"""
import hashlib, importlib.util, json, pathlib, sys, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
args=sys.argv[sys.argv.index("--")+1:]
assert len(args)==2 and args[1] in ("summer","autumn")
source=pathlib.Path(args[0])
payload=source.read_bytes()
assert hashlib.sha1(b"blob "+str(len(payload)).encode("ascii")+b"\0"+payload).hexdigest()=="4fe8b82a1d05a73c005fd5a5c6dc105a0c36a816"
spec=importlib.util.spec_from_file_location('grip',source)
g=importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
assert hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest()==g.BASE
S=bpy.data.scenes[g.SCENE];bpy.context.window.scene=S
def fset(f):
 S.frame_set(int(f),subframe=f-int(f));return bpy.context.evaluated_depsgraph_get()
def actual_sample(f,seat,wood,ring):
 dg=fset(f);return dg,g.Bark.live(seat,wood,ring,dg)
def woodtri(dg,seat,wood):
 obj=wood.evaluated_get(dg); T=seat.evaluated_get(dg).matrix_world.inverted()@obj.matrix_world
 m=obj.to_mesh()
 try:
  m.calc_loop_triangles();return [T@v.co for v in m.vertices],[tuple(p.vertices) for p in m.loop_triangles]
 finally:obj.to_mesh_clear()
def lineage(objs):
 return tuple((o.name, o.parent.name if o.parent else '',o.data.name if o.data else '', tuple((m.name,m.type) for m in o.modifiers),
  tuple((cu.data_path,cu.array_index,tuple((tuple(k.co),k.interpolation) for k in cu.keyframe_points)) for cu in
        (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []))) for o in objs)
records=[]
index=(0 if args[1]=='summer' else 1)
for site,wn,ring,ids,radius,begin,end in (g.SITES[index],):
 print('SITE',site,flush=True)
 seat,wood=g.resolve_study(S,wn,ids)
 body=[o for o in seat.children if o.type=="EMPTY"];assert len(body)==1
 articulate=[o for o in body[0].children if o.type=="EMPTY"];assert len(articulate)==2
 actors=[wood,seat,*body,*articulate]
 act=lambda dg:tuple(tuple(tuple(row) for row in o.evaluated_get(dg).matrix_world) for o in actors)
 actorsraw=lineage(actors)
 tracks={o:(s,d,c,seq,lineage([o])[0][-1],o.data.materials[0].name) for o,(s,d,c,seq) in g.resolve_digits(seat,radius).items()}
 print("STRUCTURALLY RESOLVED",seat.name,wood.name,len(tracks),flush=True)
 f=2897 if begin==2874 else 2972
 dates=(f,f+.5,f+1);before={}
 for t in dates:
  dg=fset(t)
  before[t]=act(dg)
  if t%1:continue
  b=g.Bark.live(seat,wood,ring,dg)
  for s,d,c,seq,_,_ in tracks.values():
   v,k=g.fit(b,s,d,c);seq.append((t,v,k))
  print('AUTHORED LIVE',t,flush=True)
 for o,(_,_,_,seq,_,_) in tracks.items():g.animate_existing(o,seq)
 # Restrict the bounded run to genuine native start, midpoint, and end samples;
 # auxiliary published author requires its complete 97 visible-frame span.
 clearance=[]; deepest=0.;bary_error=0.
 for t in dates:
  dg,b=actual_sample(t,seat,wood,ring);now=act(dg)
  assert max(abs(x-y) for M,N in zip(before[t],now) for m,n in zip(M,N) for x,y in zip(m,n))<1e-7
  V,F=woodtri(dg,seat,wood)
  tri=BVHTree.FromPolygons(V,F,all_triangles=True)
  for o,(_,_,_,seq,keys,mat) in tracks.items():
   assert not o.hide_render and not o.hide_viewport and lineage([o])[0][-1]==keys and o.data.materials[0].name==mat
   e=o.evaluated_get(dg);m=e.to_mesh()
   try:
    q=seq[0][1] if t==f else seq[1][1] if t==f+1 else [x.lerp(y,.5) for x,y in zip(seq[0][1],seq[1][1])]
    assert len(m.vertices)==len(q) and max((p.co-v).length for p,v in zip(m.vertices,q))<.000003
    for idx,lo,hi in seq[0][2]:
     x=m.vertices[idx].co; h,n,j,dist=tri.find_nearest(x,.005); assert h is not None
     a,b0,c0=(V[k] for k in F[j]);w=barycentric_transform(h,a,b0,c0,Vector((1.,0.,0.)),Vector((0.,1.,0.)),Vector((0.,0.,1.)))
     err=(a*w.x+b0*w.y+c0*w.z-h).length
     assert min(w)>=-.0001 and abs(sum(w)-1.)<.0001 and err<.0000003, (site,t,o.name,idx,tuple(w),err)
     bary_error=max(bary_error,err)
     gap=dist if (x-h).dot(n)>=0 else -dist
     assert lo<=gap<=hi,(site,t,o.name,idx,gap)
     clearance.append(gap)
     for j in range(idx-g.RADIAL//2,idx+g.RADIAL//2):
      gap=g.signed_gap(b,m.vertices[j].co)
      assert gap>=lo, (site,t,o.name,j,'deep bite',gap)
      deepest=min(deepest,gap)
   finally:e.to_mesh_clear()
  print('PROVEN LIVE BARYCENTRIC',t,len(clearance),flush=True)
 assert lineage(actors)==actorsraw
 records.append(dict(site=site,native_bark=wn,dates=dates,contacts=len(clearance),
                     signed_contact_mm=[min(clearance)*1000,max(clearance)*1000],
                     max_bark_compression_mm=-deepest*1000,max_barycentric_location_error_mm=bary_error*1000,
                     preserved_raw_actor_lineage_original_toe_hide_tracks_and_sampled_posture_snapshot=True))
 print('PROVEN COMPLETE SITE',json.dumps(records[-1]),flush=True)
print('PROOF',json.dumps(records),flush=True)
