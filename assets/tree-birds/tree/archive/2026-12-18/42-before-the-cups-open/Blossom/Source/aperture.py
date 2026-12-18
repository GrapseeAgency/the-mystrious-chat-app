"""Bring the original Yoshino's tight flower stalks out ahead of the preserved petal fold."""
import bpy,sys,json,hashlib,math
import numpy as np
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
D=bpy.data;S=bpy.context.scene
TITLE='Yoshino · Before the Cups Open'
PARENT='f2f81faea8b959cba54d63a1c2e81107a5a75a88'
BASE={'Yoshino-Before-the-Leaves-Let-Go-Studio.blend':'99896830b3a27dbf3573dcea3a11c15a0dc370dbe195d64f41c3b7226f036e25',
 'Yoshino-Before-the-Leaves-Let-Go-Profile.blend':'6f4b3ddd6121633fef5d9db3ffc3b0dd6e4da05b34224c7d545b2b989ec385f1'}
COLLECTION='C | Pedicel and flower templates'
MOD='Yoshino | the same flower stalk extends'
SHIFT='yoshino_pedicel_retracted_rest'
LAG='yoshino_corymb_pedicel_phase_lag'
PED='Cherry | pedicel'
H='Flower | russet hypanthium'
NSTEP=2846
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,n,d=1,dt='f'):
 v=np.empty(len(c)*d,dt);c.foreach_get(n,v)
 return v.reshape(-1,d)if d>1 else v
def maps(o):
 m=o.data
 slots=[x.name for x in m.materials]
 points={}
 for name in (PED,H,'Flower | broad stigma','Flower | central style'):
  i=slots.index(name);points[name]={x for p in m.polygons if p.material_index==i for x in p.vertices}
 ids={p.index for p in m.vertices}
 count=(len(ids)-15)//NSTEP
 assert count in (2,3,4)and NSTEP*count+15==len(ids)
 base=arr(m.vertices,'co',3).astype('d')
 ped=sorted(points[PED]);old=np.array(ped,'i')
 # Old editable fold/reflex shapes remain. They must not be hiding an existing stalk-length move.
 K=m.shape_keys
 assert K and len(K.key_blocks)==1+2*count and K.animation_data and K.animation_data.action
 old_changes={}
 for q in K.key_blocks:
  a=arr(q.data,'co',3).astype('d')-base
  mag=float(np.max(np.linalg.norm(a[old],axis=1)))
  old_changes[q.name]=mag
  assert mag<1e-7,(o.name,q.name,mag)
 # The existing floral_vertex is a native anatomical part ID, not geometry inferred from appearance.
 # Its hundreds digit separates each original flower. The separately sewn pedicels have tag zero.
 floral=arr(m.attributes['floral_vertex'].data,'value',1,'i')
 assert set(np.unique(floral//100))==set(range(count+1))
 assert set(np.flatnonzero(floral==0))==points[PED],o.name
 parts={q:set()for q in ped}
 for f in m.polygons:
  if slots[f.material_index]!=PED:continue
  v=list(f.vertices)
  for x in v:parts[x].update(v)
 rods=[];seen=set()
 for x in ped:
  if x in seen:continue
  todo=[x];z=set()
  while todo:
   y=todo.pop()
   if y in z:continue
   z.add(y);todo.extend(parts[y]-z)
  seen.update(z)
  rr=np.array(sorted(z),'i')
  assert len(rr)==15,o.name
  rings=rr.reshape(3,5)
  ring_id={int(v):i for i,r in enumerate(rings) for v in r}
  reach=[set() for _ in rings]
  for v,j in ring_id.items():
   reach[j].update(ring_id[q] for q in parts[v] if q in ring_id and ring_id[q]!=j)
  # Read the actual neighbouring loops. A cup center can be closer to its stalk's middle than to its tip.
  assert sorted(map(len,reach))==[1,1,2],(o.name,rr,reach)
  middle=next(i for i,q in enumerate(reach) if len(q)==2)
  end=sorted(set(range(3))-{middle})
  rods.append(rings[[end[0],middle,end[1]]])
 assert len(rods)==count+1
 d=np.zeros_like(base);lag=np.zeros(len(base));row=[];used=set()
 for n in range(count):
  head=np.flatnonzero(floral//100==n+1);current=set(head)
  face=lambda k:sorted(points[k].intersection(current))
  h=face(H);cap=face('Flower | broad stigma')
  assert len(head)==NSTEP-15 and len(h)==96 and len(cap)==48 and len(face('Flower | central style'))==72,(o.name,n,len(head),len(h),len(cap))
  H0=base[h].mean(0)
  q0=lambda rr:float(np.min(np.linalg.norm(np.mean(base[rr[[0,2]]],axis=1)-H0,axis=1)))
  jj=min(range(len(rods)),key=lambda k:q0(rods[k]))
  assert jj not in used,(o.name,n,jj)
  used.add(jj);ring=rods[jj]
  center=np.mean(base[ring],axis=1);dist=np.linalg.norm(center-H0,axis=1)
  order=np.array([0,1,2]if dist[0]>=dist[2] else [2,1,0]);ordered=center[order];r=ring[order]
  Dvec=ordered[-1]-ordered[0];length=float(np.linalg.norm(Dvec));axis=Dvec/length
  rimspread=np.ptp((base[r]-ordered[:,None,:])@axis,axis=1)
  longitudinal=(ordered-ordered[0])@axis
  assert 0.001<longitudinal[1]<length-.001
  assert np.max(rimspread)<.0035 and dist[order[-1]]<.009 and .006<length<.044,(o.name,n,length,dist,rimspread)
  rat=np.array([0.,float(np.linalg.norm(ordered[1]-ordered[0])/(np.linalg.norm(ordered[1]-ordered[0])+np.linalg.norm(ordered[2]-ordered[1]))),1.])
  assert .1<rat[1]<.9
  # Preserve positive lengths in both actual tube segments even for the shortest bent donor.
  keep=.0008
  short=min(.0145,length-.003,length*(.605+.065*math.sin((n+1)*3.1+len(o.name))),
      (longitudinal[1]-keep)/rat[1],(length-longitudinal[1]-keep)/(1.-rat[1]))
  assert short>0
  shift=-axis*short;d[head]=shift
  # A retracted stalk must still preserve the true proximal/middle/distal order under maximum retraction.
  compressed=longitudinal-rat*short
  assert np.min(np.diff(compressed))>=keep-1e-10,(o.name,n,compressed)
  for xx,r0 in enumerate(r):d[r0]=shift*rat[xx]
  seed=math.sin(n*5.77+int(o.name.split()[1])*2.31)
  lag[head]=.0085*seed;lag[r.ravel()]=.0085*seed
  assert not np.any(d[r[0]]) and np.array_equal(d[r[-1]][0],d[head[-1]])
  row.append(dict(original_floret_storage_id=n+1,actual_native_anatomical_tag_base=100*(n+1),
    visibly_anchored_proximal_ring=r[0].tolist(),actual_middle_ring=r[1].tolist(),distal_ring_joins_same_cup=r[2].tolist(),
    original_base_mid_tip_local_m=ordered.tolist(),native_topological_loop_path_verified=True,
    original_cup_distance_to_actual_proximal_loop_mm=1000*float(dist[order[0]]),original_cup_distance_to_actual_distal_loop_mm=1000*float(dist[order[-1]]),
    tightest_longitudinal_ring_gap_at_maximum_retraction_mm=float(1000*np.min(np.diff(compressed))),same_petal_head_vertex_count=len(head),
    original_pedicel_length_mm=1000*length,initial_retraction_mm=1000*short,local_clock_lag=.0085*seed))
 shared=next(i for i in set(range(len(rods)))-used);assert not np.any(d[rods[shared].reshape(-1)])
 for x in row:x['unchanged_common_stalk_vertices']=rods[shared].reshape(-1).tolist()
 return d,lag,row,old_changes
def clock_group():
 g=D.node_groups.new(MOD,'GeometryNodeTree');K=Nodes(g)
 g.description='The original corymb pedicels start compact and extend from their fixed original base to the same previous full-open flower. Existing petal keyframes remain separate.'
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 a=K.add('NodeGroupInput','Original complete flower after its existing fold/reflex keys',-1100,300)
 b=K.add('NodeGroupOutput','The same original corymb, full-length endpoint exact',800,300)
 c=K.add('ShaderNodeValue','Exact inherited annual key values',-1100,-50).outputs[0]
 A=D.node_groups['Yoshino • 03 • Axillary clusters'].animation_data.action
 fc=next(f for f in A.fcurves if f.data_path=='nodes["Value"].outputs[0].default_value')
 assert len(fc.keyframe_points)==30
 for k in fc.keyframe_points:
  c.default_value=k.co[1];assert c.keyframe_insert(data_path='default_value',frame=k.co[0])
 nc=next(f for f in g.animation_data.action.fcurves if f.data_path=='nodes["Value"].outputs[0].default_value')
 for x,z in zip(fc.keyframe_points,nc.keyframe_points,strict=True):
  for nm in ('interpolation','easing','handle_left_type','handle_right_type','handle_left','handle_right','back','amplitude','period'):
   setattr(z,nm,getattr(x,nm))
 nc.extrapolation=fc.extrapolation;nc.update()
 lag=K.attr(LAG,'Slight native floret-order variation',-1120,-250)
 phase=K.math('SUBTRACT',c,lag,'Stay on the previous tree’s existing scene clock',-880,-60)
 grow=K.map(phase,.089,.174,1.,0.,'Puffy/floret stage grows into the exact old length before the blossom is open',-650,-60)
 short=K.attr(SHIFT,'Follow the measured original pedicel axis and fixed basal ring',-660,-340,typ='FLOAT_VECTOR')
 v=K.vector('SCALE',short,grow,'Entire head follows its own tip, not an independently growing sphere',-390,5)
 am=K.vector('LENGTH',v,None,'Fully extended and pinned vertices remain bit-exact',-140,-120)
 active=K.math('GREATER_THAN',am,2.e-8,'Skip all unchanged vertices',80,-120)
 s=K.add('GeometryNodeSetPosition','Native stalk, receptacle, five petals and stamens stay connected',335,300)
 K.feed(a.outputs['Geometry'],s.inputs['Geometry']);K.feed(v,s.inputs['Offset']);K.feed(active,s.inputs['Selection']);K.feed(s.outputs['Geometry'],b.inputs['Geometry'])
 return g
def create_attr(m,name,t,role,vals):
 assert name not in m.attributes
 q=m.attributes.new(name,t,'POINT');q.data.foreach_set(role,np.ascontiguousarray(vals,'f').ravel())
def author(save=None):
 p=Path(D.filepath);sig=sha(p);assert BASE[p.name]==sig
 G=clock_group();f,camera,sub=S.frame_current,S.camera,S.frame_subframe
 C=D.collections[COLLECTION];assert len(C.objects)==21 and not len(C.children)
 log=[]
 for o in sorted(C.objects,key=lambda p:p.name):
  assert o.type=='MESH' and o.data.users==1 and MOD not in o.modifiers,(o.name,o.data.users)
  d,om,l,k=maps(o);m=o.data
  create_attr(m,SHIFT,'FLOAT_VECTOR','vector',d)
  create_attr(m,LAG,'FLOAT','value',om)
  native=o.modifiers.new(MOD,'NODES');native.node_group=G
  log.append(dict(exact_previous_template_id=o.name,florets=l,original_petal_keys_max_displacement_on_existing_pedicel_m=k))
 S.frame_set(f,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 r=dict(title=TITLE,previous_main=PARENT,previous_body=p.name,previous_sha256=sig,template_scope=COLLECTION,
    ring_order_method="Original mesh adjacency identifies the middle and the two actual endpoints; anatomical cup selects the distal endpoint.",
    original_calendar_shape_and_other_organ_movement_changed=False,early_release_clock=[.089,.174],maximum_individual_phase_lag=.0085,
    measured_existing_attached_floret_stalks=sum(len(x['florets'])for x in log),templates=log,
    scope='Visible pre-opening native pedicel elongation on the same individual Yoshino and existing petals, not a weather-duration calibration or duplicate petal opening.')
 if save:
  assert not save.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(save.resolve()),compress=True,check_existing=False)
  r.update(master=save.name,bytes=save.stat().st_size,sha256=sha(save))
 return r
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];dst=Path(a[1])if a[0]=='save'else None
 r=author(dst)
 q=Path(a[2]if dst else a[1]);assert not q.exists();q.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 print('NATIVE OLD PEDICELS',a[0],r['measured_existing_attached_floret_stalks'],flush=True)
