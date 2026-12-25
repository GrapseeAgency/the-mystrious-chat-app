#!/usr/bin/env python3
"""Rare Trees | safely author one self-contained Blender 4.3 editable, no render and no overwrite."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
SELF=Path(__file__).resolve().parent
if str(SELF) not in sys.path:sys.path.insert(0,str(SELF))
import bpy
import numpy as np
from mathutils import Vector
from botanical_geometry import lamina,clamp,sm,add,mul,norm,cross
from cambial_v51_cache import CachedCambialPlant as Plant
from botanical_presets import SPEC,AGE_KEYS,YEAR_KEYS,STAGE_CAMERA,STAGES
from botanical_nodes import AGE,YEAR,prop_driver,woodwind,organ
SOURCE_NAMES=("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","cambial_v51_cache.py","author_rare_tree.py")
KEYAGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.)
def need(x,m):
 if not x:raise RuntimeError(m)
def digest(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def srgb(k):
 def f(x):
  a=x/255
  return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
 return (*map(f,k),1.)
def coll(sc,n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
def material(n,c,rough=.6):
 m=bpy.data.materials.new(n);m.diffuse_color=srgb(c);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=m.diffuse_color;p.inputs["Roughness"].default_value=rough
 return m,m.node_tree,p
def mesh(where,n,v,f,m=(),slots=None,smooth=False):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 for mat in m:d.materials.append(mat)
 if slots is not None:d.polygons.foreach_set("material_index",np.asarray(slots,dtype=np.int32))
 if smooth:
  for q in d.polygons:q.use_smooth=True
 o=bpy.data.objects.new(n,d);where.objects.link(o);return o
def noise(nt,fac,detail=3.,rough=.65):
 n=nt.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=fac;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough
 return n
def ramp(nt,steps):
 n=nt.nodes.new("ShaderNodeValToRGB");c=n.color_ramp
 for i,(d,rgb) in enumerate(steps):
  e=c.elements[i] if i<2 else c.elements.new(d);e.position=d;e.color=srgb(rgb)
 return n
def wooded(spec,i,sc):
 cols=spec["woods"][i];m,nt,p=material(f"Historical wood {i} | {spec['taxon']}",cols[1],.82)
 t=nt.nodes.new("ShaderNodeTexCoord");n=noise(nt,5.8+1.8*i,4.)
 vec=nt.nodes.new("ShaderNodeVectorMath");vec.operation="MULTIPLY"
 vec.inputs[1].default_value=(9.7 if i==0 else 12.5,10.6,.80 if i==0 else 1.8)
 nt.links.new(t.outputs["Object"],vec.inputs[0]);nt.links.new(vec.outputs["Vector"],n.inputs["Vector"])
 r=ramp(nt,[(.18,cols[0]),(.78,cols[2]),(.49,cols[1])]);nt.links.new(n.outputs["Fac"],r.inputs[0]);nt.links.new(r.outputs["Color"],p.inputs["Base Color"])
 fine=noise(nt,25.,3.);nt.links.new(t.outputs["Object"],fine.inputs["Vector"])
 b0=nt.nodes.new("ShaderNodeBump");b0.inputs["Strength"].default_value=.23;b0.inputs["Distance"].default_value=.015 if i==0 else .006
 nt.links.new(n.outputs["Fac"],b0.inputs["Height"])
 b1=nt.nodes.new("ShaderNodeBump");b1.inputs["Strength"].default_value=.23;b1.inputs["Distance"].default_value=.0043
 nt.links.new(fine.outputs["Fac"],b1.inputs["Height"]);nt.links.new(b0.outputs["Normal"],b1.inputs["Normal"]);nt.links.new(b1.outputs["Normal"],p.inputs["Normal"])
 # Actual rough fissure scale supplements the structural surface. Closed fine grooves
 # are resolved physically at zoom, with softer bark on the living young stem.
 fur=nt.nodes.new("ShaderNodeTexVoronoi");fur.feature="DISTANCE_TO_EDGE";fur.voronoi_dimensions="3D"
 mapping=nt.nodes.new("ShaderNodeVectorMath");mapping.operation="MULTIPLY"
 gk=spec["kind"]=="ginkgo";mapping.inputs[1].default_value=(8.3,8.3,1.05) if gk else (11.4,11.4,.86)
 nt.links.new(t.outputs["Object"],mapping.inputs[0]);nt.links.new(mapping.outputs["Vector"],fur.inputs["Vector"])
 fur.inputs["Scale"].default_value=1.
 f=nt.nodes.new("ShaderNodeMapRange");f.clamp=True;f.interpolation_type="SMOOTHERSTEP"
 f.inputs["From Min"].default_value=.022;f.inputs["From Max"].default_value=.15 if gk else .105
 nt.links.new(fur.outputs["Distance"],f.inputs["Value"])
 age=fn_value(nt,sc,AGE,"max(0,min(1,(v-.12)/.52))")
 inv=nt.nodes.new("ShaderNodeMath");inv.operation="SUBTRACT";inv.inputs[0].default_value=1.;nt.links.new(f.outputs[0],inv.inputs[1])
 mixage=nt.nodes.new("ShaderNodeMath");mixage.operation="MULTIPLY";nt.links.new(age.outputs[0],mixage.inputs[0]);nt.links.new(inv.outputs[0],mixage.inputs[1])
 dye=nt.nodes.new("ShaderNodeMixRGB");nt.links.new(mixage.outputs[0],dye.inputs[0]);nt.links.new(r.outputs["Color"],dye.inputs[1])
 dye.inputs[2].default_value=srgb(tuple(round(x*.74) for x in cols[0]));nt.links.new(dye.outputs[0],p.inputs["Base Color"])
 ridge=nt.nodes.new("ShaderNodeBump");ridge.inputs["Distance"].default_value=(.011 if i==0 else .0038)
 nt.links.new(age.outputs[0],ridge.inputs["Strength"]);nt.links.new(f.outputs[0],ridge.inputs["Height"])
 nt.links.new(b0.outputs["Normal"],ridge.inputs["Normal"]);nt.links.new(ridge.outputs["Normal"],b1.inputs["Normal"])
 return m
def fn_value(nt,scene,key,f):
 n=nt.nodes.new("ShaderNodeValue");prop_driver(n.outputs[0],"default_value",scene,key,f);return n
def palette(spec,s,i,role,mood="leaf"):
 a=spec["leaf_green"][i];f=spec["leaf_fall"][i];young=spec["leaf_tip"];kind=spec["kind"]
 if role==1:a=(107,126,58) if kind=="ginkgo" else (109,98,56);f=(159,125,43)
 if role==2:
  a=tuple(round(x*.83+y*.17) for x,y in zip(a,(162,179,91)));f=tuple(round(x*.79+y*.21) for x,y in zip(f,(230,177,70)))
 if mood=="litter":
  f=tuple(round(x*.78+y*.22) for x,y in zip(f,(131,93,39)));a=f;young=f
 m,nt,p=material(f"{mood} | {kind} pigment {i}-{role}",a,.49 if kind=="ginkgo" else .42)
 phy=nt.nodes.new("ShaderNodeMixRGB");fl=nt.nodes.new("ShaderNodeMixRGB");nr=nt.nodes.new("ShaderNodeMapRange")
 phy.inputs[1].default_value=srgb(young);phy.inputs[2].default_value=srgb(a)
 key=fn_value(nt,s,YEAR,"v-floor(v)")
 nt.links.new(key.outputs[0],nr.inputs["Value"]);nr.inputs["From Min"].default_value=spec["flush"];nr.inputs["From Max"].default_value=.45
 nr.clamp=True;nr.interpolation_type="SMOOTHERSTEP";nt.links.new(nr.outputs[0],phy.inputs[0])
 nr0=nt.nodes.new("ShaderNodeMapRange");nr0.clamp=True;nr0.interpolation_type="SMOOTHERSTEP"
 tint=0.013*i if kind=="sweetgum" else .004*i
 nr0.inputs["From Min"].default_value=spec["autumn_start"]+tint;nr0.inputs["From Max"].default_value=spec["autumn_start"]+spec["colour_span"]+tint
 nt.links.new(key.outputs[0],nr0.inputs["Value"]);nt.links.new(nr0.outputs[0],fl.inputs[0]);nt.links.new(phy.outputs[0],fl.inputs[1]);fl.inputs[2].default_value=srgb(f)
 n=noise(nt,81.,2.1);m0=nt.nodes.new("ShaderNodeMixRGB");m0.blend_type="MULTIPLY";m0.inputs[0].default_value=.10 if kind=="ginkgo" and mood=="leaf" and role==0 else .19
 nt.links.new(fl.outputs["Color"],m0.inputs[1]);nt.links.new(n.outputs["Fac"],m0.inputs[2]);nt.links.new(m0.outputs["Color"],p.inputs["Base Color"])
 if role==0:m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=.025 if kind=="ginkgo" else .059
 if kind=="ginkgo" and mood=="leaf" and role==0:
  # Thin foliage transmits light from its actual back face; no emission or camera-facing tint.
  translucent=nt.nodes.new("ShaderNodeBsdfTranslucent");nt.links.new(m0.outputs["Color"],translucent.inputs["Color"])
  two=nt.nodes.new("ShaderNodeMixShader");two.inputs[0].default_value=.29
  nt.links.new(p.outputs["BSDF"],two.inputs[1]);nt.links.new(translucent.outputs[0],two.inputs[2])
  nt.links.new(two.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
 return m
def growth(sc,p,where):
 vs=np.asarray(p.wood(0.),dtype=np.float32)
 w=mesh(where,"Original seed topology | anatomical rings and rooted flares",vs.tolist(),p.faces,[wooded(p.c,i,sc) for i in range(len(p.c["woods"]))],p.face_role,True)
 w.shape_key_add(name="Basis | living nursery stem")
 for i,b in enumerate(KEYAGES[1:],1):
  a=KEYAGES[i-1];n=KEYAGES[i+1] if i+1<len(KEYAGES) else 1.
  q=w.shape_key_add(name=f"Age {i:02d} | {b:.3f} structural envelope");shape=np.asarray(p.wood(b),dtype=np.float32)
  q.data.foreach_set("co",shape.reshape(-1))
  f=f"max(0,min(1,(v-{a:.7f})/{b-a:.7f}"+(f",({n:.7f}-v)/{n-b:.7f}" if n>b else "")+"))"
  prop_driver(q,"value",sc,AGE,f)
 w["Lineage"]="Every axis retains its parent station through living wood, fall, winter and return."
 w["Root grade"]=0.0;woodwind(w,sc,p.c)
 return w
class Geom:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def tube(self,aa,bb,ra,rb,count,role):
  d=norm(tuple(y-x for x,y in zip(aa,bb)));u=norm(cross(d,(0,0,1) if abs(d[2])<.85 else (0,1,0)));w=norm(cross(d,u));i=len(self.v)
  for p,r in ((aa,ra),(bb,rb)):
   for j in range(count):
    t=tau*j/count;self.v.append(add(p,add(mul(u,r*cos(t)),mul(w,r*sin(t)))))
  for j in range(count):
   k=(j+1)%count;self.f.append((i+j,i+k,i+count+k,i+count+j));self.m.append(role)
  self.f.append(tuple(i+count+j for j in range(count)));self.m.append(role)
 def oval(self,p,rad,role,h=6,n=9):
  i=len(self.v)
  for a in range(h+1):
   t=pi*a/h
   for b in range(n):
    ang=tau*b/n;self.v.append((p[0]+rad[0]*sin(t)*cos(ang),p[1]+rad[1]*sin(t)*sin(ang),p[2]+rad[2]*cos(t)))
  for a in range(h):
   for j in range(n):
    k=(j+1)%n;self.f.append((i+a*n+j,i+a*n+k,i+(a+1)*n+k,i+(a+1)*n+j));self.m.append(role)
 def obj(self,w,name,m):
  o=mesh(w,name,self.v,self.f,m,self.m,True);o.location=(0,0,-180);return o
def donor_repro(where,k,kind):
 d=Geom()
 muted=[(107,108,57),(168,163,86),(123,102,62),(146,121,84)]
 if k=="capsule":muted=[(114,103,64),(123,87,56),(172,130,79),(67,50,35)]
 if k=="pollen":muted=[(117,108,61),(238,226,173),(214,195,119),(126,110,72)]
 if k=="bud":muted=[(128,111,66),(139,117,67),(181,143,87),(91,81,49)]
 mt=[material(k+" | native reproductive surface "+str(j),c,.73)[0] for j,c in enumerate(muted)]
 if k=="capsule":
  anchor=(0.,0.,-.058);d.tube((0,0,0),(.008,0,-.027),.00125,.00100,6,0);d.tube((.008,0,-.027),anchor,.001,.0009,6,0)
  d.oval(anchor,(.0135,.0135,.0135),1,9,16)
  for j in range(45):
   z=1-2*(j+.5)/45;x=sqrt(1-z*z);a=j*2.399963;a0=(x*cos(a),x*sin(a),z)
   b=add(anchor,mul(a0,.0123));outer=add(anchor,mul(a0,.0157));ox=norm(cross(a0,(0,0,1) if abs(z)<.90 else (0,1,0)))
   for side in (-1,1):
    rr=add(outer,mul(ox,side*.0018));tip=add(add(anchor,mul(a0,.0185)),mul(ox,side*.0024))
    d.tube(b,rr,.00135,.00095,5,1);d.tube(rr,tip,.00095,.00008,5,2)
   d.oval(add(outer,mul(a0,-.00035)),(.00094,.00094,.00094),3,3,5)
 elif k=="pollen":
  # Actual 1.9–2.2 cm drooping male strobilus; no appended artificial stalk.
  d.tube((0,0,0),(0,0,-.021),.00072,.00028,7,0)
  for i in range(66):
   u=i/65;q=-.0034-.0165*u;a=i*2.3999632297
   rr=.0015+.00075*sin(pi*u);x=cos(a)*rr;y=sin(a)*rr
   d.tube((0,0,q),(x,y,q-.00060),.00019,.00016,4,2)
   for sign in (-1.,1.):
    xx=x-sign*.00034*sin(a);yy=y+sign*.00034*cos(a)
    d.oval((xx,yy,q-.00086),(.00048,.00046,.00059),1,4,6)
 elif k=="raceme":
  gk=k=="pollen";ln=.045 if gk else .046;sign=-1 if gk else 1
  d.tube((0,0,0),(0,0,sign*ln),.00125,.00046,7,0)
  for j in range(10):
   q=sign*(.009+.0035*j);a=j*2.399963
   r=.0042*(1-j*.055);x=cos(a)*r;y=sin(a)*r
   d.tube((0,0,q),(x,y,q+sign*.0020),.0006,.00038,4,0)
   d.oval((x,y,q+sign*.003),(.0022,.0021,.00235 if gk else .00163),1 if j%3 else 2,4,6)
   if gk:d.oval((x+.0014*cos(a),y+.0014*sin(a),q+sign*.0011),(.0015,.0015,.0019),1,4,6)
 elif k=="pistil":
  d.tube((0,0,0),(0,0,-.037),.00086,.00062,6,0);d.oval((0,0,-.039),(.0056,.0056,.0056),0,6,10)
  for j in range(20):
   z=1-2*(j+.5)/20;s=sqrt(1-z*z);a=j*2.399963
   u=(s*cos(a),s*sin(a),z)
   d.tube(add((0,0,-.039),mul(u,.005)),add((0,0,-.039),mul(u,.0081)),.00034,.00017,4,2)
 elif k=="bud":
  z=.006 if kind=="ginkgo" else .010
  d.tube((0,0,0),(0,0,z*.82),.0023,.0012,7,1)
  for j in range(8):
   a=j*2.399963;zz=z*(.25+.67*j/8);x=cos(a)*.0018;y=sin(a)*.0018
   d.oval((x,y,zz),(.00137,.0014,z*.23),j%3,4,7)
  d.oval((0,0,z*.98),(.00100,.00106,z*.16),2,5,7)
 else:raise RuntimeError(k)
 return d.obj(where,k+" | manually modelled native detail",mt)
def land_z(x,y):
 return .008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
def row_object(where,n,rs,woodvs):
 coords=[woodvs[a["host"]] for a in rs];o=mesh(where,n,coords,[])
 def attr(k,t,row):
  x=o.data.attributes.new(name=k,type=t,domain="POINT")
  v=np.asarray(row,dtype=np.int32 if t=="INT" else np.float32)
  x.data.foreach_set("vector" if t=="FLOAT_VECTOR" else "value",v.reshape(-1))
 attr("original_host","INT",[a["host"] for a in rs]);attr("branch_id","INT",[a["branch"] for a in rs]);attr("stable_organ_id","INT",[a["index"] for a in rs])
 attr("spur_id","INT",[a["spur"] for a in rs]);attr("born_age","FLOAT",[a["age"] for a in rs]);attr("leaf_phase","FLOAT",[a["phase"] for a in rs])
 attr("leaf_scale","FLOAT",[a["scale"] for a in rs]);attr("rest_angles","FLOAT_VECTOR",[(a["tilt"],a["roll"],a["spin"]) for a in rs])
 lands=[]
 for a,(x,y,z) in zip(rs,coords):
  f=a["phase"];x=x+.87+.68*sin(17.2*f)+.25*z;y=y+.56*cos(16.3*f)
  lands.append((x,y,land_z(x,y)+.017+(.005 if a["variant"]%2 else .001)))
 attr("ground_seat","FLOAT_VECTOR",lands)
 return o
def material_ground(spec):
 base=spec["ground"];m,n,p=material("Layered dry soil and broken meadow haze",base,.94)
 col=[(round(base[0]*.68),round(base[1]*.71),round(base[2]*.71)),base,(144,147,99)]
 t=n.nodes.new("ShaderNodeTexCoord");q=noise(n,.73,4.);n.links.new(t.outputs["Object"],q.inputs["Vector"])
 dye=ramp(n,[(.21,col[0]),(.78,col[2]),(.52,col[1])]);n.links.new(q.outputs["Fac"],dye.inputs[0]);n.links.new(dye.outputs[0],p.inputs["Base Color"])
 qf=noise(n,58.,2.);n.links.new(t.outputs["Object"],qf.inputs["Vector"]);b=n.nodes.new("ShaderNodeBump");b.inputs["Strength"].default_value=.41;b.inputs["Distance"].default_value=.019;n.links.new(qf.outputs["Fac"],b.inputs["Height"]);n.links.new(b.outputs[0],p.inputs["Normal"])
 # Atmospheric perspective hides the far mathematical stage limit.
 cam=n.nodes.new("ShaderNodeCameraData");dist=n.nodes.new("ShaderNodeMapRange");dist.clamp=True
 dist.interpolation_type="SMOOTHERSTEP";dist.inputs["From Min"].default_value=14;dist.inputs["From Max"].default_value=160
 n.links.new(cam.outputs["View Distance"],dist.inputs["Value"])
 fog=n.nodes.new("ShaderNodeEmission");fog.inputs["Color"].default_value=srgb((183,195,166));fog.inputs["Strength"].default_value=.92
 end=next(x for x in n.nodes if x.bl_idname=="ShaderNodeOutputMaterial");blend=n.nodes.new("ShaderNodeMixShader")
 n.links.new(p.outputs[0],blend.inputs[1]);n.links.new(fog.outputs[0],blend.inputs[2]);n.links.new(dist.outputs[0],blend.inputs[0]);n.links.new(blend.outputs[0],end.inputs["Surface"])
 return m
def yard(sc,w,spec):
 u=[-220,-150,-98,-65,-43,-29,-19,-12,-9,-7,*np.linspace(-5.5,5.5,96),7,9,12,19,29,43,65,98,150,220];N=len(u)
 v=[(x,y,land_z(x,y)) for y in u for x in u];f=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x) for y in range(N-1) for x in range(N-1)]
 mesh(w,"Continuous textured near soil through far meadow",v,f,[material_ground(spec)],None,True)
 r=random.Random(spec["seed"]+555);ve=[];fa=[];mk=[];gk=spec["kind"]=="ginkgo"
 cols=[(92,117,63),(119,132,73),(134,137,87),(147,139,91),(104,124,66)]
 if gk:cols=[(100,121,65),(122,136,74),(139,144,90),(152,145,93),(98,120,62)]
 mts=[material("Young meadow blade "+str(j),c,.79)[0] for j,c in enumerate(cols)]
 for j in range(6300):
  small=j<1400;rg=2.65 if small else 13.
  x,y=r.uniform(-rg,rg),r.uniform(-rg,rg);rr=x*x+y*y
  prob=.71+.17*sin(2.2*x+1.43*y)+.11*sin(.91*x-2.73*y)
  if rr<.025 or r.random()>prob*(.82 if not small else .92):continue
  for l in range(3):
   xx=x+r.uniform(-.024,.025);yy=y+r.uniform(-.024,.025);zz=land_z(xx,yy);a=r.uniform(0,tau)
   h=r.uniform(.025,.087);d=r.uniform(.011,.052);s=r.uniform(.0018,.0065)
   dx,dy=cos(a),sin(a);gx,gy=-dy*s,dx*s;idx=len(ve)
   ve+=((xx+gx,yy+gy,zz),(xx-gx,yy-gy,zz),(xx-gx*.5+dx*d*.32,yy-gy*.5+dy*d*.32,zz+h*.62),
       (xx+gx*.5+dx*d*.32,yy+gy*.5+dy*d*.32,zz+h*.62),(xx+dx*d,yy+dy*d,zz+h))
   fa.extend(((idx,idx+1,idx+2,idx+3),(idx+2,idx+4,idx+3)));mk.extend((j%len(mts),)*2)
 mesh(w,"Creased grass and dry fine stems",ve,fa,mts,mk)
 world=bpy.data.worlds.new("Light from an open sky");sc.world=world;world.use_nodes=True;nt=world.node_tree;nt.nodes.clear()
 tex=nt.nodes.new("ShaderNodeTexCoord");q=nt.nodes.new("ShaderNodeSeparateXYZ");nt.links.new(tex.outputs["Normal"],q.inputs[0])
 z=nt.nodes.new("ShaderNodeMath");z.operation="ABSOLUTE";nt.links.new(q.outputs["Z"],z.inputs[0])
 r0=ramp(nt,[(0.,(219,220,201)),(.69,(96,163,220)),(.11,(190,211,220)),(.27,(139,182,215))]);nt.links.new(z.outputs[0],r0.inputs[0])
 background=nt.nodes.new("ShaderNodeBackground");background.inputs["Strength"].default_value=.85;nt.links.new(r0.outputs[0],background.inputs["Color"])
 ambient=nt.nodes.new("ShaderNodeBackground");ambient.inputs["Strength"].default_value=.79;ambient.inputs["Color"].default_value=srgb((198,223,249))
 lightpath=nt.nodes.new("ShaderNodeLightPath");mix=nt.nodes.new("ShaderNodeMixShader");nt.links.new(lightpath.outputs["Is Camera Ray"],mix.inputs[0]);nt.links.new(ambient.outputs[0],mix.inputs[1]);nt.links.new(background.outputs[0],mix.inputs[2])
 out=nt.nodes.new("ShaderNodeOutputWorld");nt.links.new(mix.outputs[0],out.inputs[0])
 d=bpy.data.lights.new("Late afternoon / lateral key","SUN");d.energy=2.58;d.angle=.18;d.color=(1.,.886,.755)
 o=bpy.data.objects.new(d.name,d);w.objects.link(o);o.rotation_euler=(.53,-.89,-.70 if gk else -.45)
def cameras(sc,w,p):
 data=bpy.data.cameras.new("Portrait | tracking one same rooted specimen");data.type="PERSP";data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=43.
 data.clip_start=.028;data.clip_end=420.;data.dof.use_dof=True
 ob=bpy.data.objects.new(data.name,data);w.objects.link(ob);sc.camera=ob
 front=Vector((.752,-.659,.0) if p.is_g else (.938,-.345,.0));front.normalize()
 right=Vector((-front.y,front.x,0.))
 for i,(f,a) in enumerate(STAGE_CAMERA):
  centers,radii=p.centres(a)
  # Same prior lens and viewpoint, now fit the complete actual connected wood.
  # Camera envelopes use an analytic conservative ring bound, not building 150–280k
  # extra woody points for each optics key. Native readback checks actual mesh projection.
  h=max(c[2]+r*1.6 for points,widths in zip(centers,radii) for c,r in zip(points,widths))
  lateral=max(abs(right.x*c[0]+right.y*c[1])+r*1.6 for points,widths in zip(centers,radii) for c,r in zip(points,widths))
  far=max(1.38,(h+.15)*43/24/.77,(lateral+.17)*43/(24*(384/682)*.43))
  aim=Vector((0.,0.,h*.485+.036))
  pos=front*far+Vector((0,0,max(.16,.29*h+.14)))
  ob.location=pos;ob.rotation_euler=(aim-pos).to_track_quat("-Z","Y").to_euler()
  data.dof.focus_distance=(aim-pos).length;data.dof.aperture_fstop=4.2+2.6*sm(.15,.80,a)
  ob.keyframe_insert("location",frame=f);ob.keyframe_insert("rotation_euler",frame=f)
  data.keyframe_insert("dof.focus_distance",frame=f);data.keyframe_insert("dof.aperture_fstop",frame=f)
 return ob,front,right
def detail_cam(sc,w,p,woodvs,rows,front,right):
 # Pick one specified original future leaf pocket from the actual authored stem/leaf stations.
 # Native close camera is independently editable, never automatically substituted for the whole profile.
 opts=[]
 for a in rows:
  z=woodvs[a["host"]];l=right.x*z[0]+right.y*z[1]
  if p.c["height"]*.42<z[2]<p.c["height"]*.71 and .30<l<3.0:
   opts.append((a["host"],z))
 need(len(opts)>12,"missing authored macro shoot")
 q0=max(opts,key=lambda o:front.x*o[1][0]+front.y*o[1][1])[1];q=Vector(q0)
 d=bpy.data.cameras.new("Detail | supported leaf and reproductive stations");d.lens=66.;d.sensor_fit="VERTICAL";d.sensor_height=24;d.dof.use_dof=True;d.dof.aperture_fstop=5.6
 ob=bpy.data.objects.new(d.name,d);w.objects.link(ob);ob.location=q+front*2.25+Vector((0.,0.,.075));ob.rotation_euler=(q-ob.location).to_track_quat("-Z","Y").to_euler();d.dof.focus_distance=(q-ob.location).length
 ob["World host seat"]=list(q)
def cambial_cameras(sc,w,p,front,right,woodvs):
 # Two separately editable real adult review viewpoints; portrait remains default.
 root_cam=bpy.data.cameras.new("Anatomy | embedded individual root buttresses");root_cam.lens=44.;root_cam.sensor_fit="VERTICAL";root_cam.sensor_height=24.;root_cam.clip_start=.015;root_cam.clip_end=70.
 root_cam.dof.use_dof=False;ob=bpy.data.objects.new(root_cam.name,root_cam);w.objects.link(ob)
 target=Vector((0.,0.,.33));ob.location=front*3.7+right*.14+Vector((0.,0.,.82));ob.rotation_euler=(target-ob.location).to_track_quat("-Z","Y").to_euler()
 # Choose one actual strong lower front-facing scaffold. The target is the true
 # evaluated collar boundary, not a floating stand-in or replacement branch.
 opts=[b for b in p.axes if b.order==1 and .19<=b.t<=.46]
 chosen=max(opts,key=lambda b:(front.x*cos(b.angle)+front.y*sin(b.angle))*2.1+2.7*b.radius-.5*b.t)
 at=p.offset[chosen.id];raw=p._dense[at:at+chosen.sides];idx=[int(i) for i in raw if i>=0]
 target=Vector(np.mean(woodvs[idx],axis=0).tolist())
 d=bpy.data.cameras.new("Anatomy | integrated branch union");d.lens=58.;d.sensor_fit="VERTICAL";d.sensor_height=24.;d.clip_start=.015;d.clip_end=100.;d.dof.use_dof=False
 branch=bpy.data.objects.new(d.name,d);w.objects.link(branch)
 branch.location=target+front*2.45+right*.61+Vector((0.,0.,.28));branch.rotation_euler=(target-branch.location).to_track_quat("-Z","Y").to_euler()
 branch["Original axis id"]=chosen.id;branch["Exact parent axis id"]=chosen.parent
 return chosen.id
def root_native_seats(p):
 result=[]
 for b in p.axes:
  if b.order!=-1:continue
  o=p.offset[b.id];q=p._dense[o:o+b.rings*b.sides]
  result.append({"axis":b.id,"distal":[int(i) for i in q[-b.sides:] if i>=0],
                 "visible_shoulder":[int(i) for i in q[:b.sides*5] if i>=0]})
 return result
def setup(c):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 s.name=c["title"];s.frame_start=1;s.frame_end=640;s.render.fps=24
 s[AGE]=0.;s[YEAR]=.28
 for name,keys in ((AGE,AGE_KEYS),(YEAR,YEAR_KEYS)):
  for f,a in keys:s[name]=a;s.keyframe_insert(data_path='["'+name+'"]',frame=f,group="Phenology and age")
 for f,name in STAGES:s.timeline_markers.new(name,frame=f)
 s.render.engine="CYCLES";s.render.resolution_x=384;s.render.resolution_y=682;s.render.resolution_percentage=100
 s.render.threads_mode="FIXED";s.render.threads=2;s.render.use_persistent_data=False;s.render.use_stamp=False;s.render.image_settings.file_format="PNG"
 s.cycles.device="CPU";s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=12
 s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast"
 s.render.filepath="//Renders/";s.view_settings.exposure=.20
 return s
def author(k,dest,cache,cache_sha):
 c=dict(SPEC[k]);c["title"]="Autumn Gold Ginkgo | Cambial Crown V5.1";p=Plant(c,cache,cache_sha);print("CAMBIAL_NATIVE_STAGE exact V5 source cache validated",flush=True);s=setup(c)
 field=coll(s,"01 | The same living plant");bank=coll(s,"02 | Editable anatomical source organ meshes")
 earth=coll(s,"03 | Rooted natural meadow and daylight");cams=coll(s,"04 | Original portrait plus branch detail")
 stems=growth(s,p,field);print("CAMBIAL_NATIVE_STAGE same 20 exact wood shape keys assigned",flush=True);woodvs=p.wood(1.);leaves,repro=p.organs()
 bound={};bud=donor_repro(bank,"bud",k);legacy=[]
 for i in range(4):
  v,f,mt=lamina(k,i)
  leaf0=mesh(bank,f"True {k} leaf {i} | lamina and veins",v,f,[palette(c,s,i,j) for j in range(3)],mt,True);leaf0.location=(0,0,-180)
  old=mesh(bank,f"Verified persistence {k} leaf {i}",v,f,[palette(c,s,i,j,"litter") for j in range(3)],mt,True);old.location=(0,0,-180)
  rows=[x for x in leaves if x["variant"]==i and x["spur"]!=-1];nur=[x for x in leaves if x["variant"]==i and x["spur"]==-1]
  if nur:organ(row_object(field,f"Nursery form {i}",nur,woodvs),s,stems,leaf0,c,"nursery")
  organ(row_object(field,f"Leaf and falling cohort {i}",rows,woodvs),s,stems,leaf0,c,"leaf")
  # Carry only sampled fallen "leaf" IDs; pair exactly the selected source seat & ground path.
  dry=[x for x in rows if x["index"]%4==0]
  organ(row_object(field,f"Own last-fall litter {i}",dry,woodvs),s,stems,old,c,"litter")
  legacy.extend(dry);bound[i]=len(rows)
 if k=="ginkgo":modes=("pollen",)
 else:modes=("capsule","pistil","raceme")
 for m in modes:
  rr=[x for x in repro if x["kind"]==("capsule" if m=="pistil" else m)]
  donor=donor_repro(bank,m,k)
  organ(row_object(field,m.capitalize()+" / independent seasonal release",rr,woodvs),s,stems,donor,c,m)
 twigs=[x for x in leaves if x["branch"] and x["index"]%13==0]
 organ(row_object(field,"Dormant true twig buds",twigs,woodvs),s,stems,bud,c,"bud")
 yard(s,earth,c);ob,front,right=cameras(s,cams,p);detail_cam(s,cams,p,woodvs,[x for x in leaves if x["branch"]<p.baseline_axes],front,right)
 zoom_axis=cambial_cameras(s,cams,p,front,right,woodvs)
 print("CAMBIAL_NATIVE_STAGE same geometry organ rig and optics complete",flush=True)
 s.camera=ob;s.frame_set(1)
 count={z:sum(b.order==z for b in p.axes) for z in sorted({b.order for b in p.axes})}
 science={"taxon":c["taxon"],"nursery_scope":c["nursery"],"reproduction":c["repro"],"references":c["ref"],
    "edition":"native-v5.1", "published_v1_source_commit":"24252930474264f3f965a2269afd5fd7362d51cb",
    "previous_v4_clean_native_sha256":"32fb53689ea155515115936ab19ac6156122c9a748dbef430824cfdd4a83fc4c",
    "previous_v3_actual_autumn_proof_sha256":"1259af165053c68c22aa45c70dd3bd92cf3f77e51c9b0ac59c42acfcad82f8c1",
    "art_revision":"Cambial Crown: the exact earlier species skeleton, leaf and reproductive donors, stable organ identity, growth and seasonal clocks remain; new welded parent-surface sockets, denser irregular cambial rings, asymmetric collar lofts, root buttresses embedded in the same terrain and age-responsive natural bark, with two honest native zoom cameras. Earlier native scene and film remain separate and immutable.",
    "v3_preserved_axes":p.baseline_axes,
    "v4_additional_shoulder_laterals":sum(b.order==2 for b in p.axes[p.baseline_axes:]),
    "new_anatomical_short_shoots":sum(b.order==5 for b in p.axes) if p.is_g else 0,
    "fine_terminal_axes":sum(b.order==(6 if p.is_g else 5) for b in p.axes),
    "geometry":"Original point/ring source art based on published botany; no external photo/3D copies or exact measured specimen parity.",
    "original_4_masters_or_app_touched":False,"editable_native":True,"full_animation_frames":[1,640,24],"age_keys":AGE_KEYS,
    "unwrapped_annual_clock_keys":YEAR_KEYS,"axis_counts":count,"total_wood_vertices":p.n_verts,"total_wood_faces":len(p.faces),
    "four_leaf_variants":bound,"total_leaf_seats":len(leaves),"native_litter_paired_with_original_seats":len(legacy),
    "reproductive_source_seats":len(repro),"materialized_season_samples_not_rendered":True,
    "source_script_sha256":{x:digest(SELF/x) for x in SOURCE_NAMES},
    "continuous_cambial_surface":p.witness(),"native_root_seats":root_native_seats(p),"native_anatomy_branch_camera_axis":zoom_axis,
    "exact_source_cache_manifest_sha256":cache_sha,"attempted_v5_source_manifest_sha256":"4b88995827abc22235fa5710730b71251a300fbaa7a1bbb3058fb6b43354c3f5","previous_v5_author_outcome":"No native master: fixed wall cap at compressed-save staging. Same geometry and limits; no simplification.",
    "source_export":"Authoring only. Actual visuals/seasonal aesthetics require independent native proof."}
 b=bpy.data.texts.new("00 | Botanical provenance and authored lifecycle map");b.write(json.dumps(science,indent=2,sort_keys=True))
 need(len(stems.data.shape_keys.key_blocks)==len(KEYAGES) and len(science["source_script_sha256"])==6,"editable anatomy proof")
 need(not dest.exists(),"separate new master only")
 print("CAMBIAL_NATIVE_STAGE start unchanged stock compressed native save",flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 print("CAMBIAL_NATIVE_STAGE exact stock compressed save returned",flush=True)
 need(dest.is_file() and 1_000_000<dest.stat().st_size<80_000_000,"bounded native output")
 science.update({"native_master":dest.name,"native_master_bytes":dest.stat().st_size,"native_master_sha256":digest(dest)})
 with dest.with_suffix(".author.json").open("x",encoding="utf-8") as o:json.dump(science,o,indent=2,sort_keys=True)
 print("RARE_NATIVE_EDITABLE",json.dumps({k:science[k] for k in ("taxon","native_master","native_master_bytes","native_master_sha256","total_wood_vertices","total_leaf_seats")},sort_keys=True),flush=True)
def main():
 opt=argparse.ArgumentParser();opt.add_argument("--species",required=True,choices=("ginkgo",));opt.add_argument("--out",required=True,type=Path);opt.add_argument("--cache",required=True,type=Path);opt.add_argument("--cache-manifest-sha",required=True)
 a=opt.parse_args(sys.argv[sys.argv.index("--")+1:])
 target=a.out.resolve();names={"sweetgum":"American-Sweetgum-Held-Through-Winter.blend","ginkgo":"Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend"}
 need(bpy.app.version==(4,3,2) and target.name==names[a.species] and target.parent.is_dir() and not target.exists() and not target.with_suffix(".author.json").exists(),"exact separate Blender 4.3.2 outputs only")
 author(a.species,target,a.cache,a.cache_manifest_sha)
if __name__=="__main__":main()
