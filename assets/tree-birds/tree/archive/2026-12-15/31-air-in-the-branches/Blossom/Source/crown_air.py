"""Retiming the existing Yoshino crown rig without rebuilding any wood or organs."""
from pathlib import Path
import bpy, bisect, hashlib, json, math, random, sys
D=bpy.data
S=bpy.context.scene
argc=sys.argv.index('--')
target,receipt=(Path(x).resolve() for x in sys.argv[argc+1:argc+3])
base=Path(D.filepath).resolve();digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sha=digest(base)
assert S['revision']=='The Quiet Fall' and sha in ('1ae93fd1603b3ee485c0b40cba2cab1513f34935681a3762a873fc51ff54ad48',
    '9f645dc91460e0115c00fbdaa56022a7f7dbf7264f391640c09a10cb2764a6ac')
assert not D.libraries and target!=base
L=D.objects['Wind | prevailing breeze and crown habit'];K=L.data.shape_keys
basis=K.reference_key;MW=L.matrix_world.copy()
prior=K.animation_data.action
assert (L.data.points_u,L.data.points_v,L.data.points_w)==(13,13,20)
wind={
 '02 | Prevailing wind':('east', .00, .31, 1.26, .25),
 '03 | Delayed shoulders':('east', .20, .40, 1.45, .35),
 '04 | Outer sprays':('edge', .30, .69, 1.80, .59),
 '05 | Counter-current':('reversal', .43, .72, 1.85, .59),
 '08 | A yielding young leader':('tip', .055, .63, 1.87, .55),
 '09 | Crosswind from the lawn':('north', .11, .42, 1.43, .35),
 '10 | Return of the hanging sprays':('north', .33, .58, 1.60, .52),
}
def name(k):return 'key_blocks["'+k+'"].value'
old={k:prior.fcurves.find(name(k))for k in wind};assert all(old.values())
weight=prior.fcurves.find(name('06 | Seasonal weight'));assert weight
static=sorted(f.data_path for f in prior.fcurves)
assert len(static)==10,static
phase='Air in the branches'
current=prior.copy();current.name='Yoshino | irregular breeze, loading and recovery';current.use_fake_user=True
prior.use_fake_user=True
K.animation_data.action=current
FPS=S.render.fps;F0=S.frame_start;F1=S.frame_end
assert [FPS,F0,F1]==[24,1,1702]
# These are measured first-axis heights in the unchanged growth calendar, not
# newly assigned growth ages. They only blend the weather response faster/slower.
height=[(1,.55),(22,1.02),(49,1.63),(113,2.10),(199,2.59),(337,3.97),(547,6.43),(757,6.62),(1456,6.63),(1702,6.70)]
xh=[f for f,z in height]
def lerp(a,b,v):return a*(1-v)+b*v
def clamp(x,a=0.,b=1.):return min(b,max(a,x))
def smooth(x):
 x=clamp(x);return x*x*(3.-2.*x)
def young(f):
 i=min(len(height)-2,max(0,bisect.bisect_right(xh,f)-1));a,h=height[i];b,j=height[i+1]
 z=lerp(h,j,(f-a)/(b-a));return 1.-clamp((z-.55)/6.15)**.81
# Shared, uneven weather front. Each directional load drives the *existing*
# cage modes with a different response and lag; old texture-level flutter stays.
r=random.Random(73319);t=-2.0;events=[]
while t<72:
 t+=r.uniform(1.04,4.52);events.append((t,r.uniform(.39,.90),r.uniform(.32,.89),r.uniform(-math.pi,math.pi),r.uniform(.07,.20)))
def flow(time):
 x=.095*math.sin(time*.41+1.4)+.075*math.sin(time*1.18+.32)
 y=.092*math.sin(time*.53-.17)+.076*math.sin(time*1.41+1.50)
 for t,w,a,d,v in events:
  q=(time-t)/w
  if -2.3<q<2.9:
   impulse=a*math.exp(-q*q*(1.30 if q<0 else 1.02))*(1.+v*math.sin(q*3.2+1.0))
   x+=impulse*math.cos(d);y+=impulse*math.sin(d)
 return x,y
# A controlled low-order elastic response, not an aeroelastic simulation or
# a species-fitted coefficient set. Leaf load is the original actual authored
# season track: the heavier leafy crown is slower and more damped than bare wood.
rows={};stamp={};sub=4
for i,(k,(component,lag,mature_hz,sapling_hz,blend)) in enumerate(wind.items()):
 fcurve=old[k];assert len(fcurve.keyframe_points)==852
 weather='Air | root-bound response '+k[:2]
 source=K.key_blocks[k];key=L.shape_key_add(name=weather,from_mix=False);key.relative_key=basis
 key.slider_min=-1.5;key.slider_max=1.5;key.value=0.
 for q,v,b in zip(key.data,source.data,basis.data):
  z=(MW@b.co).z
  # Original calibrated motion stays on every point. Only this added
  # delta is ramped from zero independently of the old rooted controls.
  h=smooth((z-.90)/1.18);q.co=b.co+(v.co-b.co)*h
 dst=current.fcurves.new(name(weather),index=0,action_group='Responsive breeze (root pinned)')
 limit=max(abs(float(q.co[1]))for q in fcurve.keyframe_points)
 values=[];steps=[];x=float(fcurve.evaluate(F0));vel=0.
 for st in range((F1-F0)*sub+1):
  frame=F0+st/sub;sec=(frame-F0)/FPS;age=young(frame)
  season=clamp(float(weight.evaluate(frame)))
  f=lerp(mature_hz,sapling_hz,age)*(1.-.16*season)
  d=.22+.22*season+(.045 if component in ('edge','reversal','tip')else 0.)
  original=float(fcurve.evaluate(frame));X,Y=flow(sec-lag)
  direction={'east':X,'north':Y,'edge':.74*X+.39*Y,
             'reversal':-.50*X+.37*Y,'tip':.65*X+.22*Y}[component]
  # Stay in the native range and respect the old age-local amplitude envelope.
  # Different cohorts keep their original magnitude order rather than lockstep.
  env=max(abs(float(fcurve.evaluate(clamp(frame+j,F0,F1))))for j in (-23,-12,0,11,25))
  envelope=clamp(.25+.91*env,.26,.99)
  drive=.43*original+.96*direction*envelope
  if component in ('edge','reversal','tip'):
   drive+=.076*math.sin(sec*7.7+i*.91)*math.hypot(X,Y)
  # Semi-implicit substeps at 1/96s; larger sections follow and settle later.
  dt=1/(sub*FPS);om=2*math.pi*f
  vel+=dt*(om*om*(drive-x)-2*d*om*vel);x+=dt*vel
  gate=smooth((frame-F0)/8)*smooth((F1-frame)/8)
  if st%sub==0:
   adjusted=lerp(original,clamp(x,-limit,limit),blend*gate)
   values.extend((frame,adjusted-original))
   if frame in (1,22,203,533,843,1327,1382,1456,1522,1567,1623,1702):steps.append([frame,original,adjusted,f,d,season])
 dst.keyframe_points.clear();dst.keyframe_points.add(len(values)//2)
 dst.keyframe_points.foreach_set('co',values)
 for q in dst.keyframe_points:q.interpolation='BEZIER';q.handle_left_type='AUTO_CLAMPED';q.handle_right_type='AUTO_CLAMPED'
 dst.update()
 rows[k]=dict(correction_shape=weather, correction_range=[round(min(values[1::2]),8),round(max(values[1::2]),8)],inherited_limit=limit,response=steps)
 stamp[k]=hashlib.sha256(repr(values).encode()).hexdigest()
S['revision']=phase
S['air_in_branches_parent_sha256']=sha
S['air_in_branches_old_action']=prior.name
S['air_in_branches_active_keys']=json.dumps(list(wind),ensure_ascii=False)
S['air_in_branches_note']='Same open-grown shape, original dates and leaf release, camera and attachment graph. Original native wind is preserved. Root-pinned correction F-curves are season/load responsive, not an aerodynamic solver.'
start=S.frame_current
S.frame_set(start);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
receipt.write_text(json.dumps(dict(revision=phase,output=target.name,original_model=base.name,original_sha256=sha,pin_height_m=.90,
  old_action=prior.name,active_action=current.name,lattice=[13,13,20],native_modes=rows,protected_curves=static,
  fps=FPS,start=F0,end=F1,event_count=len(events),seed=73319,modes_sha256=stamp,
  references=['https://doi.org/10.1098/rsif.2019.0116','https://doi.org/10.1098/rsif.2018.0010']),indent=2,ensure_ascii=False))
print('SAVED',target.name,target.stat().st_size,'inherited wind modes',len(wind),flush=True)
