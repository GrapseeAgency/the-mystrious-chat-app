"""Replace the candidate's lower rootstock wall with one connected natural flare.
No pegs/stickers, no re-shaping the earlier age assets and no adjustment above
the explicit join below the old graft. Variable circumferential lobes trace
buttress directions and fade into the source trunk ring exactly.
"""
import bpy,bmesh,sys,math,json,struct,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1])
co=bpy.data.collections['01 Woody organs'];old=co.objects['TRUNK'];ground=bpy.data.objects['Neutral matte ground'].location.z
others=[o for o in co.objects if o!=old];oldmesh=old.data
def forward(o):return [o.matrix_world@p.co for p in o.data.vertices]
source=forward(old);n=11;assert len(source)%n==0
allrings=[source[i:i+n] for i in range(0,len(source),n)]
center=lambda v:sum(v,V())/len(v)
cr=list(map(center,allrings))
join=next(i for i,p in enumerate(cr) if p.z>=ground+.073)
assert 0<join<5,(join,[p.z for p in cr[:5]])
top=allrings[join];z1=center(top).z
assert z1<=.100+ground and z1<old.get('graft_union_height_m',.110)+.001
base=allrings[0];origin=center(base)
cap=ground
rad=sum((p-origin).length for p in base)/n
assert rad>.07
inv=old.matrix_world.inverted()
def fingerprint(obs):
 h=hashlib.sha256()
 for o in sorted(obs,key=lambda v:v.name):
  h.update(o.name.encode()+b'\0')
  for p in forward(o):h.update(struct.pack('<fff',*p))
 return h.hexdigest()
lock=fingerprint(others);actual=list(range(join*n,len(source)))
Vnew=[source[i].copy() for i in actual]
map0={i:i-join*n for i in actual};faces=[];oldface=[]
for p in oldmesh.polygons:
 if all(i in map0 for i in p.vertices):
  faces.append(tuple(map0[i] for i in p.vertices));oldface.append(p.material_index)
ng=n*4
phases=(.70,2.63,4.34,5.69)
extents=(.112,.092,.136,.075);widths=(.235,.203,.296,.185)
levels=(0.,.128,.278,.462,.676,.837)
rr=[]
def blend(t):return t*t*(3-2*t)
def edge(r,t):
 i=int(t)%n;f=t-int(t)
 return r[i].lerp(r[(i+1)%n],f)
def wrap(a):return math.atan2(math.sin(a),math.cos(a))
newindices=[]
for f in levels:
 # First two lower regions retain the earlier trunk's underlying measured
 # basal outline, plus wide seamlessly attached rootstock arches.
 generated=[]; c0=origin.lerp(center(top),f)
 for k in range(ng):
  pos0=edge(base,k/4);pos1=edge(top,k/4);core=pos0.lerp(pos1,f)
  stop=V((core.x-c0.x,core.y-c0.y,0)).normalized();th=math.atan2(stop.y,stop.x)
  flare=sum(length*math.exp(-.5*(wrap(th-d)/w)**2) for d,length,w in zip(phases,extents,widths))
  delta=flare*(1-blend(f))**2
  pos=V((core.x,core.y,cap+(z1-cap)*f))+stop*delta
  generated.append(len(Vnew));Vnew.append(pos);newindices.append(len(Vnew)-1)
 rr.append(generated)
# Correct original trunk exact upper polygon topology. All fine lower rings are
# welded; the coarse rim above stays exactly the previously proven trunk data.
for lo,hi in zip(rr,rr[1:]):
 for j in range(ng):faces.append((lo[j],lo[(j+1)%ng],hi[(j+1)%ng],hi[j]));oldface.append(0)
low=rr[-1]
for j in range(n):
 i=j*4;k=(j+1)%n
 faces.append((j,low[i],low[(i+1)%ng]));oldface.append(0)
 faces.append((j,low[(i+1)%ng],low[(i+2)%ng]));oldface.append(0)
 faces.append((j,low[(i+2)%ng],k));oldface.append(0)
 faces.append((k,low[(i+2)%ng],low[(i+3)%ng]));oldface.append(0)
 faces.append((k,low[(i+3)%ng],low[(i+4)%ng]));oldface.append(0)
faces.append(tuple(reversed(rr[0])));oldface.append(0)
old_groups={k.name:[(map0[v.index],p.weight) for v in oldmesh.vertices if v.index in map0 for p in v.groups if p.group==k.index] for k in old.vertex_groups}
def bv(o):
 m=o.data;m.calc_loop_triangles();return BVHTree.FromPolygons(forward(o),[tuple(q.vertices) for q in m.loop_triangles],all_triangles=True)
beforeC=bv(old);attached={o.name:bv(o) for o in others if o['parent_id']=='TRUNK'}
M=bpy.data.meshes.new('Integrated Yoshino mature rootstock surface')
M.from_pydata([inv@p for p in Vnew],[],faces);M.update()
bm=bmesh.new();bm.from_mesh(M)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(M);bm.free()
for mat in oldmesh.materials:M.materials.append(mat)
old.data=M
for p in M.polygons:p.use_smooth=True;p.material_index=oldface[p.index]
for k in list(old.vertex_groups):
 for i,w in old_groups[k.name]:k.add([i],w,'REPLACE')
 if k.name=='Rootstock bark surface':k.add(newindices,1.,'REPLACE')
assert max((a-b).length for a,b in zip(forward(old)[:len(actual)],source[join*n:]))<2.e-6
assert fingerprint(others)==lock
afterC=bv(old)
assert all(bool(beforeC.overlap(o))==bool(afterC.overlap(o)) for o in attached.values())
out.with_suffix('.json').write_text(json.dumps({'authored_integrated_buttress_lobes':len(phases),'above_ground_base_max_radial_extension_m':max(extents),
 'join_under_graft_plane_z_m':z1,'unchanged_above_join_original_vertex_count':len(actual),'other_woody_organs_unchanged_sha256':lock,'preserved_direct_trunk_join_count':len(attached),
 'adapted_visible_lower_trunk_manifold':True,'scope':'Separate late art candidate, earlier verified world and crown unchanged; no new dynamic root growth certification.'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
