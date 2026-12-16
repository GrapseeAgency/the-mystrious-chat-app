"""Read physically reopened original or delayed poses with the same native cameras."""
import bpy,json,math,os,sys,hashlib,numpy as np
from pathlib import Path
from collections import defaultdict
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from response import PARENT,BAND,vector,offset_at
D=bpy.data;s=bpy.context.scene
plan=json.loads(Path(os.environ.get('PLAN','response-plan.json')).read_text())
current=Path(D.filepath)
with current.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
orig=s.name.startswith('Hirari •')
assert (sha==PARENT)==orig and plan['parent_sha256']==PARENT
assert orig or s.name.startswith('Yuragi •')
choices=plan['chosen'];d0={}
groups=defaultdict(list);src={};keeps=set();witnesses=defaultdict(list)
for name,q in choices.items():
 a=D.objects[name];keeps.add(a)
 all_k=sorted((D.objects[i]for i in q['flowers']),key=lambda k:k['Floret'])
 node=[all_k[min(len(all_k)-1,round((len(all_k)-1)*r))]for r in (.08,.31,.58,.79,.95)]
 for k in node:keeps.add(k)
 for t in sorted(set(plan['common_check_frames']+q['checked_frames'])):groups[t].append((a,node))
 if not orig:
  v=a.data.shape_keys.animation_data.drivers
  assert len(v)==1
  e=v[0].driver.variables[0].targets[0].id
  assert e.name.startswith('Yuragi · raceme load');keeps.add(e);src[a.name]=e
# Cross-check all original guarded releases inside the selected families,
# plus original hero. The other families' animation hashes are unmodified.
for r in plan['original_release_donors']:
 if r['raceme'] not in choices and r['native_flying']!=plan['old_dedicated_flight_subject']:continue
 a=D.objects[r['flower']];z=D.objects[r['native_flying']]
 keeps.update((a,z));f=r['native_release']
 for x in (f-2,f-1,f,f+.5,f+1):
  witnesses[x].append((r,a,z))
cams=[o for o in s.objects if o.type=='CAMERA' and o.name[:2]in ('20','21','22','25')]
keeps.update(cams)
keeps|={o for o in D.objects if o.name.startswith(('Hirari · release relief','Uke · 5 teeth over a 20-sector living cup')) or o.name.endswith('-station construction tube')}
for o in list(keeps):
 q=o.parent
 while q:keeps.add(q);q=q.parent
 for c in o.constraints:
  if getattr(c,'target',None):keeps.add(c.target)
D.batch_remove(ids=[o for o in D.objects if o not in keeps]);D.orphans_purge(do_recursive=True)
def pts(o):return vector(o.data.vertices,'co')
def wm(a):return np.asarray(a.matrix_world,dtype='d')
def local(a):return np.asarray(a.matrix_local,dtype='d')
def world(x,m):return x@m[:3,:3].T+m[:3,3]
def optical(c,X):
 h=c.data.ortho_scale;w=h*c.get('Width',768)/c.get('Height',1366)
 M=np.asarray(c.matrix_world.inverted());p=world(X,M)
 x=p[:,0]/w+.5;y=.5-p[:,1]/h
 tm=False
 if c.name.startswith('21 ·'):
  u=c['Height']/h;uX=p[:,0]*u+376;uY=741.5-p[:,1]*u
  tm=bool(((uY<59)|((uX>209)&(uX<359)&(uY>466)&(uY<536))|((uX>24)&(uX<566)&(uY>565)&(uY<609))|((uX>52)&(uX<290)&(uY>630)&(uY<1307))).any())
 return [float(min(x.min(),1.-x.max(),y.min(),1.-y.max())),tm]
out={};handoff={}
for f in sorted(set(groups)|set(witnesses)):
 k=math.floor(f);s.frame_set(k,subframe=f-k);g=bpy.context.evaluated_depsgraph_get()
 if f in groups:
  for a,leads in groups[f]:
   e=a.evaluated_get(g)
   if e.hide_render: continue
   V=pts(e);assert len(V)==65;C=V.reshape(13,5,3).mean(1)
   native_weight=float(e.data.shape_keys.key_blocks['Trailing breeze'].value) if e.data.shape_keys else float(a.data.shape_keys.key_blocks['Trailing breeze'].value)
   other=float(src[a.name].evaluated_get(g).location.x) if not orig else 0.
   if not orig:
    assert abs(other-a.data.shape_keys.key_blocks['Yuragi | delayed flex below the collar'].value)<.000001
   W=world(V,wm(e));frames={};regions=[optical(c,W)for c in cams]
   for x in leads:
    q=x.evaluated_get(g)
    if q.hide_render:continue
    z=pts(q);assert len(z)>=157,(x.name,len(z))
    # The four first *original* vertices make the socket, but Fusa can
    # add topology. For that case use the actual original shape inlet
    # transformed by the native evaluated child matrix, not GN order.
    if any(m.name.startswith(('Uke ·','Fusa ·')) for m in x.modifiers):
     z0=x.data.shape_keys.reference_key
     P=vector(z0.data,'co')[:4].mean(0)
     for b in list(x.data.shape_keys.key_blocks)[1:]:
      delta=vector(b.data,'co')[:4].mean(0)-vector(b.relative_key.data,'co')[:4].mean(0)
      P+=float(b.value)*delta
    else:P=z[:4].mean(0)
    raw=world(P[None,:],local(q))[0]
    center=offset_at(raw[2],C,C)
    frames[x.name]={'socket_axis_error_mm':float(np.linalg.norm(center-raw)*1e3),'socket':raw.tolist(),'matrix':local(q).tolist(),'optics':[optical(c,world(z,wm(q)))for c in cams]}
   out.setdefault(a.name,{})[str(f)]={'native_source_weight':native_weight,'added_response_weight':other,'native_axis_matrix':wm(e).tolist(),
    'ring_centres_local':C.tolist(),'unchanged_collar_vertices_local':V[:15].tolist(),'axis_ring_length_mm':float(np.linalg.norm(np.diff(world(C,wm(e)),axis=0),axis=1).sum()*1e3),
    'optics':regions,'lead_flowers':frames}
 for r,a,z in witnesses[f]:
  A=a.evaluated_get(g);Z=z.evaluated_get(g)
  target=handoff.setdefault(r['native_flying'],{})
  target[str(f)]={'held':wm(A).tolist(),'free':wm(Z).tolist(),'active_held':not A.hide_render,'active_flying':not Z.hide_render}
 if k%10==0: print('NATIVE FRAME',f,len(groups[f]),len(witnesses[f]),flush=True)
record=dict(parent_sha256=PARENT,current_sha256=sha,pass_type='Hirari'if orig else 'Yuragi',selected_axis_count=len(choices),evaluated_axes=out,guarded_release_pose_witnesses=handoff)
Path(os.environ.get('REPORT','yuragi-read.json')).write_text(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n')
print('MOTION REOPEN',record['pass_type'],len(out),sum(map(len,out.values())),len(handoff),sum(map(len,handoff.values())),flush=True)
