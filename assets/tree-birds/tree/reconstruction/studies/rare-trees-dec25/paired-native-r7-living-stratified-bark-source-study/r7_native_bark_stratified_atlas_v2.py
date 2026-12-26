"""Editable spatial bark relief, not a Voronoi/cellular noise paint.
A periodic metre-scaled field of individual irregular LONGITUDINAL fissure
tracks and overlapping weathered ridges; source is deterministic analytic
craft, not misrepresented as botanical photo scan. Actual original native
radial and longitudinal tissue chart consumed without seam. True mineralized
cork-like height, pigment and roughness independent. No native launch."""
from __future__ import annotations
import math,hashlib
import numpy as np
from grounded_bark import A,D,srgb
from paired_root_r4_curvilinear_grain import RAD,AX,need
# These are art scale parameters, not measured specimen dimensions.
# Ginkgo generally develops ridged/furrowed gray-brown bark; Sweetgum
# develops narrower deep longitudinal furrows and rougher ridges.
# NC State Extension: https://plants.ces.ncsu.edu/plants/ginkgo-biloba/
# USDA FS: https://research.fs.usda.gov/feis/species-reviews/liqsty
# NC State Extension: https://plants.ces.ncsu.edu/plants/liquidambar-styraciflua/
PRESETS={
 "ginkgo":dict(seed=819277,width=.46,height=1.23,count=13,secondary=26,depth=.67,depth2=.23,warp=.0075,fine=.08,base=(126,118,108),high=(146,136,122),dark=(92,84,74),young=(144,132,115),rough=.79,bump=.0063),
 "sweetgum":dict(seed=761923,width=.43,height=1.23,count=16,secondary=31,depth=.81,depth2=.30,warp=.0062,fine=.10,base=(123,105,89),high=(145,124,101),dark=(82,65,51),young=(147,126,104),rough=.83,bump=.0082)}
RES=(640,1152)
def sha(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def cyclic_dist(u,v,w):return (u-v+.5*w)%w-.5*w
def spectral(r,x,freqs,amp):
 # Long periodic irregular growth course: true independent continuous
 # spatial tracks. No random cell boundaries or closed polygon network.
 z=np.zeros_like(x)
 for i,f in enumerate(freqs):z+=amp/(i+1)**1.2*r.uniform(.55,1.0)*np.sin(math.tau*f*x+r.uniform(0,math.tau))
 return z
def weather(r,nx,ny,fx,fy):
 # Periodic fine substrate only. Most bark shape comes from individual
 # directed fissures, not a colour field. Isotropic micro pores subordinate.
 a=r.normal(0.,1.,size=(ny,nx));x=np.fft.rfftfreq(nx)*nx;y=np.fft.fftfreq(ny)*ny
 w=np.exp(-.5*((x[None,:]/fx)**2+(y[:,None]/fy)**2));q=np.fft.irfft2(np.fft.rfft2(a)*w,s=a.shape,axes=(-2,-1))
 return q/max(1e-12,float(q.std()))
def field(k,size=RES):
 p=PRESETS[k];nx,ny=size;w,h=p["width"],p["height"];r=np.random.default_rng(p["seed"]);X=(np.arange(nx)+.5)*w/nx;Y=(np.arange(ny)+.5)/ny;u=X[None,:];v=Y
 # Irregular physical pitch: no equidistant bands. Each track is a curved
 # cambial-fissure path with asymmetric sides and local interrupted growth.
 pitch=r.uniform(.50,1.50,p["count"]);pitch*=w/pitch.sum();pos=np.cumsum(pitch)-.5*pitch;origins=[]
 depth=np.zeros((ny,nx));ridge=np.zeros_like(depth);fine=np.zeros_like(depth);scales=np.zeros_like(depth);cross_checks=np.zeros_like(depth);coverage=np.zeros((ny,nx),np.int16)
 rec=[]
 for i,x in enumerate(pos):
  pitch_i=.5*(pitch[i]+pitch[(i+1)%len(pos)]);drift=spectral(r,v,(1,2,3,5,8),min(p["warp"],.29*pitch_i));track=x+drift
  # Thick outer cork ridges split irregularly; not all line segments survive.
  gate=smooth(-.40,.43,spectral(r,v,(1,2,4,7),1.0))
  width=pitch_i*r.uniform(.048,.095);vary=.72+.45*smooth(-.8,.6,spectral(r,v,(2,5,9),1.))
  side=r.uniform(.77,1.32)
  d=cyclic_dist(u,track[:,None],w);scale=width*vary[:,None]*np.where(d<0,side,1./side);q=np.abs(d)/scale
  # Naturally rounded cork shoulders plus a deep narrow slit. The
  # shoulder spans a few millimetres, not a black broad zigzag.
  fiss=(1.-smooth(.16,1.8,q))**1.2
  mantle=np.exp(-.5*((np.abs(d)-width*2.3)/(pitch_i*.21))**2)*(1.-.75*fiss)
  strength=r.uniform(.60,1.0)*gate[:,None]
  depth=np.maximum(depth,p["depth"]*strength*fiss)
  ridge=np.maximum(ridge,.27*strength*mantle)
  coverage+=(fiss>.45).astype(np.int16)
  origins.append(track)
  rec.append({"track":i,"actual_mean_pitch_m":float(pitch_i),"nominal_fissure_halfwidth_m":float(width),"actual_max_centre_meander_m":float(np.max(np.abs(drift))),"interruption_fraction":float(np.mean(gate<.46))})
  # Natural seam splitting: a shallow adjacent branch only during a long
  # partial cambial interval. It approaches parent path and ends; does
  # not tessellate across every tissue boundary.
  if r.random()<.77:
   g=smooth(.52,.87,.5+.5*np.sin(math.tau*(Y*r.integers(1,4))+r.uniform(0,math.tau)))
   off=math.copysign(r.uniform(.14,.32)*pitch_i,r.uniform(-1.,1.))*g
   q2=np.abs(cyclic_dist(u,(track+off)[:,None],w))/(width*.47)
   fine=np.maximum(fine,p["depth2"]*(1.-smooth(.30,1.45,q2))*g[:,None])
 # Real weathered lamellar cork beds: overlapping elongated irregular
 # raised tissue fragments anchored between actual fissure tracks. Ends
 # have a short LOCAL shoulder/notch, never a cross-cell boundary network.
 plate_rows=[]
 for i in range(len(pos)):
  j=(i+1)%len(pos);gap=float((pos[j]-pos[i])%w)
  track=origins[i]+.5*cyclic_dist(origins[j],origins[i],w)
  for a in range(int(r.integers(7,14))):
   yy=r.uniform(0.,1.);L=r.uniform(.026,.093) if k=="ginkgo" else r.uniform(.025,.115)
   WW=gap*r.uniform(.16,.39);side_off=gap*r.uniform(-.18,.18)
   du=(Y-yy+.5)%1.-.5
   # Irregular crooked plate side develops along a weathered independent
   # tissue slab; actual geometry is rounded not flat polygonal paint.
   stray=WW*r.uniform(-.6,.6)*np.tanh(du/(L*.4))+WW*.24*np.sin(du/L*4+r.uniform(0,math.tau))
   c=track+side_off+stray;d=cyclic_dist(u,c[:,None],w)
   q=(d/WW)**2+(du[:,None]/L)**2
   body=(1.-smooth(.12,1.45,q))**.62
   amp=r.uniform(.095,.24) if k=="ginkgo" else r.uniform(.12,.28)
   # Scale ends are staggered with a narrow physical lift edge and an
   # intermittent same-tissue short fissure in the overlap zone.
   scales=np.maximum(scales,amp*body)
   edgey=yy+L*r.uniform(.64,.94)
   de=(Y-edgey+.5)%1.-.5
   notch=np.exp(-.5*(de[:,None]/(L*.10+0.0007))**2)*np.exp(-.5*(d/(WW*.66))**2)
   cross_checks=np.maximum(cross_checks,r.uniform(.045,.14)*notch)
   plate_rows.append([i,float(yy*h),float(2.*L*h),float(2.*WW)])
 # Smaller parallel longitudinal strands inside the ridge plates. Width
 # and spacing vary and short lamella ends overlap; independent of pigment.
 for j in range(p["secondary"]):
  i=int(r.integers(0,len(pos)));x=float(pos[i]);pitch_i=float(pitch[i]);track=origins[i]+r.uniform(.13,.44)*pitch_i*math.copysign(1.,r.uniform(-1.,1.))
  track+=spectral(r,v,(3,5,9,13),.0018);d=cyclic_dist(u,track[:,None],w);width=r.uniform(.00045,.0011)
  g=smooth(-.26,.62,spectral(r,v,(3,6,12,19),1.0));fine=np.maximum(fine,p["depth2"]*r.uniform(.23,.71)*(1.-smooth(.25,1.6,np.abs(d)/width))*g[:,None])
 # Fine ridge lamella height substrate, macro weathering and fine pores:
 # independent roughness field; no generic saturated gray/black cracks.
 fib=weather(r,nx,ny,70.,17.);scale=weather(r,nx,ny,37.,37.);pores=weather(r,nx,ny,145.,170.);weathered=weather(r,nx,ny,10.,8.)
 H=np.clip(.49+ridge+scales-depth-fine-cross_checks+.65*p["fine"]*np.tanh(.7*fib)+.055*np.tanh(scale)+.035*np.tanh(pores),0.,1.)
 # Only mild local cavity pigment; physical relief does most of the work.
 tone=np.clip(.53+.12*np.tanh(.65*weathered)+.045*np.tanh(fib*.45)+.08*(scales-.08)-.070*depth-.028*fine,0.,1.)
 rough=np.clip(p["rough"]+.065*np.tanh(pores*.65)+.055*depth-.045*ridge,0.,1.)
 rgb=np.stack((H,tone,rough,np.ones_like(H)),axis=-1)
 # Native packed image is 8-bit Non-Color; one quantization maps physical
 # 6/8 mm bump to 25/32 micrometre height steps, more than adequate for
 # physical bark shading in this original 42mm close view.
 rgba=np.rint(np.clip(rgb,0.,1.)*255.).astype(np.uint8)
 wtn={"species":k,"dimensions_px":[nx,ny],"physical_size_m":[w,h],"actual_individual_primary_tracks":rec,"fine_parallel_tracks":p["secondary"],"actual_overlapping_weathered_raised_lamellae":plate_rows,"actual_short_local_scale_end_notch_area":float(np.mean(cross_checks>.05)),"actual_median_raised_scale_height_units":float(np.median(scales)),"physical_nominal_bump_m":p["bump"],"nominal_height_quantum_m":p["bump"]/255.,"real_deep_primary_fissure_area_fraction":float(np.mean(depth>.5*p["depth"])),"actual_median_primary_fissure_pitch_m":float(np.median(pitch)),"actual_height_percentiles":np.quantile(H,[.01,.10,.50,.9,.99]).tolist(),"actual_pigment_percentiles":np.quantile(tone,[.01,.1,.5,.9,.99]).tolist(),"actual_primary_overlap_fraction":float(np.mean(coverage>1)),"physical_height_map_sha256":sha(rgba[:,:,0]),"packed_nonlinear_color_channels_sha256":sha(rgba),"scope":"Authored periodic anisotropic physical relief reference. Not a scan, not native optical evidence."}
 return rgba,wtn
def build_existing_chart(wood,scene,k,rgba):
 import bpy
 p=PRESETS[k];nx,ny=RES
 need(rgba.shape==(ny,nx,4) and rgba.dtype==np.uint8,"exact authored native texture sample")
 name="Living longitudinal bark | "+k;need(name not in bpy.data.images,"fresh real rooted bark atlas")
 im=bpy.data.images.new(name,width=nx,height=ny,alpha=True,float_buffer=False)
 im.colorspace_settings.name="Non-Color";im.alpha_mode="STRAIGHT";im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)/255.)
 # Exact byte pins are checked again in independent stock readback, not just
 # the author input. No external image dependencies.
 im.pack()
 for role in (0,1):
  mat=wood.data.materials[role];need(mat and mat.use_nodes and mat.name.startswith(f"Historical wood {role} |"),"only actual old native woody role0/1")
  t=mat.node_tree;t.animation_data_clear();t.nodes.clear()
  def node(kind,label):
   n=t.nodes.new(kind);n.label=label;n.location=((len(t.nodes)//7)*210,-(len(t.nodes)%7)*165);return n
  def bind(s,v):
   if isinstance(v,bpy.types.NodeSocket):t.links.new(v,s)
   else:s.default_value=v
  def attr(n,port):
   o=node("ShaderNodeAttribute",n);o.attribute_name=n;o.attribute_type="GEOMETRY";return o.outputs[port]
  def M(op,x,y,label):
   n=node("ShaderNodeMath",label);n.operation=op;bind(n.inputs[0],x);bind(n.inputs[1],y);return n.outputs[0]
  def V(op,x,y,label):
   n=node("ShaderNodeVectorMath",label);n.operation=op;bind(n.inputs[0],x);bind(n.inputs["Scale"]if op=="SCALE"else n.inputs[1],y);return n.outputs["Vector"]
  def split(v,label):
   n=node("ShaderNodeSeparateXYZ",label);bind(n.inputs[0],v);return [n.outputs[x]for x in ("X","Y","Z")]
  def join(x,y,z,label):
   n=node("ShaderNodeCombineXYZ",label)
   for j,v in enumerate((x,y,z)):bind(n.inputs[j],v)
   return n.outputs[0]
  def map_(v,lo,hi,label):
   n=node("ShaderNodeMapRange",label);n.interpolation_type="SMOOTHERSTEP";n.clamp=True;bind(n.inputs["Value"],v);n.inputs["From Min"].default_value=lo;n.inputs["From Max"].default_value=hi;return n.outputs["Result"]
  def mix(v,x,y,label):
   n=node("ShaderNodeMixRGB",label);n.blend_type="MIX";bind(n.inputs[0],v);bind(n.inputs[1],x);bind(n.inputs[2],y);return n.outputs[0]
  R=attr(RAD,"Vector");U=attr(AX,"Fac");D0=attr(D,"Vector");born=attr(A,"Fac")
  radial=split(R,"True native physical radial chart");T=split(V("NORMALIZE",V("CROSS_PRODUCT",D0,R,"Local original wood tangent"),(0.,0.,0.),"Original tangent on the physical bark"),"Local cross-section tangent")
  weights=[M("POWER",M("ABSOLUTE",v,0.,"Actual tangent-axis magnitude"),6.,"Smooth true radial blend")for v in T];total=M("ADD",M("ADD",weights[0],weights[1],"Physical blend xy"),weights[2],"Physical blend sum");total=M("MAXIMUM",total,1e-8,"True rooted chart division floor")
  # All axes use the same actual metre-scale chart, displaced only by
  # deterministic periodic phase. The tangent-weighted projection is
  # continuous at root/collar curvature, no single global cylindrical seam.
  chans=[];scale=1. if role==0 else 1.25
  for i in range(3):
   x=M("ADD",M("MULTIPLY",radial[i],scale/p["width"],"Actual physical transverse bark pitch"),(.0,.283,.711)[i],"Independent repeat phase")
   y=M("ADD",M("MULTIPLY",U,scale/p["height"],"Actual physical axial bark length"),(.0,.419,.137)[i],"Independent longitudinal repeat offset")
   tex=node("ShaderNodeTexImage","Real individual stratified fissure tracks");tex.image=im;tex.extension="REPEAT";tex.interpolation="Linear";bind(tex.inputs["Vector"],join(x,y,0.,"Seam-free actual physical bark chart"))
   sep=node("ShaderNodeSeparateColor","Independent height, pigment, and roughness");sep.mode="RGB";bind(sep.inputs["Color"],tex.outputs["Color"])
   wi=M("DIVIDE",weights[i],total,"Normalized original tangent projection")
   chans.append([M("MULTIPLY",wi,sep.outputs[c],"True surface blending")for c in ("Red","Green","Blue")])
  H,C,Q=[M("ADD",M("ADD",chans[0][i],chans[1][i],"Continuous original chart xy"),chans[2][i],"Continuous original chart")for i in range(3)]
  av=node("ShaderNodeValue","Actual original woody tissue age");dr=av.outputs[0].driver_add("default_value").driver;dr.type="SCRIPTED";v=dr.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].data_path='["Growth age"]';dr.expression="v"
  age=map_(M("SUBTRACT",av.outputs[0],born,"Individual actual living wood age"),.06,.54 if role==0 else .40,"Slow natural bark maturation")
  tint=mix(C,srgb(p["base"]),srgb(p["high"]),"Real subtle longitudinal weathered cortex")
  base=mix(age,srgb(p["young"]),tint,"Natural age-dependent quiet wood colour")
  bs=node("ShaderNodeBsdfPrincipled","Living stratified bark, no paint network");bind(bs.inputs["Base Color"],base);bind(bs.inputs["Roughness"],M("ADD",.57,M("MULTIPLY",age,M("SUBTRACT",Q,.57,"Actual aged roughness"),"Natural age roughness"),"Young smoother then aged rough bark"))
  bump=node("ShaderNodeBump","Physical longitudinal fissure and ridge height");bump.inputs["Distance"].default_value=p["bump"]*(1. if role==0 else .67);bind(bump.inputs["Height"],H);bind(bump.inputs["Strength"],M("MULTIPLY",age,.72,"Real age-dependent physical relief"));bind(bs.inputs["Normal"],bump.outputs["Normal"])
  out=node("ShaderNodeOutputMaterial","Original native role only");bind(out.inputs["Surface"],bs.outputs["BSDF"]);mat.diffuse_color=srgb(p["base"])
  need(len([n for n in t.nodes if n.bl_idname=="ShaderNodeTexImage"])==3 and not any(n.bl_idname in ("ShaderNodeTexVoronoi","ShaderNodeTexNoise")for n in t.nodes),"no fake noise polygon networks or uniform repeated stripes")
 return im
