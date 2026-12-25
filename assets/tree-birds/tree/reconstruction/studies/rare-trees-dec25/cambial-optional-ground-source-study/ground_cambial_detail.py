"""Optional separate near-ground anatomy refinement; no native work on import.

Keeps the original deterministic meadow site generator and far-blade geometry.
New close blades are curved folded metre-scale ribbons, each seated at original
ground. Actual parent/root age envelopes choose gentle root-contact shrinkage.
This is not automatically part of the already sealed Cambial Crown sources.
"""
from math import sin,cos,pi,tau,sqrt,hypot
from random import Random
from cambial_geometry import land_z,scalar

def project_segment(x,y,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];v=dx*dx+dy*dy
 t=max(0.,min(1.,((x-a[0])*dx+(y-a[1])*dy)/v if v>1e-12 else 0.))
 return hypot(x-a[0]-t*dx,y-a[1]-t*dy),t
def rooted_contacts(plant):
 # Five actual authored wood age states; no made-up root growth counter.
 result=[]
 for age in (.26,.43,.60,.78,1.):
  cc,rr=plant.centres(age);roots=[]
  for b in plant.axes:
   if b.order!=-1:continue
   for j in range(b.rings-1):
    roots.append((cc[b.id][j],cc[b.id][j+1],rr[b.id][j],rr[b.id][j+1]))
  result.append((age,cc[0][0],rr[0][0],roots))
 return result
def contact_age(x,y,states):
 if x*x+y*y>3.2**2:return 2.
 ground=land_z(x,y)
 for age,base,rad,segments in states:
  if hypot(x-base[0],y-base[1])<rad*.93:return min(.90,max(.18,age-.06))
  for a,b,ra,rb in segments:
   d,t=project_segment(x,y,a,b);r=scalar(ra,rb,t);z=scalar(a[2],b[2],t)
   if r>.001 and d<r*.72 and z+r*.71>ground+.009:return min(.90,max(.18,age-.045))
 return 2.
def curved_ribbon(x,y,z,az,h,d,s,extra):
 # Seven axial stations, a gently open central fold, tapered true tip. There is
 # no large flat triangle at the foot or cardboard spike under root close-up.
 width=s*extra.uniform(.77,1.19);height=h*extra.uniform(.91,1.09)
 direction=az+extra.uniform(-.20,.20);dx=cos(direction);dy=sin(direction)
 roll=extra.uniform(-.44,.44);twist=extra.uniform(-.52,.52);fold=extra.uniform(.10,.27)
 droop=extra.uniform(.035,.22); V=[];F=[]
 times=(0.,.16,.32,.49,.65,.80,.93)
 for j,t in enumerate(times):
  reach=d*(t**1.55);zz=z+height*(t+.05*sin(pi*t)-droop*t**3)
  xx=x+dx*reach;yy=y+dy*reach
  ph=az+twist*t;gx=-sin(ph);gy=cos(ph)
  w=width*(.76+.23*sin(pi*t))*(1-t)**.64
  q=w*roll*sin(pi*t);ridge=w*fold*sin(pi*(.16+.84*t))
  V.extend(((xx-gx*w,yy-gy*w,zz-q-ridge),(xx,yy,zz),(xx+gx*w,yy+gy*w,zz+q-ridge)))
  if j:
   o=3*j;F.extend(((o-3,o,o+1,o-2),(o-2,o+1,o+2,o-1)))
 q=len(V);V.append((x+dx*d,y+dy*d,z+height*(1.-droop)))
 F.extend(((q-3,q,q-2),(q-2,q,q-1)))
 return V,F
def grass_arrays(spec,plant):
 rng=Random(spec["seed"]+555);states=rooted_contacts(plant);V=[];F=[];C=[];smooth=[];orig=[];fade=[];near_count=0;far_count=0
 for j in range(6300):
  small=j<1400;rg=2.65 if small else 13.;x,y=rng.uniform(-rg,rg),rng.uniform(-rg,rg);rr=x*x+y*y
  prob=.71+.17*sin(2.2*x+1.43*y)+.11*sin(.91*x-2.73*y)
  if rr<.025 or rng.random()>prob*(.82 if not small else .92):continue
  for l in range(3):
   # These draws exactly match old yard() even for the new near blades. Extra
   # close-only variation uses a different RNG, keeping all later far sites identical.
   xx=x+rng.uniform(-.024,.025);yy=y+rng.uniform(-.024,.025);zz=land_z(xx,yy);az=rng.uniform(0,tau)
   h=rng.uniform(.025,.087);d=rng.uniform(.011,.052);s=rng.uniform(.0018,.0065);near=xx*xx+yy*yy<2.4**2
   if near:
    v,f=curved_ribbon(xx,yy,zz,az,h,d,s,Random(spec["seed"]+802119+j*17+l));age=contact_age(xx,yy,states);near_count+=1
   else:
    dx,dy=cos(az),sin(az);gx,gy=-dy*s,dx*s
    v=[(xx+gx,yy+gy,zz),(xx-gx,yy-gy,zz),(xx-gx*.5+dx*d*.32,yy-gy*.5+dy*d*.32,zz+h*.62),
       (xx+gx*.5+dx*d*.32,yy+gy*.5+dy*d*.32,zz+h*.62),(xx+dx*d,yy+dy*d,zz+h)]
    f=[(0,1,2,3),(2,4,3)];age=2.;far_count+=1
   o=len(V);V.extend(v);F.extend(tuple(o+i for i in q) for q in f);C.extend([j%5]*len(f));smooth.extend([near]*len(f))
   orig.extend([(xx,yy,zz)]*len(v));fade.extend([age]*len(v))
 if len(V)>220000 or len(F)>150000:raise RuntimeError("bounded close meadow source exceeded")
 return V,F,C,smooth,orig,fade,{"near_curved_blades":near_count,"unchanged_far_blades":far_count,"vertices":len(V),"faces":len(F),"root_contact_affected_vertices":sum(x<1. for x in fade)}
def add_cambial_grass(sc,w,spec,plant,mesh,material):
 # This function is called only by a future separate author revision; importing the
 # pure source and running grass_arrays() requires no Blender.
 import numpy as np
 import bpy
 from botanical_nodes import G,AGE
 V,F,C,smooth,orig,fade,witness=grass_arrays(spec,plant)
 cols=[(92,117,63),(119,132,73),(134,137,87),(147,139,91),(104,124,66)]
 if spec["kind"]=="ginkgo":cols=[(100,121,65),(122,136,74),(139,144,90),(152,145,93),(98,120,62)]
 mts=[material("Meadow | natural curved blade "+str(j),c,.79)[0] for j,c in enumerate(cols)]
 o=mesh(w,"Close meadow | rooted curved ribbons and original distance blades",V,F,mts,C)
 for poly,use_smooth in zip(o.data.polygons,smooth):poly.use_smooth=use_smooth
 v=o.data.attributes.new(name="blade_origin",type="FLOAT_VECTOR",domain="POINT");v.data.foreach_set("vector",np.asarray(orig,dtype=np.float32).reshape(-1))
 v=o.data.attributes.new(name="root_contact_age",type="FLOAT",domain="POINT");v.data.foreach_set("value",np.asarray(fade,dtype=np.float32))
 g=G("Meadow gives way to actual cambial growth | rooted wind",True);age=g.a.outputs[AGE];birth=g.attr("root_contact_age","FLOAT")
 root=g.attr("blade_origin","FLOAT_VECTOR");delta=g.V("SUBTRACT",g.pos(),root)
 scale=g.invert(g.smooth(age,g.minus(birth,.09),g.plus(birth,.09)))
 px,py,pz=g.split(root);h=g.M("MAXIMUM",0.,g.split(delta)[2]);bend=g.times(g.times(.15,h),g.unit(g.divide(h,.08)))
 theta=g.plus(g.times(g.tm(),2.57),g.plus(g.times(px,1.8),g.times(py,1.27)))
 wave=g.c(g.times(g.times(bend,scale),g.sin(theta)),g.times(g.times(g.times(bend,.51),scale),g.sin(g.plus(theta,.94))),0.)
 q=g.node("GeometryNodeSetPosition","Curved living grass remains fixed at its rooted base")
 g.set(q.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(q.inputs["Position"],g.V("ADD",g.V("ADD",root,g.V("SCALE",delta,scale)),wave));g.finish(o,sc,q.outputs["Geometry"])
 for k,v in witness.items():o[k]=v
 return o,witness
