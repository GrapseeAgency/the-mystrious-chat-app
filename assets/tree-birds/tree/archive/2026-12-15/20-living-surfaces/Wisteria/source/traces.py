"""Read back each leaf and bud independently. Parameter-space tests use the
actual native key curves reopened from disk, not the authoring functions."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
D=bpy.data;s=bpy.context.scene
group=sorted([o for o in s.objects if 'Fuyume • leaf' in o],key=lambda v:v.name)
assert len(group)==101
def read(d):
 a=np.empty(len(d)*3,"f");d.foreach_get("co",a)
 return a.reshape(-1,3).astype('d')
def control(o,name,i=0):return o.animation_data.action.fcurves.find(name,index=i)
def cosine(x,y):
 n=np.linalg.norm(x,axis=-1)*np.linalg.norm(y,axis=-1)
 assert n.min()>1.e-22
 return np.einsum('...i,...i->...',x,y)/n
def panels(q):
 a,b,c,d=q.transpose(2,0,1,3)
 return np.minimum(cosine(np.cross(b-a,c-a),np.cross(c-a,d-a)),cosine(np.cross(c-b,d-b),np.cross(d-b,a-b)))
def summary(x):
 return {'n':len(x),'minimum':float(np.min(x)),'median':float(np.median(x)),'maximum':float(np.max(x))}
ramps=[];clocks=[];flights=[];before=[];after=[];dates=[];twists=0;cells=0;poses=0
for o in group:
 leaf=D.objects[o['Fuyume • leaf']]
 dates0=json.loads(o['Fuyume • starts']);drops=json.loads(o['Fuyume • drops'])
 if 'On lateral'in leaf or 'Ibuki attachment intervals'in leaf:
  assert dates0==[q[0]for q in json.loads(leaf['Ibuki attachment intervals'])]
  assert drops==([int(leaf['Ibuki release'])] if 'Ibuki release'in leaf else [])
 else:
  assert drops==list(leaf['Hikari departure contact end'])[::3]
  assert dates0==[p.co.x for p in control(leaf,'hide_render').keyframe_points if p.co.y<.5]
 m=o.data;sk=m.shape_keys;assert len(m.vertices)==568 and len(sk.key_blocks)==3
 assert len(m.materials)==10 and len(o.modifiers)==1 and o.modifiers[0].type=='SUBSURF' and o.modifiers[0].show_render
 q,a,w=[read(k.data)for k in sk.key_blocks]
 assert np.max(np.abs(q-read(m.vertices)))<1.e-7
 pad,wake=[control(sk,k.path_from_id('value'))for k in list(sk.key_blocks)[1:]]
 I=np.arange(1,s.frame_end+1)
 visible=control(o,'hide_render')
 I=I[np.array([visible.evaluate(float(t))<.5 for t in I])] if visible else I
 assert len(I)>0
 weights=np.array([[pad.evaluate(float(t)),wake.evaluate(float(t))]for t in I])
 assert weights.min()>=-.000002 and weights.sum(1).max()<=1.0001
 # Deduplicate equal poses on an individual node, not across nodes.
 U=np.unique(weights,axis=0)
 Q=q[None]+(U@(np.stack([a,w])-q).reshape(2,-1)).reshape(len(U),-1,3)
 depth=float(o['Fuyume • seat projection'])
 xk,yk=[control(o,'scale',k)for k in (0,1)]
 depth_error=max(abs(xk.evaluate(float(t))/yk.evaluate(float(t))-depth) for t in I)
 assert depth_error<.00003
 Q[:,:,0]*=depth
 quad=np.array([list(poly.vertices)for poly in m.polygons if len(poly.vertices)==4])
 cos=panels(Q[:,quad])
 cells+=int(cos.size);twists+=int(np.sum(cos<=0));poses+=len(I)
 ramps.append(float(cos.min()))
 # Compare X extents in the node's own frame, before smoothing. This tests
 # recession, not ray visibility. The newest bit of lamina may pass in front.
 for t in drops:
  current=pad.evaluate(t);next1=pad.evaluate(t+2)
  assert current>.999 and next1<.001
  for item,k in ((before,current),(after,next1)):
   v=q+k*(a-q)
   centres=v[148:253].reshape(3,35,3)
   item.extend(((centres[:,:,0].max(1)-v[108:148,0].max())*1000).tolist())
  flights.append([o.name,t,t+2])
 for t in dates0[1:]:
  at=wake.evaluate(float(t))
  clocks.append([o.name,t,at])
  assert at>.89 and wake.evaluate(float(t+19))<.001
 dates.append({'name':o.name,'leaf':leaf.name,'start':dates0,'drops':drops,'visible_whole_frames':len(I),'seat_projection_factor':depth,'maximum_bend':float(weights[:,1].max()),'sampled_morph_states':len(U)})
assert max(before)<0<min(after) and twists==0 and len(flights)==92
out={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'sites':len(group),'juvenile':sum('Mizue • leaf'in x for x in group),'adult':sum('Mizue • leaf'not in x for x in group),'shedding_events':len(flights),'renewals':len(clocks),'whole_visible_poses':poses,'non_repeated_quad_checks':cells,'opposed_faces':twists,'minimum_diagonal_cosine_per_node':summary(ramps),'exposure_at_release_mm':summary(before),'exposure_two_frames_later_mm':summary(after),'spring_parting':summary([x[-1] for x in clocks]),'calendar':dates,'scope':'Native key controls, distinct shape states per object sampled over whole visible dates. Control-grid orientation includes native object-scale aspect. Bundle height is relative to the foremost pad point in local unscaled mm. Not a camera visibility, subframe or inter-object collision certificate.'}
held=[]
for arm in sorted([v for v in s.objects if 'Fuyume • sites' in v],key=lambda v:v.name):
 m=arm.data;sites=int(arm['Fuyume • sites'])
 assert len([v for v in group if v['Fuyume • cane']==arm.name])==sites
 assert m.materials[0].name.startswith('Fuyume • ') and arm.modifiers[-1].show_render and arm.modifiers[-1].render_levels==2
 a,b=[m.attributes[k]for k in ('Fuyume • current','Kioku • pith coordinates')]
 v1,v2=[np.empty(3*len(m.vertices),'f')for _ in (0,1)]
 a.data.foreach_get('vector',v1);b.data.foreach_get('vector',v2)
 change=1000*np.linalg.norm((v1-v2).reshape(-1,3),axis=1)
 assert change.max()>.1 and change.max()<3.
 held.append({'cane':arm.name,'sites':sites,'maximum_change_in_shader_fibre_flow_mm':float(change.max()),'render_smoothing':arm.modifiers[-1].render_levels})
assert len(held)==12 and sum(v['sites']for v in held)==77
out['cane_surfaces']=held
Path('traces.json').write_text(json.dumps(out,indent=2))
print('SCARS',len(flights),'RETURNS',len(clocks),'POSES',poses,'CHECKS',cells,'TWISTS',twists,flush=True)
