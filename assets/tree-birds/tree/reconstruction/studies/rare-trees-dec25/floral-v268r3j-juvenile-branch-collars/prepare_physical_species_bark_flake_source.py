"""Add true thin native shell flakes attached to actual subdivided cambial
surface. R. arboreum small irregular papery/corky flake relief; C. japonica
sparse very shallow age marks on otherwise smooth gray bark. Source only."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'physical_bark_flakes.py'
f.write_text('''"""Actual closed-cambium Catmull-Clark surface-attached shell flakes.
Flora of China: R. arboreum thin small irregular exfoliating bark flakes.
International Camellia Register: older branches can flake, leaving a smooth
surface; deliberately sparse and much shallower than Rhodo.
No colored painted bands, loose giant strips, or unanchored bark plates.
"""
import math,random,collections
from plant_graph import add,sub,mul,dot,cross,norm,unit,smooth,reach_frame
def avg(vs):return tuple(sum(v[i] for v in vs)/len(vs) for i in range(3))
def mix(a,b,c,w):return tuple(a[i]*w[0]+b[i]*w[1]+c[i]*w[2]for i in range(3))
class FlakePlan:
 def __init__(self,skin,rho):
  self.skin=skin;self.rho=rho;self.faces=skin.faces;self.edgefaces=collections.defaultdict(list);self.vertexfaces=collections.defaultdict(list);self.vertexedges=collections.defaultdict(set)
  for i,f in enumerate(self.faces):
   for q in f:self.vertexfaces[q].append(i)
   for x,y in zip(f,f[1:]+f[:1]):
    k=tuple(sorted((x,y)));self.edgefaces[k].append(i);self.vertexedges[x].add(y);self.vertexedges[y].add(x)
  rng=random.Random(skin.cfg['seed']+17490);choices=[];self.flakes=[];self.shell_faces=[]
  adult=skin.positions(720)
  for i,face in enumerate(self.faces):
   ax=skin.face_axis[i];a=skin.axes[ax]
   if len(face)!=4 or a.kind=='root' or a.order>1 or any(skin.descriptors[q][0]!=ax for q in face):continue
   q=[adult[j]for j in face];center=avg(q);area=norm(cross(sub(q[1],q[0]),sub(q[3],q[0])))
   if center[2]<.22 or center[2]>(3.1 if rho else 1.65) or area<(.00015 if rho else .00024):continue
   # No flakes on collar faces or on thin, very recent twigs. Rhodo mature
   # trunk and a few older scaffold segments carry more irregular patches.
   if ax and (a.radii[0]<.024 or min(skin.plans[ax]['us'][skin.descriptors[v][1]]for v in face)<.22):continue
   choices.append((i,area))
  rng.shuffle(choices);limit=240 if rho else 48
  self.faceadj=set();self.required_vertices=set()
  for fi,area in choices:
   if len(self.flakes)>=limit:break
   face=self.faces[fi];corner=rng.randrange(4);v=face[corner]
   # Subdivision face triangle: smoothed corner, first edge point, face center.
   e=tuple(sorted((v,face[(corner+1)%4])))
   allf=set(self.vertexfaces[v])|set(self.edgefaces[e])|{fi}
   self.faceadj|=allf;self.required_vertices|={q for j in allf for q in self.faces[j]}
   self.required_vertices|=self.vertexedges[v]
   self.flakes.append(dict(face=fi,corner=corner,vertex=v,edge=e,axis=skin.face_axis[fi],age=reach_frame(skin.axes[skin.face_axis[fi]],skin.plans[skin.face_axis[fi]]['us'][skin.descriptors[v][1]]),seed=rng.random(),base_size_m=rng.uniform(.005,.014) if rho else rng.uniform(.003,.007),shape_angles=tuple(2*math.pi*k/7+rng.uniform(-.15,.15)for k in range(7)),shape_radius=tuple(rng.uniform(.72,1.12)for _ in range(7))))
  # Calibrate each physical flake so its entire perimeter stays strictly
  # inside the selected actual subdivision triangle. No face crossing.
  new=[];fp=self.face_points(adult)
  for row in self.flakes:
   P=self.triangle(adult,fp,row);center=mix(*P,(.34,.33,.33));u=unit(sub(P[1],P[0]));n=unit(cross(sub(P[1],P[0]),sub(P[2],P[0])));v=unit(cross(n,u))
   def bary(q):
    x=sub(P[1],P[0]);y=sub(P[2],P[0]);z=sub(q,P[0]);d=dot(x,x)*dot(y,y)-dot(x,y)**2
    if d<1e-16:return None
    b=(dot(z,x)*dot(y,y)-dot(z,y)*dot(x,y))/d;c=(dot(z,y)*dot(x,x)-dot(z,x)*dot(x,y))/d
    return (1-b-c,b,c)
   size=row['base_size_m'];weights=[]
   for attempt in range(5):
    weights=[bary(add(center,add(mul(u,size*r*math.cos(t)),mul(v,size*r*.58*math.sin(t)))))for t,r in zip(row['shape_angles'],row['shape_radius'])]
    if all(w is not None and min(w)>.075 for w in weights):break
    size*=.70
   else:continue
   if size<(.0025 if rho else .0016):continue
   row['weights']=tuple(weights);row['actual_half_size_m']=size;new.append(row)
  self.flakes=new
  # Closed 14-vertex, 9-face thin irregular bark shells: bottom adheres
  # to bark, visible top plate has small local curled free edge.
  for k,row in enumerate(self.flakes):
   off=k*14;self.shell_faces.extend((tuple(off+i for i in reversed(range(7))),tuple(off+7+i for i in range(7))))
   self.shell_faces.extend((off+j,off+(j+1)%7,off+7+(j+1)%7,off+7+j)for j in range(7))
 def face_points(self,pts):return {i:avg([pts[q]for q in self.faces[i]])for i in self.faceadj}
 def triangle(self,pts,fp,row):
  v=row['vertex'];edge=row['edge'];fs=self.vertexfaces[v];neighbors=sorted(self.vertexedges[v]);n=len(neighbors)
  F=avg([fp[i]for i in fs]);R=avg([avg([pts[v],pts[q]])for q in neighbors])
  vp=mul(add(add(F,mul(R,2)),mul(pts[v],n-3)),1/n)
  ep=avg([pts[q]for q in edge]+[fp[i]for i in self.edgefaces[edge]])
  return vp,ep,fp[row['face']]
 def positions(self,pts,date):
  fp=self.face_points(pts);out=[];receipts=[]
  for row in self.flakes:
   P=self.triangle(pts,fp,row);n=unit(cross(sub(P[1],P[0]),sub(P[2],P[0])));center=mix(*P,(.34,.33,.33))
   # Local cambial age decides physical plate emergence. No flakes on
   # juvenile green bark; mature plates lift unevenly and continuously.
   begin=max(230 if self.rho else 305,row['age']+(115 if self.rho else 160))+round(row['seed']*50)
   age=smooth((date-begin)/(95 if self.rho else 120))
   size=max(.0001,age)
   bottom=[];top=[]
   for j,w in enumerate(row['weights']):
    actual=mix(*P,w);q=add(center,mul(sub(actual,center),size))
    b=add(q,mul(n,-.00022*age if self.rho else -.00012*age))
    height=(.00022+.00083*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3) if self.rho else (.00008+.00016*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3)
    top.append(add(q,mul(n,height*age)));bottom.append(b)
   out.extend(bottom+top)
   receipts.append(dict(axis=row['axis'],face=row['face'],age=age,actual_half_size_m=row['actual_half_size_m'],max_relief_m=max(norm(sub(x,y))for x,y in zip(bottom,top))))
  return out,receipts
''')
f=a.output/'native_anatomy.py';s=f.read_text()
# Insert separate source shell mesh and matching shape-key positions without
# recomputing any native core dates or changing the original shape topology.
old="def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage):"
new="def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage,flake_material_index=None):"
assert s.count(old)==1;s=s.replace(old,new)
old=" frames=shape_frames();first=skin.positions(frames[0]);mesh=bpy.data.meshes.new"
new=""" frames=shape_frames();first=skin.positions(frames[0]);flake=None;plan=None
 if flake_material_index is not None:
  from physical_bark_flakes import FlakePlan
  plan=FlakePlan(skin,skin.rho);p,_=plan.positions(first,frames[0])
  fm=bpy.data.meshes.new('Actual thin attached mature bark shell plates');fm.from_pydata(p,[],plan.shell_faces);fm.update()
  fm.materials.append(materials[flake_material_index]);fm.polygons.foreach_set('use_smooth',[False]*len(fm.polygons))
  flake=obj('Real small species bark flakes | attached cambial shell',fm,collection)
  flake['actual_species_flake_count']=len(plan.flakes);flake['physical_juvenile_mature_shell']=True
  flake.shape_key_add(name='Basis | no juvenile exfoliation',from_mix=False)
 mesh=bpy.data.meshes.new"""
assert s.count(old)==1;s=s.replace(old,new)
old="  b.data.foreach_set('co',array('f',(x for v in pts for x in v)))"
new="""  b.data.foreach_set('co',array('f',(x for v in pts for x in v)))
  if flake is not None:
   q,_=plan.positions(pts,f);fb=flake.shape_key_add(name='Actual bark shell growth frame %04d'%f,from_mix=False)
   fb.data.foreach_set('co',array('f',(x for v in q for x in v)))
   fb.value=0.;fb.keyframe_insert(data_path='value',frame=frames[i-1]);fb.value=1.;fb.keyframe_insert(data_path='value',frame=f)
   if i+1<len(frames):fb.value=0.;fb.keyframe_insert(data_path='value',frame=frames[i+1])
   fb.value=0. if i+1<len(frames) else 1."""
assert s.count(old)==1;s=s.replace(old,new)
old=" # One genuine welded surface, softened across the actual stitched branch"
new=""" if flake is not None:
  for fc in flake.data.shape_keys.animation_data.action.fcurves:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  # Hide completely until local plate emergence. Shape size is zero before
  # that; after emergence all shell vertices follow actual host subdivision.
  flake.hide_render=True;flake.keyframe_insert(data_path='hide_render',frame=1)
  start=232 if skin.rho else 307;flake.keyframe_insert(data_path='hide_render',frame=start-1)
  flake.hide_render=False;flake.keyframe_insert(data_path='hide_render',frame=start)
  flake.keyframe_insert(data_path='hide_render',frame=720)
  stage('physical_species_bark_shells_ready',actual_flakes=len(plan.flakes),actual_mesh_vertices=len(flake.data.vertices))
 # One genuine welded surface, softened across the actual stitched branch"""
assert s.count(old)==1;s=s.replace(old,new)
f.write_text(s)
f=a.output/'author.py';s=f.read_text()
old='stage("materials_ready",materials=len(materials))'
new='''material("actual_species_bark_flake","735b47" if rho else "8b8172",.86 if rho else .72,.22,noise=(45,"544336" if rho else "71695e","917963" if rho else "a29583"),bump=(115,.25,.00028 if rho else .00012),metric_colour=True)
stage("materials_ready",materials=len(materials))'''
assert s.count(old)==1;s=s.replace(old,new)
old="core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage)"
new="core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage,M['actual_species_bark_flake'])"
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('"graph_text_codec.py"))','"graph_text_codec.py","physical_bark_flakes.py"))').replace('"graph_text_codec.py","author.py")','"graph_text_codec.py","physical_bark_flakes.py","author.py")')
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' actual species bark shell flakes, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s)
f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={f.name:sha(f)for f in sorted(a.output.glob('*.py'))},scope='Physical source actual tiny age-local species bark shell plates attached to calculated Catmull-Clark surface; source physical gate and native reopen/visual review pending.'),indent=2,sort_keys=True)+'\n')
