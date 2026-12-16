"""Test the exact reopened native fall fields on the original leaf records."""
import bpy,sys,json,numpy as np,math,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from quieter_fall import D,NS,BASE,ON,attr_of
W=bpy.context.window
pred0,out0,*extra=sys.argv[sys.argv.index('--')+1:]
pred,out=map(Path,(pred0,out0))
assert len(extra)<=2
requested=extra[0] if extra else None
arrival_base=int(extra[1]) if len(extra)>1 else 2829
assert (arrival_base+51)%180==0 and arrival_base>=ON
Path0=Path(D.filepath);sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
R=json.loads(D.texts[NS+'Editable native flight ledger'].as_string())
assert sha(pred)==BASE==R['parent_sha256'] and not bpy.utils.blend_paths(absolute=False,packed=False)
assert D.texts[NS+'quieter_fall.py'].as_string().rstrip()==(H/'quieter_fall.py').read_text().rstrip()
def fcurve(a):
 if not a:return ()
 return [(q.data_path,q.array_index,[(list(z.co),list(z.handle_left),list(z.handle_right),z.interpolation)for z in q.keyframe_points])for q in a.fcurves]
def camreg():
 K={}
 for s in D.scenes:
  K[s.name]=[s.frame_end,s.frame_current,s.camera.name if s.camera else None,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,
    [[x.name,x.use]for x in s.view_layers],[]]
  for c in sorted((o for o in s.objects if o.type=='CAMERA'),key=lambda o:o.name):
   d=c.data
   K[s.name][-1].append((c.name,c.rotation_mode,list(c.location),list(c.rotation_quaternion),list(c.rotation_euler),d.name,d.type,d.ortho_scale,d.lens,d.clip_start,d.clip_end,
      d.dof.use_dof,d.dof.focus_distance,d.dof.aperture_fstop, fcurve(c.animation_data.action if c.animation_data else None),fcurve(d.animation_data.action if d.animation_data else None)))
 return K
def store(x):
 if x.is_linked:
  t=x.links[0];return [t.from_node.name,t.from_socket.name]
 v=getattr(x,'default_value',None)
 if hasattr(v,'name'):return v.name
 if isinstance(v,(str,int,float,bool,type(None))):return v
 try:return list(v)
 except TypeError:return str(v)
def graph(name):
 g=D.node_groups[name]
 return [ (n.name,n.bl_idname,getattr(n,'operation',None),[[j.identifier,store(j)]for j in n.inputs if j.enabled])for n in sorted(g.nodes,key=lambda x:x.name)]
def tracks():
 t=D.scenes['Maple | One continuous life']
 return [(v.scene.name,v.scene_camera.name,v.frame_final_start,v.frame_final_end)for v in sorted(t.sequence_editor.sequences,key=lambda n:n.frame_start)]
C=camreg();refs=[R['original_ground_graph'],'Acer | keep dormant buds only on live axes']+[p['base']for p in R['groups']]
GN={n:graph(n)for n in refs};seq=tracks();assert [list(z)for z in seq]==R['original_native_strips']
hashout=sha(Path0)
s=D.scenes.new('QUIET | transient native leaf field test only');W.scene=s
toggles=[]
def grab(m,a):
 if a=='co':
  P=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',P);return P.reshape(-1,3)
 x=m.attributes[a];d=x.data_type;j='vector'if d=='FLOAT_VECTOR'else 'value';n=3 if j=='vector'else 1
 v=np.empty(n*len(x.data),'f');x.data.foreach_get(j,v);return v.reshape(-1,n)if n==3 else v
def routing(g,q):
 stack=[i.to_node for i in q.outputs['Result'].links];used=set();c=[]
 while stack:
  a=stack.pop()
  if a.name in used:continue
  used.add(a.name)
  if a.bl_idname=='GeometryNodeSetPosition':c.append(a)
  stack.extend(z.to_node for p in a.outputs if p.enabled for z in p.links)
 if len(c)>1:
  hit=[x for x in c if 'release' in x.name.lower()or 'abscission' in x.name.lower()]
  if len(hit)==1:c=hit
 assert len(c)==1,(g.name,[u.name for u in c])
 return c[0]
def audit_graph(g0,rec,candidate):
 g=g0.copy();m=g.nodes[rec['node']];p=routing(g,m);geo=p.outputs['Geometry'];sink=next(n for n in g.nodes if n.bl_idname=='NodeGroupOutput'and n.is_active_output)
 for k,v in (('quiet_audit_phase',m.outputs['Result']),('quiet_audit_age',g.nodes[rec['old_elapsed']].outputs[0]),('quiet_audit_raw_duration',g.nodes[rec['old_duration']].outputs[0])):
  n=g.nodes.new('GeometryNodeStoreNamedAttribute');n.domain='POINT';n.data_type='FLOAT'
  n.inputs['Name'].default_value=k;g.links.new(geo,n.inputs['Geometry']);g.links.new(v,n.inputs['Value']);geo=n.outputs[0]
 if candidate:
  m0=g.nodes.new('GeometryNodeStoreNamedAttribute');m0.domain='POINT';m0.data_type='FLOAT'
  m0.inputs['Name'].default_value='quiet_audit_effective_duration';g.links.new(geo,m0.inputs['Geometry']);g.links.new(g.nodes[rec['new_duration']].outputs[0],m0.inputs['Value']);geo=m0.outputs[0]
 g.links.new(geo,next(q for q in sink.inputs if q.type=='GEOMETRY'))
 return g,m.interpolation_type
def fixture(a,n=300):
 ob=D.objects[a['actor']];M=ob.data
 attrs={q.name:grab(M,q.name)for q in M.attributes if q.domain=='POINT'and q.data_type in ('FLOAT','FLOAT_VECTOR')and q.name!='position'}
 assert 'landing_delta'in attrs and 'wr_touch'in attrs
 H=-attrs['landing_delta'][:,2]
 ids0=np.argsort(H,kind='stable');ids=ids0[np.linspace(0,len(H)-1,min(len(H),n)).round().astype('i')]
 coords=grab(M,'co')[ids]
 d=D.meshes.new('QUIET | real leaf socket samples');d.from_pydata(coords,[],[]);d.update()
 attr={}
 for k,v in attrs.items():
  dtype='FLOAT_VECTOR'if v.ndim==2 else 'FLOAT';i=d.attributes.new(k,dtype,'POINT');i.data.foreach_set('vector'if v.ndim==2 else'value',v[ids].astype('f').ravel())
  attr[k]=v[ids]
 q=D.objects.new('QUIET | original array readback',d);s.collection.objects.link(q)
 r=D.objects.new('QUIET | the same exact native records',d);s.collection.objects.link(r)
 return q,r,attr,ids
def evaluate(o,g):
 d=o.evaluated_get(g).data
 return {k:grab(d,k)for k in ('co','quiet_audit_age','quiet_audit_phase','quiet_audit_raw_duration')}
def tpose(t,q,r):
 a=int(math.floor(t));s.frame_set(a,subframe=t-a);g=bpy.context.evaluated_depsgraph_get()
 return evaluate(q,g),evaluate(r,g),g
def transfer(u,kind):
 q=np.clip(u,0.,1.)
 if kind=='SMOOTHSTEP':return q*q*(3.-2.*q)
 if kind=='SMOOTHERSTEP':return q*q*q*(q*(q*6.-15.)+10.)
 assert kind=='LINEAR',kind
 return q
ageframes=(1,19,740,2450,2468,2580,2598,2612,2620,2634,2650,2778,2790,2798,2819,2930,2972,2976,2982,2986,2990,2994,3002,3004,3026,3098)
points=0;zeroerr=0.;arith=0.;landingerr=0.;oldtargeterr=0.;results=[];original_gaps=[]
for row in R['groups']:
 opts=[n for n in R['actors']if n['old_group']==row['base']]
 if requested is not None and all(o['actor']!=requested for o in opts):continue
 ob=next(o for o in opts if o['actor']==requested) if requested is not None else max(opts,key=lambda a:a['original_point_count'])
 q,r,A,ids=fixture(ob)
 g0,kind=audit_graph(D.node_groups[row['base']],row,False)
 g1,k1=audit_graph(D.node_groups[row['branch']],row,True)
 assert kind==k1
 q.modifiers.new('QUIET | baseline exact wiring','NODES').node_group=g0
 r.modifiers.new('QUIET | revised exact wiring','NODES').node_group=g1
 h=np.clip(-A['landing_delta'][:,2]/4.18,0,1)
 a0,d=A['abscission'],A['float_days'];sd=np.minimum(d,np.maximum(2.5,d*(.448+.344*h**.68+.034*np.sin(A['sway']+.71))))
 sample=[]
 for t in ageframes:
  a,b,g=tpose(t,q,r)
  dd=grab(r.evaluated_get(g).data,'quiet_audit_effective_duration')
  assert float(np.max(np.abs(dd-sd)))<.000012,(row['branch'],t)
  elapsed=a['quiet_audit_age']
  assert np.max(np.abs(elapsed-b['quiet_audit_age']))<.000001
  expectedB=transfer((elapsed-(d-sd))/sd,kind)if t>=ON else transfer(elapsed/d,kind)
  E=max(float(np.max(np.abs(a['quiet_audit_phase']-transfer(elapsed/d,kind)))),float(np.max(np.abs(b['quiet_audit_phase']-expectedB))))
  assert E<.000021,(row['branch'],t,kind,E)
  arith=max(arith,E)
  old=a['quiet_audit_phase'];after=b['quiet_audit_phase']
  equal=(old==0.0)&(after==0.)|((old==1.)&(after==1.))
  if t<ON:equal[:]=True
  err=float(np.linalg.norm(a['co'][equal]-b['co'][equal],axis=1).max()*1000.)if equal.any()else 0.
  assert err<.003,(row['branch'],t,err)
  zeroerr=max(zeroerr,err);points+=len(old)
  visible=(A['first_flush']<t-1800)&(A['last_flush']>t-1800)
  read=lambda j:int(np.count_nonzero(visible&(j>0.)&(j<1.)))
  assert read(after)<=read(old)
  sample.append(dict(frame=t,sample_records=len(ids),eligible_leaf_records=int(visible.sum()),airborne_old=read(old),airborne_new=read(after),
                     strict_outside_flight_positions=int(equal.sum()),position_delta_outside_flight_mm=err))
 arrivals=[]
 choices=np.arange(len(ids))
 if requested is not None:
  arrive=arrival_base+(a0+d)-1800
  choices=choices[(A['first_flush']<arrive)&(A['last_flush']>arrive)]
  assert len(choices)>=12,(requested,arrival_base,len(choices))
 for j in choices[np.linspace(0,len(choices)-1,12).round().astype('i')]:
  day=arrival_base+float(a0[j]+d[j])  # original native season, with no camera retime
  old,new,g=tpose(day+.008,q,r)
  assert old['quiet_audit_phase'][j]==new['quiet_audit_phase'][j]==1.0
  v=float(np.linalg.norm(old['co'][j]-new['co'][j])*1000.)
  w=float(np.linalg.norm(old['co'][j]-A['wr_touch'][j])*1000.)
  assert v<.003 and w<.06,(row['branch'],j,v,w)
  landingerr=max(landingerr,v);oldtargeterr=max(oldtargeterr,w)
  arrivals.append(dict(station_index=int(ids[j]),first_shared_original_arrival_frame=day,
    original_and_new_end_position_delta_mm=v,residual_to_original_marked_touch_mm=w))
 results.append(dict(group=row['branch'],witness_bank=ob['actor'],phase_type=kind,source_records=len(ids),sampled_native_timeline=sample,
   original_arrivals_checked=arrivals))
 print('QUIET NATIVE ROLE',row['branch'],ob['actor'],len(ids),len(sample),landingerr,flush=True)
 D.objects.remove(q,do_unlink=True);D.objects.remove(r,do_unlink=True)
assert len(results)==(len(R['groups']) if requested is None else 1)
if requested is not None:assert any(j['airborne_old']>j['airborne_new'] for j in results[0]['sampled_native_timeline'])
bpy.ops.wm.open_mainfile(filepath=str(pred.resolve()),load_ui=False,use_scripts=False)
assert camreg()==C and tracks()==seq and {n:graph(n) for n in refs}==GN
memo=dict(output_sha256=hashout,parent_sha256=BASE,exact_cameras=sum(len(v[-1])for v in C.values()),
 exact_view_layers_and_render_resolutions=True,exact_original_litter_and_flight_group_wiring=refs,exact_original_strips=seq,
 original_natively_sampled_station_frame_observations=points,max_phase_difference_from_reference_math=arith,max_unchanged_or_outside_flight_delta_mm=zeroerr,max_native_arrival_delta_mm=landingerr,
 max_to_original_touch_point_at_arrival_mm=oldtargeterr,groups=results,
 note='Native Blender calculates the preserved source-site fields and positions using exact reopened graphs. The test is on sampled original point records, in an unsaved dependency-light witness scene. It is not a collision solver or a count of every rendered blade.')
out.write_text(json.dumps(memo,indent=2,ensure_ascii=False))
print('QUIET EXACT NATIVE FLIGHT PASS',points,len(results),memo['exact_cameras'],arith,zeroerr,landingerr,oldtargeterr,flush=True)
