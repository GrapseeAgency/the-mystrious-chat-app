"""Native exact comparison: original scene, actionable elongation and untouched seasons."""
import bpy,json,sys,hashlib,struct
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from aperture import author,BASE,sha,arr,maps,COLLECTION,MOD,SHIFT,LAG
D=bpy.data;S=bpy.context.scene
PHASES={1:'first wood',40:'first graft',611:'young first flowers',616:'young cups',627:'young full bloom',660:'young late summer',691:'young winter',889:'juvenile autumn',906:'juvenile bare',907:'next juvenile rest',928:'juvenile spring',1371:'mature open cups',1430:'mature summer',1525:'mature autumn',1567:'mature winter',1568:'winter carries into return',1595:'return folded flowers',1598:'return extends',1625:'return full bloom',1683:'return summer',1766:'return autumn',1807:'return winter'}
SPR=[603,607,611,613,616,627,918,923,928,930,942,1350,1351,1354,1356,1361,1364,1374,1430,1525,1567,1568,1593,1595,1598,1605,1613,1625,1766,1807]
GROUPS={'youth':[603,607,611,613,616,627,918,923,928,930,942], 'old':[1350,1351,1354,1356,1361,1364,1374,1430,1525,1567], 'return':[1568,1593,1595,1598,1605,1613,1625,1766,1807]}
ORIGINAL_CLOCK='Yoshino • 03 • Axillary clusters'
PHYSICAL={'youth':[1,40,611,616,627,660,691,889,906,907,928],'old':[1371,1430,1525,1567],'return':[1568,1595,1598,1625,1683,1766,1807]}

def h(*parts):
 a=hashlib.sha256();add(a,*parts);return a.hexdigest()
def add(h,*parts):
 for p in parts:
  if not isinstance(p,bytes):p=repr(p).encode()
  h.update(struct.pack('<Q',len(p)));h.update(p)

def curve(o):
 if not(o and o.animation_data and o.animation_data.action):return ()
 return tuple((c.data_path,c.array_index,c.extrapolation,tuple((tuple(q.co),q.interpolation,q.easing,q.handle_left_type,q.handle_right_type,tuple(q.handle_left),tuple(q.handle_right),q.back,q.amplitude,q.period)for q in c.keyframe_points))for c in sorted(o.animation_data.action.fcurves,key=lambda c:(c.data_path,c.array_index)))

def static():
 H=[hashlib.sha256()for _ in range(4)];O,C,G,M=H
 add(O, sorted((c.name,c.hide_render,c.hide_viewport,sorted(o.name for o in c.objects),sorted(x.name for x in c.children))for c in D.collections))
 eg={x.name for x in D.collections[COLLECTION].objects}
 for o in sorted(D.objects,key=lambda o:o.name):
  add(O,o.name,o.type,o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,sorted(c.name for c in o.users_collection),curve(o))
  if o.type=='CAMERA':
   d=o.data;add(C,o.name,d.name,d.type,d.lens,d.sensor_width,d.sensor_height,d.shift_x,d.shift_y,d.clip_start,d.clip_end,d.dof.use_dof,d.dof.aperture_fstop,d.dof.focus_distance,curve(d))
  if o.type!='MESH':continue
  m=o.data
  add(O,m.name,arr(m.vertices,'co',3).tobytes(),arr(m.loops,'vertex_index',1,'i').tobytes(),arr(m.polygons,'material_index',1,'i').tobytes(),[q.name if q else None for q in m.materials])
  for a in sorted(m.attributes,key=lambda a:a.name):
   if o.name in eg and a.name in (SHIFT,LAG):continue
   kk={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'INT':('value',1,'i'),
       'BOOLEAN':('value',1,'?'),'FLOAT_COLOR':('color',4,'f'),'BYTE_COLOR':('color',4,'f')}.get(a.data_type)
   add(O,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*kk).tobytes()if kk else b'')
  for x in o.modifiers:
   if o.name in eg and x.name==MOD:continue
   add(O,x.name,x.type,x.show_render,x.show_viewport)
   if x.type=='LATTICE':add(O,x.strength,x.object.name)
   if x.type=='SUBSURF':add(O,x.levels,x.render_levels,x.subdivision_type)
   if x.type=='NODES' and x.node_group:add(O,x.node_group.name)
  if m.shape_keys:
   k=m.shape_keys;add(G,k.name,curve(k))
   for q in k.key_blocks:add(G,q.name,q.interpolation,q.frame,arr(q.data,'co',3).tobytes())
 def typed(v):
  if isinstance(v,(str,bool,int,float,type(None))):return v
  if isinstance(v,bpy.types.ID):return(type(v).__name__,v.name)
  try:return tuple(float(x)for x in v)
  except (TypeError,ValueError):return type(v).__name__
 def node_tree(g,buffer):
  add(buffer,g.name,curve(g),
    sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links))
  for n in sorted(g.nodes,key=lambda n:n.name):
   add(buffer,n.name,n.type,n.label,[(a.identifier,typed(getattr(a,'default_value',None)))for a in n.inputs],
       [(a.identifier,typed(getattr(a,'default_value',None)))for a in n.outputs])
   if n.type=='VALTORGB':
    r=n.color_ramp;add(buffer,r.color_mode,r.interpolation,[(x.position,tuple(x.color))for x in r.elements])
 for g in sorted(D.node_groups,key=lambda g:g.name):
  if g.name!=MOD:node_tree(g,G)
 for m in sorted(D.materials,key=lambda m:m.name):
  if m.node_tree:node_tree(m.node_tree,M)
 add(C,S.camera.name,S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y,
   [(x.name,x.frame,x.camera.name if x.camera else None)for x in S.timeline_markers])
 return {k:v.hexdigest()for k,v in zip(('original_physical_sources','camera_lenses_and_marker_binding','original_shape_and_node_animation','original_material_graphs_and_animation'),H)}

def at(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()

def poses(dg):
 a=hashlib.sha256();count={};rows=[]
 for q in dg.object_instances:
  if not q.is_instance or q.parent is None:continue
  M=np.asarray(q.matrix_world,'f');n=q.parent.original.name
  if abs(float(np.linalg.det(M[:3,:3])))<=1e-12:continue
  rows.append((n,q.object.original.name,tuple(q.persistent_id),M.tobytes()));count[n]=count.get(n,0)+1
 for p in sorted(rows):add(a,*p)
 return dict(exact_original_visible_instances=a.hexdigest(),by_original_bank=dict(sorted(count.items())))

def original_clock(dg):
 return D.node_groups[ORIGINAL_CLOCK].evaluated_get(dg).nodes['Value'].outputs[0].default_value

def native(o,dg):
 a=o.evaluated_get(dg).data
 assert len(a.vertices)==len(o.data.vertices),(o.name,len(a.vertices),len(o.data.vertices))
 return arr(a.vertices,'co',3).astype('d')

def native_controls(frames,physical,changed=None):
 objects=sorted(D.collections[COLLECTION].objects,key=lambda o:o.name)
 for o in objects:
  for m in o.modifiers:
   if m.type=='SUBSURF':m.show_viewport=False
 data={}; matrices={}
 for f in sorted(set(frames)|set(physical)):
  dg=at(f)
  if f in physical:matrices[f]=poses(dg)
  if f in frames:
   pn=original_clock(dg)
   if changed:assert abs(pn-changed.evaluated_get(dg).nodes['Value'].outputs[0].default_value)<2e-7,(f,pn)
   data[f]=(pn,{o.name:native(o,dg)for o in objects})
  print('NATIVE READBACK',f,'same donor pose census' if f in physical else '',flush=True)
 return data,matrices

def measurements(old,new,original_maps):
 result=[]
 for f,(phase,a) in old.items():
  pn,b=new[f];assert pn==phase,(f,pn,phase)
  maxres=anchor=join=0.;nr=0;retract=[];sz=0
  for name,(dist,lag,rows) in original_maps.items():
   D=b[name]-a[name];size=np.linalg.norm(D,axis=1)
   sz+=int(np.count_nonzero(size>=2e-8));v=(D-dist*ease((phase-lag-.089)/.085)[:,None]);e=float(np.max(np.linalg.norm(v,axis=1)))
   maxres=max(maxres,e)
   for x in rows:
    r0=x['visibly_anchored_proximal_ring'];r1=x['distal_ring_joins_same_cup'];k=x['head0'];sh=x['unchanged_common_stalk_vertices'];nr+=1
    anchor=max(anchor,float(np.max(size[r0+sh])))
    join=max(join,float(np.max(np.linalg.norm(D[r1]-D[k],axis=1))))
    p0=a[name];p1=b[name]
    endpoint=lambda p:float(np.linalg.norm(p[r1].mean(0)-p[r0].mean(0)))
    retract.append((endpoint(p0)-endpoint(p1))*1e3)
  assert maxres<3e-7 and anchor==0 and join<3e-7,(f,maxres,anchor,join)
  assert min(retract)>=-3e-5
  if phase>=.1825:assert not sz and min(retract)==max(retract)==0.,(f,phase,sz,retract)
  result.append(dict(frame=f,calendar_phase=phase,examined_identical_original_florets=nr,
    moved_original_template_vertices=sz,stalk_retraction_mm_quantiles=np.quantile(retract,[0.,.1,.5,.9,1.]).tolist(),
    proximal_tip_shift_error_m=anchor,max_attached_head_to_distal_ring_delta_m=join,max_measured_vs_native_field_m=maxres))
 return result

def ease(x):
 u=np.clip(x,0.,1.);return 1-u**3*(u*(u*6-15)+10)
if __name__=='__main__':
 mode,*args=sys.argv[sys.argv.index('--')+1:];cc=Path(bpy.data.filepath);sig=sha(cc)
 if mode=='pilot':old=cc;dst=Path(args[0]);assert BASE[old.name]==sig;part='old';author()
 else:
  old,dst,build=map(Path,args[:3]);part=args[3];k=json.loads(build.read_text());assert k['sha256']==sig and k['previous_sha256']==sha(old)
 assert not dst.exists()
 newgroup=D.node_groups[MOD];cf=curve(newgroup);oldcf=curve(D.node_groups[ORIGINAL_CLOCK]);assert cf==(oldcf[0],),(cf[0][:3],oldcf[0][:3]);assert len(cf[0][3])==30
 saved_frame=(S.frame_current,S.frame_subframe,S.camera.name)
 restricted={}
 for o in D.objects:
  mods=[x for x in o.modifiers if x.name==MOD]
  if not mods:
   if o.type=='MESH':assert SHIFT not in o.data.attributes and LAG not in o.data.attributes
   continue
  assert len(mods)==1 and mods[0].node_group==newgroup and o.type=='MESH'
  v,lag,rows,_=maps(o);F=arr(o.data.attributes['floral_vertex'].data,'value',1,'i')
  for row in rows:row['head0']=int(np.flatnonzero(F//100==row['original_floret_storage_id'])[0])
  assert np.array_equal(v.astype('f'),arr(o.data.attributes[SHIFT].data,'vector',3)) and np.array_equal(lag.astype('f'),arr(o.data.attributes[LAG].data,'value'))
  restricted[o.name]=(v,lag,rows)
 assert set(restricted)=={o.name for o in D.collections[COLLECTION].objects}
 now=static();nc,npose=native_controls(GROUPS[part],PHYSICAL[part],newgroup)
 bpy.ops.wm.open_mainfile(filepath=str(old.resolve()),load_ui=False,use_scripts=False);D=bpy.data;S=bpy.context.scene
 assert MOD not in D.node_groups and saved_frame==(S.frame_current,S.frame_subframe,S.camera.name)
 before=static();assert before==now,(before,now)
 prev,ppose=native_controls(GROUPS[part],PHYSICAL[part]);assert ppose==npose,[(f,PHASES[f])for f in ppose if ppose[f]!=npose[f]]
 x=measurements(prev,nc,restricted)
 assert any(z['moved_original_template_vertices']for z in x)
 out=dict(is_unsaved_trial=mode=='pilot',exact_body_sha256=sig,exact_previous_sha256=sha(old),only_new_native_template_names=sorted(restricted),original_studio_or_profile_framing_and_organ_motion_identical=now,
  exact_native_pose_readback=[dict(frame=f,phase=PHASES[f],**v)for f,v in npose.items()],native_pedicel_readback=x)
 dst.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print('EXACT ORIGINAL DONOR POSE',part,len(npose),'plus checked stalk frames',len(x),flush=True)
