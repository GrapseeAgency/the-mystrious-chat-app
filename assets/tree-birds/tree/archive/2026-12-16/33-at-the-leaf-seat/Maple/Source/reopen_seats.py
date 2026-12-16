"""Reopen native copy, compare live seats and original dry organs at real scene poses."""
from pathlib import Path
import bpy,numpy as np,hashlib,json,sys
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from leaf_seat import NS,BASE,OLD,DRY
pred,out=map(Path,sys.argv[sys.argv.index('--')+1:])
D=bpy.data;W=bpy.context.window;Z=Path(D.filepath)
H0=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
assert H0(pred)==BASE
out_sha=H0(Z);r=json.loads(D.texts[NS+'Native ledger'].as_string())
assert D.texts[NS+'leaf_seat.py'].as_string().rstrip()==(H/'leaf_seat.py').read_text().rstrip()
assert not bpy.utils.blend_paths(absolute=False,packed=False)
def fc(a):
 if not a:return ()
 return [(x.data_path,x.array_index,[(list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation)for p in x.keyframe_points])for x in a.fcurves]
def field(w):
 if w.is_linked:
  q=w.links[0];return [q.from_node.name,q.from_socket.identifier]
 p=getattr(w,'default_value',None)
 if hasattr(p,'name'):return p.name
 if isinstance(p,(int,float,bool,str,type(None))):return p
 try:return list(p)
 except TypeError:return str(p)
def gn(g):
 return [(x.name,x.bl_idname,getattr(x,'operation',None),x.mute,[(k.identifier,field(k))for k in x.inputs if k.enabled])for x in sorted(g.nodes,key=lambda a:a.name)]
def plate():
 ret={}
 for s in D.scenes:
  cams=[]
  for o in sorted((q for q in s.objects if q.type=='CAMERA'),key=lambda x:x.name):
   k=o.data
   cams.append((o.name,o.parent.name if o.parent else None,list(o.location),list(o.rotation_euler),list(o.rotation_quaternion),k.type,k.lens,k.ortho_scale,
     k.dof.use_dof,k.dof.focus_distance,k.dof.aperture_fstop,k.shift_x,k.shift_y,fc(o.animation_data.action if o.animation_data else None),fc(k.animation_data.action if k.animation_data else None)))
  v=s.render
  tracks=([(x.scene.name,x.scene_camera.name,x.frame_final_start,x.frame_final_end)for x in s.sequence_editor.sequences]if s.sequence_editor else [])
  ret[s.name]=(s.frame_start,s.frame_end,s.frame_current,v.resolution_x,v.resolution_y,v.resolution_percentage, cams, tracks,[(w.name,w.use)for w in s.view_layers])
 return ret
def outside():
 include=(OLD,DRY,'Windrows | memory of the last leaf','Acer | keep dormant buds only on live axes','Maple | A Quieter Fall · Retimed leaf flight 01','Maple | A Quieter Fall · Retimed leaf flight 02')
 return {k:gn(D.node_groups[k])for k in include}
Cam=plate();Graphs=outside()
S=D.scenes.new('LEAF SEAT | transient dependency-light native tissue gauge')
W.scene=S
def array(M,k):
 a=M.attributes[k];n=3 if a.data_type=='FLOAT_VECTOR'else 1;fld='vector'if n==3 else'value'
 x=np.empty(n*len(a.data),dtype='f');a.data.foreach_get(fld,x)
 return x.reshape(-1,3)if n==3 else x
def inspect(o):
 g=bpy.context.evaluated_depsgraph_get();z=o.evaluated_get(g);m=z.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 index=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',index)
 mats=tuple(a.name if a else None for a in m.materials)
 codes=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',codes)
 return dict(v=x.reshape(-1,3),ix=index,mats=mats,codes=codes,fibre=array(m,'bl_fibre'),other=array(m,'sv_bands'),calendar=array(m,'seat_local_annual')if 'seat_local_annual'in m.attributes else None)
def add(o,g,tag):
 a=o.copy();a.name=tag;S.collection.objects.link(a)
 assert a.modifiers[-1].type=='NODES';a.modifiers[-1].node_group=g
 return a
original=D.node_groups[OLD];candidate=D.node_groups[r['new_group']]
rows=[];name_map={}
for k in r['objects']:
 o=D.objects[k];P0=add(o,original,'Witness old '+k);Q=add(o,candidate,'Witness changed '+k)
 rows.append((k,P0,Q))
DryGroup=D.node_groups[DRY]
dry0=next(q for q in D.collections['21 | In the litter · nineteen folded fans'].objects if q.type=='MESH')
d1=add(dry0,DryGroup,'Unmodified dry witness')
times=(1,4,19,174,210,760,1799,2612,2930,2981,3004,3029,3039,3098)
results=[];pts=0;mx=0.;site_max=0.;center_max=0.;blade_max=0.;thick_ratio=0.;drys={}
for f in times:
 S.frame_set(f)
 dr=inspect(d1);drys[f]=[hashlib.sha256(dr['v'].tobytes()).hexdigest(),hashlib.sha256(dr['ix'].tobytes()).hexdigest(),list(dr['mats'])]
 e0=(f+51)%180
 frame=[]
 for key,o,n in rows:
  a,b=inspect(o),inspect(n)
  assert np.array_equal(a['ix'],b['ix'])and np.array_equal(a['fibre'],b['fibre'])and np.array_equal(a['other'],b['other']),(f,key)
  mask=np.linalg.norm(a['fibre'][:,:2],axis=1)>.8; assert mask.sum()==152
  assert b['calendar'] is not None and np.allclose(b['calendar'][mask],e0,atol=.000001)
  ends=mask&((a['fibre'][:,2]<.001)|(a['fibre'][:,2]>.999))
  delta=np.linalg.norm(a['v']-b['v'],axis=1)
  assert delta[~mask].max()==0. and delta[ends].max()==0.,(f,key,delta[~mask].max(),delta[ends].max())
  assert np.array_equal(a['fibre'][ends],b['fibre'][ends])
  tone=[b['mats'][i]for i in set(b['codes'])]
  assert all(k in tone for k in r['materials']),(key,tone)
  av=a['v'][mask].reshape(19,8,3).astype('d');bv=b['v'][mask].reshape(19,8,3).astype('d')
  ct=av.mean(axis=1);cb=bv.mean(axis=1)
  c=float(np.linalg.norm(ct-cb,axis=1).max())
  rad0=np.linalg.norm(av-ct[:,None,:],axis=2).mean(axis=1)
  rad1=np.linalg.norm(bv-cb[:,None,:],axis=2).mean(axis=1)
  thick=float((rad1/rad0).max());assert 1.36<thick<1.47,(f,key,thick)
  assert c<.00000035 and len(delta[delta>0.])>45,(f,key,c)
  mx=max(mx,float(delta.max()))
  site_max=max(site_max,float(delta[ends].max()));center_max=max(center_max,c);blade_max=max(blade_max,float(delta[~mask].max()))
  thick_ratio=max(thick_ratio,thick);pts+=len(delta)
  frame.append((key,len(delta),int(np.count_nonzero(delta)),float(delta.max()),c))
 results.append((f,frame))
 if f in (1,1799,2981,3039,3098):print('LEAF SEAT NATIVE',f,len(rows),pts,mx,center_max,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(pred.resolve()),load_ui=False,use_scripts=False)
assert plate()==Cam and outside()==Graphs
S=D.scenes.new('LEAF SEAT | previous dry witness');W.scene=S
dry0=next(q for q in D.collections['21 | In the litter · nineteen folded fans'].objects if q.type=='MESH')
dry=add(dry0,D.node_groups[DRY],'Exact previous dry witness')
for f in times:
 S.frame_set(f);q=inspect(dry)
 assert [hashlib.sha256(q['v'].tobytes()).hexdigest(),hashlib.sha256(q['ix'].tobytes()).hexdigest(),list(q['mats'])]==drys[f]
receipt=dict(parent_sha256=BASE,output_sha256=out_sha,original_camera_registrations=sum(len(v[6])for v in Cam.values()),
 untouched_original_groups=list(Graphs),same_scene_strips=True,same_original_view_layers=True,variant_count=len(rows),dates=list(times),
 dry_witness_unchanged_dates=len(times),original_living_template_vertex_date_observations=pts,max_template_seat_delta=site_max,max_template_centre_delta=center_max,
 max_lamina_delta=blade_max,max_template_near_seat_only_delta=mx,max_original_radius_ratio=thick_ratio,
 coordinate_note='Coordinates in normalized leaf-template space (before original canopy instance scale). These are native unsaved fixture meshes from the exact reopened work. The matched lens evidence separately shows foliage attached to actual tree instances.',
 measurements=results)
out.write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
print('LEAF SEAT EXACT NATIVE PASS',len(rows),pts,len(times),receipt['original_camera_registrations'],mx,center_max,site_max,blade_max,flush=True)
