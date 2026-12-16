"""Plan a flower-loaded delay on the exact native curves and local pedicel seats."""
import bpy,numpy as np, json, math,hashlib,sys
from pathlib import Path
from collections import defaultdict, Counter
sys.path.insert(0,str(Path(__file__).parent))
from response import PARENT, BAND, guard, retard, local_ring_weights, offset_at, vector
D=bpy.data;s=bpy.context.scene
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==PARENT and s.name.startswith('Hirari •')
vine=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
axes=next(c for c in vine.children if c.name.startswith('04  /'))
florets=next(c for c in vine.children if c.name.startswith('05  /'))
kids=defaultdict(list)
for o in florets.objects:
 assert 'Floret'in o and o.parent is not None;kids[o.parent].append(o)
assert len(kids)==len(axes.objects)==179 and sum(map(len,kids.values()))==6306
events=defaultdict(set);roles=Counter();release=[]
for o in vine.all_objects:
 for name,frm,role in [('Aoba · flower','Aoba · launch','whole blossom'),('Mother','Cast frame','banner')]:
  if name in o and frm in o:
   m=D.objects[o[name]]
   if m.parent not in kids:continue
   f=int(o[frm]);events[m.parent.name].add(f);roles[role]+=1
   release.append(dict(native_flying=o.name,flower=m.name,raceme=m.parent.name,native_release=f,role=role))
assert roles['whole blossom']==296 and roles['banner']>0
left=[]
def find(o,property_,idx=0):
 return o.animation_data.action.fcurves.find(property_,index=idx)
def lv(o,path,j,f):
 c=find(o,path,j)
 return c.evaluate(f) if c else getattr(o,path)[j]
def visibility(o,t):
 c=find(o,'hide_render')
 return not (c.evaluate(t)>.5 if c else o.hide_render)
def shortest_error_at_shifting_z(cc,dd,o,b):
 base=float(np.asarray(o.location)[2])
 changes=[float(lv(o,'location',2,x))for l,h in BAND for x in range(l,h+1,2)]
 vectors=np.array([offset_at(t,cc,dd)for t in changes])
 mid=np.median(vectors,axis=0)
 # Measured in original local metres per unit of the corrective field.
 return mid,float(np.max(np.linalg.norm(vectors-mid,axis=1))),[min(changes),max(changes)]
out={};stats={}
for i,o in enumerate(sorted(axes.objects,key=lambda a:a.name)):
 s0=o.data.shape_keys;drive=find(s0,'key_blocks["Trailing breeze"].value')
 b,orig,limited=local_ring_weights(s0)
 cs=b.reshape(13,5,3).mean(axis=1);dv=limited.reshape(13,5,3).mean(axis=1)
 assert max(abs(orig[:,2]))<.000001,(o.name,max(abs(orig[:,2])))
 amount=[]
 for lo,hi in BAND:
  for t in range(lo,hi+1):
   gate=guard(t,lo,hi,events[o.name])
   if gate==0. or not visibility(o,t): amount.append([t,0.]);continue
   live=[k for k in kids[o] if visibility(k,t)]
   if not live:amount.append([t,0.]);continue
   expanded=float(np.mean([1.-max(0.,min(1.,find(k.data.shape_keys,'key_blocks["In bud"].value').evaluate(t)))for k in live]))
   # Flower opening affects the settling time and the weight of the added
   # flex response. The original motor and opening keys are not retimed.
   half_life=2.0+4.8*expanded
   gain=.50+.48*expanded
   value=gate*gain*(retard(drive,t,half_life)-drive.evaluate(t))
   tip=float(np.linalg.norm(dv[-1]))*max(abs(float(lv(o,'scale',j,t)))for j in range(3))
   if tip>0:value=math.copysign(min(abs(value),.021/tip,.75),value)
   amount.append([t,value])
 # Keep clean flat intervals at both edges and between the old/new spring.
 changes={t:q for t,q in amount if q!=0.}
 peak_dates=sorted(changes,key=lambda t:1000.*abs(changes[t])*np.linalg.norm(dv[-1])*max(abs(lv(o,'scale',j,t))for j in range(3)),reverse=True)
 peak=peak_dates[0] if peak_dates else 0
 extent=1000.*abs(changes[peak])*np.linalg.norm(dv[-1])*max(abs(lv(o,'scale',j,peak))for j in range(3)) if peak else 0.
 stats[o.name]=dict(peak_mm=extent,peak_frame=peak,eligible_frames=len(changes),old_relative_stem_mm=float(np.ptp(cs[:,2])*1000.),original_breeze_peak=max(abs(drive.evaluate(x))for u,v in BAND for x in range(u,v+1)),native_release_dates=sorted(events[o.name]))
 if len(changes)<18 or extent<1.6:continue
 flower_rows={}
 for k in sorted(kids[o],key=lambda q:q['Floret']):
  assert tuple(k.delta_location)==(0.,0.,0.) and k.parent==o and not k.animation_data.drivers
  tap=vector(k.data.shape_keys.reference_key.data,'co')[:4].mean(0)
  assert np.linalg.norm(tap)<.000006,(k.name,tap)
  bx=np.asarray(k.matrix_parent_inverse)
  coef,scatter,local_z=shortest_error_at_shifting_z(cs,dv,k,bx)
  if scatter*max(abs(q)for q in changes.values())>.000055:
   left.append((k.name,scatter,'varying socket height'))
   flower_rows={};break
  offset=np.linalg.solve(bx[:3,:3],coef)
  flower_rows[k.name]={'native_axis_center_offset':coef.tolist(),'native_child_delta_coefficient':offset.tolist(),'native_local_z_range':local_z,'local_coefficient_spread_mm':float(scatter*1000.)}
 if not flower_rows:continue
 out[o.name]={'coefficients':amount,'flowers':flower_rows,'peak_estimated_deflection_mm':extent,'native_release_dates':sorted(events[o.name]),'peak_frame':peak}
 if (i+1)%10==0:print('EVALUATED',i+1,len(out),flush=True)
print('EVENTS',roles,flush=True)
print('STATS',sorted(stats.items(),key=lambda q:q[1]['peak_mm'],reverse=True)[:18],flush=True)
print('UNSTABLE',len(left),left[:4],flush=True)
print('RACEME CANDIDATES',len(out),sum(len(v['flowers'])for v in out.values()),flush=True)
Path('swing/tmp/response-candidates.json').write_text(json.dumps(dict(parent_sha256=sha,source_count=len(axes.objects),floret_count=6306,affected_candidate_count=len(out),native_release_roles=dict(roles),survey=stats,candidates=out,original_release_donors=release),ensure_ascii=False,separators=(',',':'))+'\n')
