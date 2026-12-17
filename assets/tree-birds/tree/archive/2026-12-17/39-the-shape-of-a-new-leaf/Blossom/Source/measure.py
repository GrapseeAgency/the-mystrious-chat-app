"""Native leaf-width, original attachment and whole-plant flight/clock controls, in memory or reopened."""
import bpy,sys,math,hashlib,struct,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unfurl import BANKS, author, sha, BASE, tag, proto
D=bpy.data;S=bpy.context.scene
NATIVE_GROUPS={
 'seed-seats':[99.5,100,100.5],
 'seed':[1,8,22,47,60,63,66,67,79,92,96,99.5,100,100.5,103,108,116,127,144,165],
 'young':[173,199,205,209,225,233,382,410,414,419,429,457,479,487,547,697,727,734],
 'scaffold':[801,802,827,832,836,838,839.5,840,840.5,843,844,852,862,907,936,940,945,962,1222,1260,1269,1282],
 'orchard':[1326,1327,1354,1382,1398,1404,1407.5,1408,1408.5,1411,1414,1420,1430,1456,1490,1522,1545,1567],
 'return':[1568,1578,1591,1619,1623,1638.5,1639,1639.5,1644,1649,1652,1655,1660,1671,1688,1702],
 'pilot':[1,8,60,67,100,127,233,836,840,843,862,1398,1408,1420,1456,1545,1567,1591,1639,1649,1702],
}
WOOD=['TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08',
      'Nurse wood | annual extension and release','Renewal | wood retained over winter','Fan | clustered flowers',
      'Original young autumn leaves | Under the Young Wood']
def he(*z):
 h=hashlib.sha256();add(h,*z);return h.hexdigest()
def add(h,*z):
 for b in z:
  if not isinstance(b,bytes):b=repr(b).encode()
  h.update(struct.pack('<I',len(b)));h.update(b)
def arr(li,k,n=1,dt='f'):
 a=np.empty(len(li)*n,dtype=dt);li.foreach_get(k,a);return a.tobytes()
def curves(h,o):
 if not(o.animation_data and o.animation_data.action):return
 act=o.animation_data.action
 for c in sorted(act.fcurves,key=lambda c:(c.data_path,c.array_index)):
  add(h,c.data_path,c.array_index,c.extrapolation,[(q.interpolation,q.easing)for q in c.keyframe_points],
      *(arr(c.keyframe_points,k,2)for k in ('co','handle_left','handle_right')))
def raw():
 world,beams,shape,years=(hashlib.sha256()for _ in range(4));nv=nk=0
 for o in sorted(D.objects,key=lambda o:o.name):
  add(world,o.name,o.type,o.hide_render,o.parent.name if o.parent else None,sorted(c.name for c in o.users_collection),
      np.asarray(o.matrix_basis,'f').tobytes())
  curves(world,o)
  if o.type=='CAMERA':
   c=o.data;add(beams,o.name,c.type,c.lens,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y,c.clip_start,c.clip_end,
      c.dof.use_dof,c.dof.aperture_fstop,c.dof.focus_distance);curves(beams,c)
  if o.type!='MESH':continue
  m=o.data;nv+=len(m.vertices)
  add(world,m.name,arr(m.vertices,'co',3),arr(m.loops,'vertex_index',1,'i'),arr(m.polygons,'material_index',1,'i'),
    [x.name if x else None for x in m.materials])
  for a in sorted(m.attributes,key=lambda a:a.name):
   key={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'INT':('value',1,'i')}.get(a.data_type)
   add(world,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*key)if key else b'')
  for m0 in o.modifiers:
   add(world,m0.name,m0.type,m0.show_render,m0.show_viewport)
   if m0.type=='LATTICE':add(world,m0.strength,m0.object.name)
   if m0.type=='NODES'and m0.node_group:
    g=m0.node_group;n=g['original_breathing_leaf_bank']if g.name.startswith(tag)else g.name
    add(world,n);curves(years,g)
  if m.shape_keys:
   k=m.shape_keys
   curves(shape,k)
   for q in k.key_blocks:nk+=1;add(shape,q.name,q.frame,q.interpolation,arr(q.data,'co',3))
 add(beams,S.camera.name,S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y,
     [(x.name,x.frame,x.camera.name if x.camera else None)for x in S.timeline_markers])
 return dict(original_data_digest=world.hexdigest(),unchanged_cameras_digest=beams.hexdigest(),original_shapes_digest=shape.hexdigest(),
      original_annual_actions_digest=years.hexdigest(),mesh_vertices=nv,key_count=nk)
def graph_keeps():
 for n in BANKS:
  q=next(m.node_group for m in D.objects[n].modifiers if m.type=='NODES' and m.node_group)
  assert q.name.startswith(tag)
  old=D.node_groups[q['original_breathing_leaf_bank']]
  assert old.use_fake_user
  # Original graph's selection, geometry carrier, prototype variant and spatial pivot are left exactly connected.
  for s in ('Points','Selection','Instance','Instance Index','Rotation','Scale'):
   a=old.nodes['Instance on Points'].inputs[s];b=q.nodes['Instance on Points'].inputs[s]
   if s=='Points':
    assert len(b.links)==1 and b.links[0].from_node.label=='Carry one native opening field into each existing instance'
    b=b.links[0].from_node.inputs['Geometry']
   assert [(v.from_node.name,v.from_socket.identifier)for v in a.links]==[(v.from_node.name,v.from_socket.identifier)for v in b.links]
  assert old.nodes['Instance on Points'].inputs['Pick Instance'].default_value==q.nodes['Instance on Points'].inputs['Pick Instance'].default_value
  for v in ('Map Range.002','Map Range.004','Map Range.006','Map Range.007'):
   x=old.nodes[v];y=q.nodes[v]
   for a,b in zip(x.inputs,y.inputs):
    if not(a.enabled and hasattr(a,'default_value')):continue
    assert a.default_value==b.default_value
    assert [(v.from_node.name,v.from_socket.identifier)for v in a.links]==[(v.from_node.name,v.from_socket.identifier)for v in b.links]
 return bool(BANKS)
def snap(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 G=bpy.context.evaluated_depsgraph_get()
 wood=hashlib.sha256();elsewhere=hashlib.sha256()
 for n in WOOD:
  o=D.objects[n].evaluated_get(G);add(wood,n,arr(o.data.vertices,'co',3),np.asarray(o.matrix_world,'f').tobytes())
 others=[];banks=defaultdict(list)
 for q in G.object_instances:
  if not q.is_instance or not q.parent:continue
  p=q.parent.original.name;name=q.object.original.name
  M=q.matrix_world.copy()
  if p in BANKS:
   a=np.asarray(M,'f')
   if max(np.linalg.norm(a[:3,:3],axis=0))<1e-8:continue
   banks[p].append((name,tuple(q.persistent_id),a))
  elif abs(M.to_3x3().determinant())>1e-12:
   others.append((p,name,np.asarray(M,'f').tobytes()))
 for o in sorted(others):add(elsewhere,*o)
 variants={}
 for n,rows in banks.items():
  rows.sort(key=lambda t:(t[0],t[1]))
  keys=[(a,b)for a,b,c in rows];assert len(keys)==len(set(keys)),n
  variants[n]=(keys,np.stack([m for a,b,m in rows]))
 return dict(wood=wood.hexdigest(),others=elsewhere.hexdigest(),banks=variants)
def compare(f,p,q):
 assert p['wood']==q['wood'] and p['others']==q['others'],(f,'original wood, blossom, renewal/turf or nonselected moving parts drifted')
 assert p['banks'].keys()==q['banks'].keys(),(f,'leaf bank presence changed')
 cohorts={}
 for n in sorted(p['banks']):
  keys,A=p['banks'][n];other,B=q['banks'][n]
  assert keys==other,(f,n,'original site identity or count changed',len(keys),len(other))
  aa,bb=A[:,:3,:3].astype('d'),B[:,:3,:3].astype('d')
  basis_arr=np.asarray([PROTOTYPE_AXES[x]for x,_ in keys],dtype='d')
  aa=aa@basis_arr;bb=bb@basis_arr
  cis=np.linalg.norm(aa,axis=1);dos=np.linalg.norm(bb,axis=1);assert np.all(cis>0)
  width=dos[:,0]/cis[:,0]
  epslen=float(np.max(np.abs(dos[:,2]-cis[:,2])));epsdepth=float(np.max(np.abs(dos[:,1]-cis[:,1])))
  lr=float(np.max(abs(B[:,:3,3]-A[:,:3,3])))
  na=aa/cis[:,None,:];nb=bb/dos[:,None,:];cos=(np.sum(na*nb,axis=(1,2))-1.)*.5
  angle=np.degrees(np.arccos(np.clip(cos,-1,1)));ed=np.abs(B-A).max(axis=(1,2))
  c=width<.99999
  # Group resets on original annual phase; any nonzero change is before the original full blade.
  bounds=(f,n,float(np.min(width)),float(np.max(width)),lr,epslen,epsdepth,float(np.max(angle)),keys[int(np.argmin(width))][0])
  assert .44<float(np.min(width))<=1.00001 and float(np.max(width))<1.000004,bounds
  assert lr<=2e-6 and epslen<4e-6 and epsdepth<4e-6 and float(np.max(angle))<17.,(f,n,lr,epslen,epsdepth,float(np.max(angle)))
  assert int((angle>1e-3).sum())<=int(c.sum())+int((ed>0).sum()),(f,n,'rotation separate from opening')
  native_area_scale=np.multiply(cis[:,0],cis[:,2]);current_area_scale=np.multiply(dos[:,0],dos[:,2])
  above=A[:,2,3]>.08
  cohorts[n]=dict(original_visible_instances=len(keys),registered_narrower=int(c.sum()),
   common_anchor_delta_m=lr,long_axis_scale_delta=epslen,depth_axis_scale_delta=epsdepth,
   minimum_width_beside_original=float(np.min(width)),median_true_developing_width_ratio=float(np.median(width[c]))if int(c.sum())else 1.,
   max_native_posture_difference_deg=float(np.max(angle)),identical_matrices=int((ed==0.).sum()),
   original_attached_area_scale_proxy=float(native_area_scale[above].sum()),now_attached_area_scale_proxy=float(current_area_scale[above].sum()))
 result=dict(frame=f,exact_original_wood_nonselected_and_buds=True,banks=cohorts)
 print('LEAF NATIVE',f,sum(x['registered_narrower']for x in cohorts.values()),max([0.]+[x['max_native_posture_difference_deg']for x in cohorts.values()]),flush=True)
 return result
def true_seats(f,sample):
    """Register actual evaluated leaf pivots to the original geometry points BEFORE visibility filtering."""
    old_groups={};watch=[]
    names=sorted(PROTOTYPE_AXES);order={n:i for i,n in enumerate(names)}
    for n in sorted(sample['banks']):
        o=D.objects[n];m=next(m for m in o.modifiers if m.type=='NODES' and m.node_group);g=m.node_group
        if g not in old_groups:
            c=g.copy()
            live=c.nodes['Instance on Points'].inputs['Points']
            assert len(live.links)==1
            c.links.new(live.links[0].from_socket,c.nodes['Group Output'].inputs['Geometry'])
            old_groups[g]=c
        watch.append((o,m,g,old_groups[g]))
    S.frame_set(int(f),subframe=f-int(f))
    try:
        for o,m,g,c in watch:m.node_group=c
        S.frame_set(int(f),subframe=f-int(f))
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        found={}
        for o,m,g,c in watch:
            e=o.evaluated_get(dg);mesh=e.data
            assert len(mesh.vertices)==BANKS[o.name],(o.name,len(mesh.vertices))
            raw=np.frombuffer(arr(mesh.vertices,'co',3),dtype='f').reshape(-1,3).astype('d')
            z=np.asarray(e.matrix_world,'d');v=raw@z[:3,:3].T+z[:3,3]
            indices=np.frombuffer(arr(mesh.attributes['organ_index'].data,'value',1,'i'),dtype='i')%len(names)
            keys,M=sample['banks'][o.name];sub=defaultdict(list)
            for i,(n,k) in enumerate(keys):sub[n].append(i)
            out={};maximum=0.;unbound=ambiguous=0
            for n,items in sub.items():
                ids=np.flatnonzero(indices==order[n]);assert len(ids)
                tree=KDTree(len(ids))
                for j in ids:tree.insert(v[j],int(j))
                tree.balance()
                for k in items:
                    same=tree.find_range(Vector(M[k,:3,3]),2e-5)
                    if len(same)!=1:
                        if len(same)>1:ambiguous+=1
                        else:unbound+=1
                        continue
                    q,site,d=same[0]
                    out[k]=site;maximum=max(maximum,d)
            if len(set(out.values()))!=len(out):
                both=defaultdict(list)
                for k,site in out.items():both[site].append(k)
                ambiguous+=sum(len(v)for v in both.values()if len(v)>1)
                out={v[0]:k for k,v in both.items()if len(v)==1}
            small_stage=(99.5<=f<=100.5)
            if small_stage:
                # Several early template seats coincide exactly before the juvenile branch spreads.
                # Exclude each ambiguous donor from cross-time identity; count every excluded point.
                assert unbound==0 and len(out)+ambiguous==len(keys),(f,o.name,len(out),len(keys),ambiguous,unbound)
            else:assert len(out)>.9*len(keys),(f,o.name,len(out),len(keys),ambiguous,unbound)
            found[o.name]=dict(bindings=out,bound_count=len(out),maximum_anchor_to_donor_point_m=maximum,ambiguous=ambiguous,unbound=unbound)
        return found
    finally:
        for o,m,g,c in watch:m.node_group=g
        S.frame_set(int(f),subframe=f-int(f))
        bpy.context.view_layer.update()

def motion_tracks(parent,edited,stations,dates,chapter):
    tracks={}
    for n in BANKS:
        chosen={}
        for f in dates:
            if n not in parent[f]['banks']:break
            keys,A=parent[f]['banks'][n];editkeys,B=edited[f]['banks'][n];assert keys==editkeys
            bases=np.asarray([PROTOTYPE_AXES[x]for x,_ in keys],dtype='d')
            old=A[:,:3,:3].astype('d')@bases;new=B[:,:3,:3].astype('d')@bases
            w=np.linalg.norm(new[:,:,0],axis=1)/np.linalg.norm(old[:,:,0],axis=1)
            cos=np.sum(old[:,:,2]*new[:,:,2],axis=1)/(np.linalg.norm(old[:,:,2],axis=1)*np.linalg.norm(new[:,:,2],axis=1))
            d=np.degrees(np.arccos(np.clip(cos,-1.,1.)))
            sites=stations[f][n]['bindings']
            chosen[f]={site:(w[i],d[i])for i,site in sites.items() if w[i]<.99999}
        if len(chosen)!=len(dates):continue
        common=set.intersection(*(set(x)for x in chosen.values()))
        if not common:continue
        x=np.asarray([[chosen[f][k]for k in sorted(common)]for f in dates])
        steps=np.abs(np.diff(x,axis=0))
        # Same native stations, same origin, paired with the old pose at every actual half-frame.
        tracks[n]=dict(original_blades_followed=len(common),original_preselection_donor_binding_counts=[stations[f][n]['bound_count']for f in dates],
          original_coincident_donors_excluded_at_each_half_frame=[stations[f][n]['ambiguous']for f in dates],
          maximum_anchor_to_original_point_m=max(stations[f][n]['maximum_anchor_to_donor_point_m']for f in dates),median_width_ratio_at_each_half_frame=np.median(x[:,:,0],axis=1).tolist(),
          p95_width_ratio_change_per_half_frame=float(np.quantile(steps[:,:,0],.95)),p95_lift_change_degrees_per_half_frame=float(np.quantile(steps[:,:,1],.95)),
          largest_width_ratio_change_per_half_frame=float(np.max(steps[:,:,0])))
    assert sum(q['original_blades_followed']for q in tracks.values())>=(12 if chapter=='seed-seats'else 1),(chapter,'insufficient unambiguous true original leaves',tracks)
    assert all(q['largest_width_ratio_change_per_half_frame']<.36 for q in tracks.values()),(chapter,tracks)
    return dict(dates=dates,banks=tracks)
if __name__=='__main__':
 PROTOTYPE_AXES={v['name']:v['basis_xyz']for v in proto()}
 a=sys.argv[sys.argv.index('--')+1:];mode=a[0]
 if mode=='pilot':
  dst=Path(a[1]);chapter='pilot';frames=NATIVE_GROUPS[chapter];src=Path(D.filepath)
  original_sha=sha(src);assert original_sha==BASE[src.name]
  # Raw data integrity is tested in the independent saved-body comparisons, not before trying a pilot.
  original={f:snap(f)for f in frames};plan=author()
  graph_keeps()
  rows=[compare(f,original[f],snap(f))for f in frames]
  out=dict(input_sha=original_sha,native_unsaved_change=True,working_plan=plan,native_rows=rows)
 elif mode=='formal':
  older,built,dst,chapter=Path(a[1]),Path(a[2]),Path(a[3]),a[4]
  frames=NATIVE_GROUPS[chapter];r=json.loads(built.read_text());cur=Path(D.filepath);original_sha=sha(older);edit_sha=sha(cur)
  assert original_sha==r['input_sha256'] and edit_sha==r['output_sha256']
  current0=raw();assert graph_keeps()
  current={f:snap(f) for f in frames}
  bpy.ops.wm.open_mainfile(filepath=str(older.resolve()),load_ui=False,use_scripts=False);D=bpy.data;S=bpy.context.scene
  rawref=raw();assert rawref==current0,(rawref,current0)
  continuous={'seed':[99.5,100,100.5],'seed-seats':[99.5,100,100.5],'scaffold':[839.5,840,840.5],'orchard':[1407.5,1408,1408.5],'return':[1638.5,1639,1639.5]}.get(chapter,[])
  ret={};old_seats={};rows=[]
  for f in frames:
   before=snap(f);rows.append(compare(f,before,current[f]))
   if f in continuous:ret[f]=before;old_seats[f]=true_seats(f,before)
  motion=motion_tracks(ret,current,old_seats,continuous,chapter)if continuous else None
  season_lock={60,63,66,67,127,144,165,173,233,382,457,479,487,547,697,801,802,862,907,962,1222,1282,
    1326,1327,1354,1456,1490,1522,1545,1567,1568,1578,1591,1688,1702}
  for z in rows:
   if z['frame']in season_lock:
    assert all(x['identical_matrices']==x['original_visible_instances']for x in z['banks'].values()),(z['frame'],'original checked dormant, full leaf or seasonal flight changed')
  out=dict(input_sha=original_sha,edited_sha=edit_sha,chapter=chapter,unchanged_original_archived_data=rawref,temporal_leaf_tracks=motion,native_rows=rows)
 else:raise ValueError(mode)
 dst.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('NATIVE LEAF CHECK PASSED',mode,chapter,len(rows),flush=True)
