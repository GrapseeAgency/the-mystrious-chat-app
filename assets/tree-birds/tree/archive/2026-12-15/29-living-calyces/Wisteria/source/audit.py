import bpy,math,sys,json,numpy as np,os,hashlib
from pathlib import Path
D=bpy.data;sc=bpy.context.scene;plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'));archive=next(k for k in D.collections if k.name.startswith('90  /'))
assert len(archive.all_objects)==3103
released=[o for o in sc.objects if 'Grain · mother' in o or 'Grain · husk' in o or 'Nodo · fruit'in o];active=[o for o in plant.all_objects if o.type=='MESH'];cams=[o for o in D.objects if o.type=='CAMERA' and o.name[:2] in ['20','21','22']]
assert len(cams)==3
assert len({o['V10'] for o in active if 'V10' in o})==3103
assert all(not c.animation_data and not c.data.animation_data and c.scale[:]==(1.,1.,1.) for c in cams)
assert all(abs(k-1)<1e-6 for o in D.objects if 'support pivot' in o.name for k in o.scale)
result={'version':bpy.app.version_string,'scene':sc.name,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'active_mesh_objects':len(active),'v10_objects':3103,'phone_cameras':{},'frames':{},'scope':'Offline profile, specimen and small preview. Reference-only UI geometry. Evaluated viewport control cages, native valve modifiers released seeds and retained stalk scars (render-only smoothing excluded), not a live app test.'}
result['adult_leaflet_range']=[min(o['Leaflets'] for o in active if 'Leaflets' in o),max(o['Leaflets'] for o in active if 'Leaflets' in o)]
result['source_blob']=sc['Source Git blob']
result['plant_objects']=len(plant.all_objects)
for c in cams:result['phone_cameras'][c.name]={k:c[k] for k in c.keys()}
frames=[1,7,17,27,34,44,53,63,69,72,77,88,93,99,110,116,121,127,130,137,146,150,155,163,170,178,185,190,195,201,211,221,230,239,245,252,257,265,269,273,280,284,291,295,301,309,318,327,334,341,352,360,372,379,384,392,399,410,425,440,456,471,489,504,518,524,525,526,527,528,539,560,575,590,599,624,644,661,676,685,691,704,715,726,735,744,747,752,758,765,774,786,801,832,886,904,911,920,927,934,942,950,961,978,1003,1018,1045,1084,1092]
frames=sorted(set(frames+[1,4,6,9,12,16,19,151,186,2,4,5,8,12,15,21,26,31,38,42,50,65,104,107,117,119,123,125,132,135,140,142,149,152,162,177,192,225,233,243,262,275,286,316,350,356,370,397,433]))
part=os.environ.get('FUSA_AUDIT_PART')
if part:
 from_idx,to_idx=map(int,part.split(':'));frames=frames[from_idx:to_idx]
 assert len(frames)==to_idx-from_idx
 result['ordinal_range']=[from_idx,to_idx]
I=np.array(sc.camera.matrix_world.inverted())
shifts={}
for c in cams:
 cn=np.array(c.matrix_world.inverted());assert np.max(np.abs(I[:3,:3]-cn[:3,:3]))<1e-5
 shifts[c.name]=cn[:2,3]-I[:2,3]
ref=next(c for c in cams if c.name.startswith('21'));aa,bb=shifts[ref.name];u=ref.data.ortho_scale/ref['Height']
arms=[D.objects['A · arm%d'%i] for i in range(6)]
laterals=[o for o in active if o.name.startswith('Training lateral')]
root_checks={}
for i in range(4):
 r=D.objects['A · root%d'%i]
 assert len(r.data.vertices)==864 and len(r.data.polygons)>0
 root_checks[r.name]=dict(sections=36,vertices_per_section=24,animated_keys=len(r.data.shape_keys.key_blocks)-1)
result['primary_roots']=root_checks
result['native_frame_range']=[sc.frame_start,sc.frame_end]
assert not list(D.libraries)
assert not [i.name for i in D.images if i.source=='FILE' and i.filepath and not i.packed_file]
core=D.objects['A · stem']
result['arm_births']=[round(next(p.co.x for p in o.animation_data.action.fcurves.find('hide_render').keyframe_points if p.co.y<.5),2) for o in arms]
owners={o:o.users_collection[0].name[:2] for o in active};owners.update({o:('seeds' if 'Grain · mother' in o else 'spent shells' if 'Grain · husk'in o else 'stalk scars') for o in released})
for f in frames:
 sc.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 parts=[];mask=[];counts={};pos=[];lo=np.array([np.inf]*3);hi=-lo
 for o in active+released:
  assert o.hide_viewport==o.hide_render,(o.name,f)
  if o.hide_render:continue
  if o.parent and o.parent.hide_render:raise RuntimeError(('hidden-parent',f,o.name))
  q=o.evaluated_get(dep);k=owners[o];counts[k]=counts.get(k,0)+1
  mat=np.array(q.matrix_world);T=I@mat
  T[2,:]=mat[2,:]
  n=len(q.data.vertices);v=np.empty(3*n,dtype='f')
  q.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
  xyz=v@T[:3,:3].T+T[:3,3]
  # The sweep occludes subsurface vertices; include all other vertices, even hidden by foliage.
  xyz=xyz[xyz[:,2]>.01798]
  if f in frames and len(xyz):
   x=(xyz[:,0]+aa)/u+376;y=741.5-(xyz[:,1]+bb)/u
   xx,yy=x.min(),y.min()
   overlap=(y<59)|((x>209)&(x<359)&(y>466)&(y<536))|((x>24)&(x<566)&(y>565)&(y<609))|((x>52)&(x<290)&(y>630)&(y<1307))
   if np.any(overlap): mask.append(o.name)
  if len(xyz):parts.append((o.name,round(float(xyz[:,0].min()),4),round(float(xyz[:,0].max()),4)));lo=np.minimum(lo,xyz.min(axis=0));hi=np.maximum(hi,xyz.max(axis=0))
 assert np.isfinite(lo).all() and np.isfinite(hi).all()
 fr={'visible_seeds':counts.pop('seeds',0),'visible_husks':counts.pop('spent shells',0),'visible_stalk_scars':counts.pop('stalk scars',0),'above_grade_m':round(float(hi[2]-.018),4),'width_m':round(float(hi[0]-lo[0]),4),'counts':counts,'insets':{}}
 for c in cams:
  h=c.data.ortho_scale;w=h*c['Width']/c['Height']
  dx,dy=shifts[c.name];bounds=[.5+(lo[0]+dx)/w,.5-(hi[1]+dy)/h,.5-(hi[0]+dx)/w,.5+(lo[1]+dy)/h]
  fr['insets'][c.name[:2]]=[round(float(x),5) for x in bounds]
 if f in frames:
  fr['text_box_vertex_hits']=mask
  if mask:print('MASK',f,len(mask),mask[:5])
 fr['crown_arms']=int(sum(not o.hide_render for o in arms)+int(not D.objects['A · Wisteria | Arm 2 shoulder'].hide_render))
 fr['training_laterals_before_cut']=int(sum(o['Emerge']<=f<o['Head back'] for o in laterals))
 fr['compound_leaves']=sum(not o.hide_render and 'Leaflets' in o for o in active)
 if f<527:
  mesh=core.evaluated_get(dep).data
  r=np.array([v.co[:] for v in mesh.vertices[4*24:5*24]])
  fr['primary_diameter_mm_at_84mm']=round(float(np.mean(np.linalg.norm(r-r.mean(axis=0),axis=1))*2000),3)
 else:
  vs=np.array([v.co[:] for v in core.data.vertices[4*24:5*24]])
  fr['primary_diameter_mm_at_84mm']=round(float(np.mean(np.linalg.norm(vs-vs.mean(axis=0),axis=1))*2000),3)
  fr['diameter_source']='retained full-form core at the switch to the joined root collar, excluding braids'
 lens=next(oo for oo in sc.objects if oo.name.startswith('25 ·'))
 C=np.array(lens.matrix_world.inverted());dx,dy=C[:2,3]-I[:2,3];h=lens.data.ortho_scale;w=h*768/1366
 fr['insets']['25']=[round(float(x),5) for x in [.5+(lo[0]+dx)/w,.5-(hi[1]+dy)/h,.5-(hi[0]+dx)/w,.5+(lo[1]+dy)/h]]
 if not all(min(v)>0 for v in fr['insets'].values()):print('CROP',f,fr['insets'],min(parts,key=lambda x:x[1]),max(parts,key=lambda x:x[2]),flush=True)

 if min(fr['insets']['21'])<.01:print('EDGE',f,min(parts,key=lambda item:item[1]),max(parts,key=lambda item:item[2]))
 result['frames'][str(f)]=fr;print('VIS',f,fr['above_grade_m'],counts.get('03',0),counts.get('04',0),counts.get('06',0),fr['insets']['21'],flush=True)
for c in cams:
  i=c.name[:2];minimum=np.min(np.array([fr['insets'][i] for fr in result['frames'].values()]),axis=0);result['phone_cameras'][c.name]['minimum_LTRB']=minimum.tolist()
  print('MIN',c.name,minimum)
dd=[float(fr['primary_diameter_mm_at_84mm']) for fr in result['frames'].values()]
assert all(x<=y+.001 for x,y in zip(dd,dd[1:])),dd
arms=[fr['crown_arms'] for fr in result['frames'].values()]
assert arms==sorted(arms),arms
if not part:
 assert set(arms)==set(range(7)) and arms==sorted(arms),arms
 assert result['frames']['163']['compound_leaves']==0
 assert result['frames']['726']['compound_leaves']==712
 assert result['frames']['726']['counts']['04']==179
 assert result['frames']['726']['text_box_vertex_hits']==[]
 assert result['frames']['978']['compound_leaves']==0
 assert result['frames']['1084']['compound_leaves']==720
assert min(min(v) for e in result['frames'].values() for v in e['insets'].values())>0, 'Out-of-frame geometry, see CROP' 
Path(os.environ.get('REPORT','verified.json')).write_text(json.dumps(result,indent=2))
