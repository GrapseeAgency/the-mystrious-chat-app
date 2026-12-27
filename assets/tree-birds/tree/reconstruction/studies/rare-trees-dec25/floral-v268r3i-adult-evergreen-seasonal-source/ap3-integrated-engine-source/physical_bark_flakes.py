"""Actual closed-cambium Catmull-Clark surface-attached shell flakes.
Flora of China: R. arboreum thin small irregular exfoliating bark flakes.
International Camellia Register: older branches can flake, leaving a smooth
surface; deliberately sparse and much shallower than Rhodo.
No colored painted bands, loose giant strips, or unanchored bark plates.
"""
import math,random,collections
from plant_graph import add,sub,mul,dot,cross,norm,unit,smooth,reach_frame
def avg(vs):return tuple(sum(v[i] for v in vs)/len(vs) for i in range(3))
def mix(a,b,c,w):return tuple(a[i]*w[0]+b[i]*w[1]+c[i]*w[2]for i in range(3))
def ray(t,o,d):
 p=t[0];e1=sub(t[1],p);e2=sub(t[2],p);h=cross(d,e2);den=dot(e1,h)
 if abs(den)<1e-14:return None
 ss=sub(o,p);u=dot(ss,h)/den;x=cross(ss,e1);v=dot(d,x)/den;tt=dot(e2,x)/den
 return tt if u>=-1e-8 and v>=-1e-8 and u+v<=1+1e-8 else None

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
   # Actual alternate quad triangulation has a finite surface uncertainty.
   # Keep only naturally near-planar substrate where a thin physical shell
   # can sit on both possible diagonals without inflated thickness.
   row['weights']=tuple(weights);row['actual_half_size_m']=size
   bounds=[self.bracket(adult,fp,row,mix(*P,w),n)for w in weights]
   if any(x is None or x[1]-x[0]>(.00045 if rho else .00013)for x in bounds):continue
   new.append(row)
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
 def bracket(self,pts,fp,row,q,n):
  P=self.triangle(pts,fp,row);face=self.faces[row['face']];v=row['vertex'];e=tuple(sorted((v,face[(row['corner']-1)%4])))
  prev=avg([pts[i]for i in e]+[fp[i]for i in self.edgefaces[e]])
  triangles=((P[0],P[1],P[2]),(P[0],P[2],prev),(P[0],P[1],prev),(P[1],P[2],prev))
  vals=[]
  for ts in (triangles[:2],triangles[2:]):
   hits=[v for t in ts if (v:=ray(t,q,n)) is not None]
   if not hits:return None
   vals.append(min(hits,key=abs))
  return min(vals),max(vals)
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
    bounds=self.bracket(pts,fp,row,q,n)
    # Juvenile collapsed shells lie strictly inside the bark. Once mature,
    # independently account for both exact possible face diagonals. No
    # floating or buried mature top even at small curved bark patches.
    lo,hi=bounds if bounds else (0.,0.)
    burial=.00022 if self.rho else .00012
    b=add(q,mul(n,lo-burial))
    height=(.00022+.00083*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3) if self.rho else (.00008+.00016*(.5+.5*math.sin(j*1.13+row['seed']*6.3))**3)
    top.append(add(q,mul(n,hi+height*age-burial*(1-smooth(age/.15)))));bottom.append(b)
   out.extend(bottom+top)
   receipts.append(dict(axis=row['axis'],face=row['face'],age=age,actual_half_size_m=row['actual_half_size_m'],max_relief_m=max(norm(sub(x,y))for x,y in zip(bottom,top))))
  return out,receipts
