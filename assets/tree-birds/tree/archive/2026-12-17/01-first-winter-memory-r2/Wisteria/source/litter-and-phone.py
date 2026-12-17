"""Independently re-open the source and verify ground and phone continuity."""
import bpy,math,hashlib,json,os,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
plan=json.loads(Path(__file__).with_name('nokori-plan.json').read_text())
assert s.name.startswith('Nokori R2 •') and s['Nokori · exact Yuragi source SHA256']==plan['parent_sha256']
with open(D.filepath,'rb')as f:master=hashlib.file_digest(f,'sha256').hexdigest()
assert master not in (plan['parent_sha256'],plan['prior_unrecovered_master_sha256'])
cases=json.loads(Path(os.environ['AUTHOR']).read_text())['render_settings_verified']
old_fit=json.loads((Path(os.environ['YURAGI_RELEASE'])/'framing-bound.json').read_text())
assert old_fit['master_sha256']==plan['parent_sha256'] and old_fit['authored_dates']==155
assert set(cases)==set(plan['subjects'])
def fc(a,p,i=0):
 c=a.fcurves.find(p,index=i);assert c is not None;return c
def action(a):return a.animation_data.action
def record(f):
 p=np.empty(len(f.keyframe_points)*6,dtype='<f4')
 for j,k in enumerate(f.keyframe_points):p[j*6:(j+1)*6]=tuple(k.co)+tuple(k.handle_left)+tuple(k.handle_right)
 return ((f.data_path,f.array_index,f.extrapolation,f.mute),p.tobytes(),
         tuple((k.interpolation,k.handle_left_type,k.handle_right_type)for k in f.keyframe_points))
def hact(a):
 q=hashlib.sha256()
 for f in sorted(a.fcurves,key=lambda k:(k.data_path,k.array_index)):
  p,buf,kk=record(f);q.update(repr(p).encode())
  for i,k in enumerate(kk):q.update(buf[24*i:24*(i+1)]);q.update(str(k).encode())
 return q.hexdigest()
def capture(o):
 states=[(m,bool(m.show_viewport),m.levels if m.type=='SUBSURF'else None)for m in o.modifiers]
 try:
  for m,v,k in states:
   m.show_viewport=m.show_render
   if k is not None:m.levels=m.render_levels
  bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
  e=o.evaluated_get(d);X=np.empty(3*len(e.data.vertices),'f');e.data.vertices.foreach_get('co',X)
  M=np.array(e.matrix_world,dtype='d')
  W=X.reshape(-1,3).astype('d')@M[:3,:3].T+M[:3,3]
  return W,tuple(e.color),len(e.data.polygons)
 finally:
  for m,v,k in states:
   m.show_viewport=v
   if k is not None:m.levels=k
  bpy.context.view_layer.update()
source={n:D.objects[n]for n in cases};holder={n:D.objects[q['holder']]for n,q in cases.items()}
cams={c.name[:2]:c for c in s.objects if c.type=='CAMERA'and c.name[:2]in ('20','21','22','25')}
assert len(cams)==4 and all(c.data.type=='ORTHO'for c in cams.values())
keep=set(source.values())|set(holder.values())|set(cams.values())
for o in list(keep):
 p=o.parent
 while p:keep.add(p);p=p.parent
 for c in o.constraints:
  if getattr(c,'target',None):keep.add(c.target)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def material_bound(m):
 assert m.use_nodes and m.get('Nokori · donor original material')
 n={z.label:z for z in m.node_tree.nodes if z.label}
 age=n['Weathering starts from zero'];threshold=n['Full first pose, zero at endpoint']
 rise=n['Age progresses individually'];mask=n['Narrow soft edge']
 mx=n['Dry material persists around the cracks'];blend=n['A ragged shoreline, not scale loss']
 original_out=next(k for k in m.node_tree.nodes if k.type=='OUTPUT_MATERIAL'and k.is_active_output)
 assert original_out.inputs['Surface'].links[0].from_node==mx
 assert mx.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and mx.inputs[2].is_linked
 assert mx.inputs[0].links[0].from_node==mask and age.inputs[1].links[0].from_socket.name=='Alpha'
 assert rise.inputs[0].links[0].from_node==age and threshold.inputs[0].links[0].from_node==rise
 assert blend.inputs[1].links[0].from_node==threshold and mask.inputs['Value'].links[0].from_node==blend
 assert age.operation==blend.operation=='SUBTRACT' and age.inputs[0].default_value==1.
 assert threshold.operation=='ADD' and rise.operation=='MULTIPLY'
 tough=bool(m.get('Nokori · tougher tissue'))
 f=n['Slower stem tissue'if tough else 'Thin leaf tissue'];d=n['Variation without a hard edge']
 assert blend.inputs[0].links[0].from_node==f and f.inputs[0].links[0].from_node==d
 offset=float(f.inputs[1].default_value);gain=float(d.inputs[1].default_value)
 lim=float(threshold.inputs[1].default_value);rate=float(rise.inputs[1].default_value)
 lo,hi=mask.inputs['From Min'].default_value,mask.inputs['From Max'].default_value
 assert mask.clamp and mask.interpolation_type=='SMOOTHSTEP'
 assert offset-lim>hi and offset+gain-lim-rate<lo
 return {'native_material':m['Nokori · donor original material'],'tough':tough,'minimum_first_mask':offset-lim,
         'maximum_at_zero_alpha':offset+gain-lim-rate,'soft_limits':[lo,hi]}
R={};ncheck=0;cloud={}
for n,z in holder.items():
 old=source[n];v=cases[n];original=D.actions[v['inherited_action']];modified=action(old)
 assert hact(original)==v['inherited_action_sha256'] and original.use_fake_user
 X={ (k.data_path,k.array_index):record(k)for k in original.fcurves if not k.data_path.startswith('hide_')}
 Y={ (k.data_path,k.array_index):record(k)for k in modified.fcurves if not k.data_path.startswith('hide_')}
 assert X==Y
 t=v['handoff'];end=v['old_clear'];span=v['exact_all_material_zero'];off=v['render_gate_off'];assert span+3==off
 checks=0
 for a in np.arange(1.,1092.01,.5):
  for k in ('hide_viewport','hide_render'):
   x,y,z0=[fc(o,k).evaluate(float(a))>.5 for o in [original,modified,action(z)]]
   if t<=a<end:assert not x and y and not z0,(n,a,k)
   else:assert x==y,(n,a,k)
   assert z0==(a<t or a>=off),(n,a,k,z0)
   checks+=1
 ncheck+=checks
 s.frame_set(t);old.animation_data.action=original;bpy.context.view_layer.update()
 W,C,M=capture(old)
 old.animation_data.action=modified;bpy.context.view_layer.update()
 H,J,V=capture(z);cloud[n]=H
 assert len(H)==len(W)==v['exact_donor_render_vertices'] and M==V==v['old_render_faces']
 seam=float(np.linalg.norm(H-W,axis=1).max()*1e3)
 assert seam<.0005 and np.max(np.abs(np.asarray(C)-np.asarray(J)))<.000001
 masks=[material_bound(b)for b in z.data.materials]
 terms=[t,*plan['verified_return_dates'],v['first_dimming'],*v['weathering_middle'],span-.5,span,span+1,span+2.5,off]
 rec=[]
 for f in sorted(set(w for w in terms if t<=w<=off)):
  a=math.floor(f);s.frame_set(a,subframe=f-a);q=z.evaluated_get(bpy.context.evaluated_depsgraph_get())
  alpha=float(q.color[3]);on=not q.hide_render
  if f in (span,span+1,span+2.5):assert alpha==0. and on
  if f==off:assert alpha==0. and not on
  error=None
  if on:
   W0,_,_=capture(z);error=float(np.linalg.norm(W0-H,axis=1).max()*1e3);assert error<.0005
  rec.append(dict(frame=f,alpha=alpha,enabled=on,max_rest_shift_mm=error))
 assert all(b['alpha']<=a['alpha']+1.e-6 for a,b in zip(rec,rec[1:]))
 assert all(x['alpha']>.92 for x in rec if x['frame']<=178.)
 floor=float((H[:,2].min()-.018)*1e3);assert floor>=-.1
 R[n]=dict(handoff=t,source_living_renewal=v['source_living_return'],original_flight=v['launch'],
          original_impact=v['impact'],checked_original_visibility=checks,unchanged_non_visibility_curves=len(X),
          original_action_sha256=hact(original),seam_mm=seam,ground_clearance_mm=floor,
          native_render_vertex_count=len(H),material_masks=masks,record=rec)
def project(c,x):
 M=np.asarray(c.matrix_world.inverted());a=x@M[:2,:3].T+M[:2,3]
 h=float(c.data.ortho_scale);w=h*float(c['Width'])/float(c['Height'])
 u=a[:,0]/w+.5;v=.5-a[:,1]/h
 m=float(min(u.min(),v.min(),1-u.max(),1-v.max()));hit=False
 if c.name.startswith('21 ·'):
  scale=float(c['Height'])/h;X=a[:,0]*scale+376.;Y=741.5-a[:,1]*scale
  hit=bool(((Y<59)|((X>209)&(X<359)&(Y>466)&(Y<536))|((X>24)&(X<566)&(Y>565)&(Y<609))|((X>52)&(X<290)&(Y>630)&(Y<1307))).any())
 return m,hit
dates={float(p['frame']):p['conservative_inset_after_reserving_shift']for p in old_fit['records']}
samples=sorted(set(dates)|set(float(i)for i in range(130,262)))
bad=[];fit=[];active_dates=0
for f in samples:
 t=int(f);s.frame_set(t,subframe=f-t)
 values={};p=0
 for n,o in holder.items():
  if not o['Nokori · settled handoff']<=f<o['Nokori · fully transparent']:continue
  p+=1
  for name,c in cams.items():
   m,hit=project(c,cloud[n]);values[name]=min(values.get(name,1.),m)
   if hit or m<=0:bad.append([f,name,n,m,hit])
 active_dates+=bool(p)
 if p or f in dates:fit.append(dict(frame=f,inherited_whole_vine_bound=dates.get(f),
       minimum_inset=min([dates.get(f,1.)]+list(values.values())),new_camera_insets=values,held_leaves=p))
small=min(q['minimum_inset']for q in fit)
out=dict(master_sha256=master,parent_sha256=plan['parent_sha256'],exact_render_shape_joins=len(R),
   original_visibility_observations=ncheck,grounded_pose_checks=sum(len(k['record'])for k in R.values()),
   no_original_impact_or_release_keys_changed=True,terminal_transparency_before_hiding=True,
   last_litter_gate_frame=max(x['Nokori · holder hidden']for x in holder.values()),
   inherited_phone_and_specimen_dates=len(dates),new_active_framing_dates=active_dates,
   minimum_combined_native_inset=small,phone_or_edge_incurrsions=bad,
   selected_native_leaves=R,full_framing_samples=fit,
   scope='Stock portable reopen. Solid, unshrunk render-resolution poses conservatively projected into all four inherited camera bounds. Texture weathering, not a measured biological decay rate; not a live app.')
Path('litter-phone-readback.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('R2 REST AND PHONE',len(R),ncheck,out['grounded_pose_checks'],len(dates),active_dates,small,len(bad),flush=True)
assert ncheck==21830 and out['grounded_pose_checks']==75 and len(dates)==155 and active_dates==129 and not bad and small>0.
