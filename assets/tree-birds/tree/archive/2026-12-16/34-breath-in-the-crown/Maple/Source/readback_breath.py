"""Read the real native final leaf-angle fields and opening/flight masks on original stations."""
from pathlib import Path
import numpy as np, bpy, json, hashlib,sys,math

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from breath import D,BASE,OLD,KEPT,NS,REST,FAN,ACT,attach,stamp
pred,to=map(Path,sys.argv[sys.argv.index('--')+1:]);W=bpy.context.window
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
Z=Path(D.filepath);out_sha=H(Z)
assert H(pred)==BASE
R=json.loads(D.texts[NS+'Authoring ledger'].as_string())
assert not bpy.utils.blend_paths(absolute=False,packed=False)
assert D.texts[NS+'breath.py'].as_string().rstrip()==(HERE/'breath.py').read_text().rstrip()
def curves(a):
 if not a:return []
 return [(f.data_path,f.array_index,[(list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation)for p in f.keyframe_points])for f in a.fcurves]
def settings():
 memo={}
 for s in D.scenes:
  cs=[]
  for o in sorted((p for p in s.objects if p.type=='CAMERA'),key=lambda o:o.name):
   c=o.data
   cs.append((o.name,o.parent.name if o.parent else None,list(o.location),list(o.rotation_euler),list(o.rotation_quaternion),c.type,c.lens,c.ortho_scale,
    c.shift_x,c.shift_y,c.clip_start,c.clip_end,c.dof.use_dof,c.dof.focus_distance,c.dof.aperture_fstop,curves(o.animation_data.action if o.animation_data else None),curves(c.animation_data.action if c.animation_data else None)))
  v=s.render
  strips=[]if not s.sequence_editor else [(p.scene.name,p.scene_camera.name,p.frame_final_start,p.frame_final_end)for p in s.sequence_editor.sequences]
  memo[s.name]=(cs,v.resolution_x,v.resolution_y,v.resolution_percentage,s.frame_start,s.frame_end,s.frame_current,[(q.name,q.use)for q in s.view_layers],strips)
 return memo
def native_value(w):
 if w.is_linked:
  a=w.links[0];return [a.from_node.name,a.from_socket.identifier]
 p=getattr(w,'default_value',None)
 if hasattr(p,'name'):return p.name
 if isinstance(p,(int,float,bool,str,type(None))):return p
 try:return list(p)
 except TypeError:return str(p)
def graph(g):
 return {n.name:(n.bl_idname,getattr(n,'operation',None),getattr(n,'data_type',None), n.mute,
  [[p.identifier,native_value(p)]for p in n.inputs if p.enabled])for n in D.node_groups[g].nodes}
names=(OLD,KEPT,'Windrows | memory of the last leaf','Acer | keep dormant buds only on live axes','Maple | At the Leaf Seat · One continuous petiole','Between the Lobes | Time in fallen leaves','First green | from the scale to the lamina')
Graphs={k:graph(k)for k in names};CAM=settings()
def grab(m,k):
 if k=='co':
  x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x);return x.reshape(-1,3)
 a=m.attributes[k];typ=a.data_type
 n=3 if typ=='FLOAT_VECTOR'else 1;h='vector'if n==3 else'value';x=np.empty(len(a.data)*n,'f')
 a.data.foreach_get(h,x);return x.reshape(-1,3)if n==3 else x
def base(m):
 return {k:hashlib.sha256(grab(m,k).tobytes()).hexdigest()for k in ['co']+[a.name for a in m.attributes if a.domain=='POINT'and a.data_type in ('FLOAT','FLOAT_VECTOR') and a.name not in ('position',REST,FAN)]}
fields={k:base(D.objects[k].data)for k in ACT}
for k in ACT:
 o=D.objects[k]
 assert np.array_equal(grab(o.data,REST),grab(o.data,'co')) and np.all(grab(o.data,FAN)==float(k==ACT[1]))
 assert any(m.type=='NODES'and m.node_group.name==R['current_graph']for m in o.modifiers)
pgroup=D.node_groups[R['current_graph']]
A=Graphs[OLD];B=graph(pgroup.name)
dif=[k for k in A if A[k]!=B[k]]
assert set(dif)=={k['node']for k in R['target_plan']['orientation_consumers']},dif
S=D.scenes.new('BREATH | Native dependency-light fixture only');W.scene=S
def mk(ob):
 m=ob.data;pts=grab(m,'co')
 n=D.meshes.new('BREATH | Original socket records for '+ob.name);n.from_pydata(pts.tolist(),[],[]);n.update()
 attrs={}
 for a in m.attributes:
  if a.domain=='POINT'and a.data_type in ('FLOAT','FLOAT_VECTOR')and a.name!='position':
   attrs[a.name]=grab(m,a.name)
 o=D.objects.new('BREATH | old stations on '+ob.name,n);S.collection.objects.link(o)
 p=D.objects.new('BREATH | the same real stations on '+ob.name,n);S.collection.objects.link(p)
 for k,x in attrs.items():stamp(o,k,x)
 stamp(o,'breath_audit_identity',np.arange(len(pts),dtype='f'))
 return o,p,attrs
def audit(g0,after):
 g=g0.copy()
 i=g.nodes['Current cohort · never realize'];ends=i.inputs['Points'].links[0].from_socket
 rot=i.inputs['Rotation'].links[0].from_socket
 if rot.type=='ROTATION':
  e=g.nodes.new('FunctionNodeRotationToEuler');attach(g,e,'Rotation',rot);rot=e.outputs['Euler']
 assert rot.type=='VECTOR'
 checks={'breath_evaluated_angle':('FLOAT_VECTOR',rot),
   'breath_phase_audit':('FLOAT',g.nodes[g0['breath_phase_node']].outputs[0]if after else g.nodes['sway'].outputs[0]),
   'breath_rapid_pitch':('FLOAT',g.nodes['Math.006'].outputs[0]),
   'breath_rapid_torsion':('FLOAT',g.nodes['Cross breeze'].outputs[0]),
   'breath_air_mask':('FLOAT',g.nodes['Detach and settle'].outputs['Result']),
   'breath_occupancy':('FLOAT',i.inputs['Selection'].links[0].from_socket)}
 if after:checks['breath_blend_scope']=('FLOAT',g.nodes[g0['breath_gate_node']].outputs[0])
 for key,(mode,v)in checks.items():
  q=g.nodes.new('GeometryNodeStoreNamedAttribute');q.data_type=mode;q.domain='POINT'
  attach(g,q,'Geometry',ends);attach(g,q,'Name',key);attach(g,q,'Value',v);ends=q.outputs[0]
 out=next(q for q in g.nodes if q.bl_idname=='NodeGroupOutput'and q.is_active_output)
 attach(g,out,next(q.name for q in out.inputs if q.type=='GEOMETRY'),ends)
 return g
old=audit(D.node_groups[OLD],False);new=audit(pgroup,True)
times=sorted(set((1,5,6,11,17,31,39,52,100,128,410,770,1188,1801,2411,2760,2790,2949,2976,2982,3004,3080,3120))
 | set(range(18,31)) | set(range(722,733)) | set(range(2696,2709)))
scopes=[tuple(range(18,31)),tuple(range(722,733)),tuple(range(2696,2709))]
tap={f for a in scopes for f in a}
def curve(k,a,b):
 z=np.clip((k-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def expected(p,old,f):
 d=(f+51)%180
 gate=float(curve(f,5,23)*curve(d,8,28)*(1.-curve(d,81,101)))
 theta=p@[4.18,-3.11,1.73]+.65+.26*np.sin(p@[1.22,.74,-.57])
 v=old+((theta-old+math.pi)%(2*math.pi)-math.pi)*(gate*(.61-.12*curve(p[:,2],.44,3.3)))
 return v,gate
def inspect(o):
 q=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=q.data
 if not hasattr(m,'vertices'):raise TypeError(type(m))
 keys=('co','breath_evaluated_angle','breath_phase_audit','breath_rapid_pitch','breath_rapid_torsion','breath_air_mask','breath_occupancy','breath_audit_identity')
 v={k:grab(m,k)for k in keys}
 if 'breath_blend_scope'in m.attributes:v['gate']=grab(m,'breath_blend_scope')
 return v
def neighbors(p):
 # The native Blender process ships NumPy, not SciPy. Also keep
 # the audit's proximity calculation bounded in 96-row blocks.
 K=min(8,len(p));ds=[];js=[]
 for lo in range(0,len(p),96):
  dd=np.linalg.norm(p[lo:lo+96,None,:]-p[None,:,:],axis=2)
  ix=np.argpartition(dd,K-1,axis=1)[:,:K]
  ds.append(np.take_along_axis(dd,ix,axis=1));js.append(ix)
 d=np.concatenate(ds,axis=0);j=np.concatenate(js,axis=0)
 i=np.broadcast_to(np.arange(len(p))[:,None],j.shape)
 mask=(d>=.004)&(d<=.18)
 return i[mask],j[mask]
def series_similarity(v,i,j):
 v=v-v.mean(axis=0,keepdims=True);m=np.linalg.norm(v,axis=0)
 live=(m[i]>1e-5)&(m[j]>1e-5);i=i[live];j=j[live]
 if len(i)==0:return None
 return float(np.mean(np.sum(v[:,i]*v[:,j],axis=0)/(m[i]*m[j])))
results={};point_count=0;max_angle_error=0;max_centre=0;max_when_clear=0;max_shift=0
for k in ACT:
 o,n,X=mk(D.objects[k]);o.modifiers.new('BREATH | previous exact axis','NODES').node_group=old;n.modifiers.new('BREATH | exact continued axis','NODES').node_group=new
 all0={};report=[]
 for f in times:
  S.frame_set(f)
  a,b=inspect(o),inspect(n)
  ids=np.rint(a['breath_audit_identity']).astype('i')
  assert np.array_equal(a['breath_audit_identity'],b['breath_audit_identity'])
  r=X[REST][ids];raw=X['sway'][ids]
  prev=a['breath_phase_audit'];now=b['breath_phase_audit']
  assert np.array_equal(raw,prev)
  theory,gate=expected(r,raw,f)
  e=float(np.abs(theory-now).max());max_angle_error=max(max_angle_error,e)
  assert e<.000035 and np.max(np.abs(b['gate']-gate))<.000003,(k,f,e,gate)
  assert np.array_equal(a['co'],b['co'])and np.array_equal(a['breath_air_mask'],b['breath_air_mask']) and np.array_equal(a['breath_occupancy'],b['breath_occupancy']),(k,f)
  keep=0 if k==ACT[0] else 1
  stable_driver='breath_rapid_pitch' if k==ACT[0] else 'breath_rapid_torsion'
  assert np.array_equal(a['breath_evaluated_angle'][:,keep],b['breath_evaluated_angle'][:,keep])
  assert np.array_equal(a[stable_driver],b[stable_driver])
  diff=float(np.max(np.abs(a['breath_evaluated_angle']-b['breath_evaluated_angle'])))
  strict=(a['breath_air_mask']>0)
  assert np.array_equal(a['breath_evaluated_angle'][strict],b['breath_evaluated_angle'][strict]),(k,f,int(strict.sum()))
  if gate==0.:
   assert diff==0.,(k,f,diff)
   max_when_clear=max(max_when_clear,diff)
  max_shift=max(max_shift,diff)
  point_count+=len(ids)
  vis=(a['breath_occupancy']>.5)
  report.append(dict(frame=f,sites=len(ids),visible=int(vis.sum()),gate=gate,phase_error=e,exact_air_positions_and_rotation=True,max_angle_shift=diff))
  if f in tap:
   assert len(ids)==len(r)and np.array_equal(ids,np.arange(len(ids))) 
   all0[f]=(a,b,vis)
 periods=[]
 for frames in scopes:
  v=np.logical_and.reduce([all0[f][2]for f in frames])
  if v.sum()<9:continue
  a0,b0=[np.stack([all0[f][c]['breath_rapid_pitch'][v]for f in frames])for c in (0,1)]
  aa0,bb0=[np.stack([all0[f][c]['breath_rapid_torsion'][v]for f in frames])for c in (0,1)]
  pair=neighbors(X[REST][v]);cnt=len(pair[0])
  if not cnt:continue
  an0,bn0=[np.stack([all0[f][c]['breath_evaluated_angle'][v,0]for f in frames])for c in (0,1)]
  a1,b1=(series_similarity(np.diff(q,axis=0),*pair)for q in (a0,b0))
  c1,d1=(series_similarity(np.diff(q,axis=0),*pair)for q in (aa0,bb0))
  ax,bx=(series_similarity(np.diff(q,axis=0),*pair)for q in (an0,bn0))
  ay0,by0=[np.stack([all0[f][c]['breath_evaluated_angle'][v,1]for f in frames])for c in (0,1)]
  ay,by=(series_similarity(np.diff(q,axis=0),*pair)for q in (ay0,by0))
  periods.append(dict(frames=[frames[0],frames[-1]],near_pair_count=cnt,active_attached_records=int(v.sum()),
    driven_pitch_velocity_before=a1,driven_pitch_velocity_after=b1,driven_torsion_velocity_before=c1,driven_torsion_velocity_after=d1,
    final_visible_angle_x_velocity_before=ax,final_visible_angle_x_velocity_after=bx,final_visible_angle_y_velocity_before=ay,final_visible_angle_y_velocity_after=by))
 results[k]={'dates':report,'movement_periods':periods}
 print('BREATH NATIVE STATIONS',k,point_count,periods,flush=True)
 D.objects.remove(o,do_unlink=True);D.objects.remove(n,do_unlink=True)
bpy.ops.wm.open_mainfile(filepath=str(pred.resolve()),load_ui=False,use_scripts=False)
assert settings()==CAM and {k:graph(k)for k in names}==Graphs
assert {k:base(D.objects[k].data)for k in ACT}==fields
Y=next(q for q in results[ACT[0]]['movement_periods'] if q['frames'][0]==18)
S0=next(q for q in results[ACT[1]]['movement_periods'] if q['frames'][0]==2696)
assert max_shift>.025
assert Y['driven_torsion_velocity_after']-Y['driven_torsion_velocity_before']>.15
assert S0['driven_pitch_velocity_after']-S0['driven_pitch_velocity_before']>.15
assert Y['final_visible_angle_y_velocity_after']-Y['final_visible_angle_y_velocity_before']>.015,(Y,S0)
assert S0['final_visible_angle_x_velocity_after']-S0['final_visible_angle_x_velocity_before']>.015,(Y,S0)
rec=dict(source_sha256=BASE,output_sha256=out_sha,exact_cameras=sum(len(x[0])for x in CAM.values()),same_native_strips_and_lenses=True,exact_original_other_graphs=names,
  exact_coordinates_every_sample=True,exact_detached_orientation_every_sample=True,exact_young_pitch_and_sheltered_torsion=True,unchanged_raw_source_attributes=True,original_station_date_comparisons=point_count,
  max_phase_vs_math_error=max_angle_error,max_outside_gate_angle_difference=max_when_clear,max_inside_gate_angle_difference=max_shift,
  ordinary_metric='Phase coherence measured in the inherited native fast pitch/torsion and output attitude channels from actual reopened Blender graphs. The two original source banks are re-evaluated in a transient geometry-only scene, without device or aerodynamic claims.',
  details=results)
to.write_text(json.dumps(rec,indent=2,ensure_ascii=False))
print('BREATH EXACT NATIVE PASS',rec['original_station_date_comparisons'],rec['exact_cameras'],max_angle_error,max_shift,flush=True)
