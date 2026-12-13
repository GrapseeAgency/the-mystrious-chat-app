"""Read back two saved projects without executing embedded Python or writing to either."""
import bpy,sys,numpy as np,json,hashlib
from mathutils import Vector as V
from pathlib import Path
S=bpy.context.scene;D=bpy.data;native=Path(bpy.data.filepath)
args=sys.argv[sys.argv.index('--')+1:]
base=Path(args[0]).resolve();dest=Path(args[1]).resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native_digest():
 W={o.name:o for o in D.collections['01 Woody organs'].objects}
 h=hashlib.sha256();kc=0;count=0
 for n,o in sorted(W.items()):
  assert o['persistent_id']==n and tuple(o.scale)==(1,1,1)
  h.update(n.encode()+b'\0')
  for k in o.data.shape_keys.key_blocks:
   a=np.zeros(len(k.data)*3,'f');k.data.foreach_get('co',a);assert np.all(np.isfinite(a))
   h.update(k.name.encode()+b'\0'+a.astype('<f4').tobytes())
   kc+=1;count+=len(k.data)
 return dict(member_count=len(W),keys=kc,positions=count,digest=h.hexdigest())
assert S['continued_from']==sha(base) and not D.libraries and S['archive_revision'].startswith('48bee8e8')
out={'archive':S['archive_revision'],'native':native.name,'sha256':sha(native),'source_sha256':sha(base),'external_libraries':0,'blender':bpy.app.version_string,'frame_range':[S.frame_start,S.frame_end],'source_wood':native_digest()}
assert out['source_wood']['member_count']==1503
fans=list(D.collections['06 | Sweeping lateral fans'].objects)
def vecs(o,g):
 data=o.evaluated_get(g).data.vertices;v=np.zeros(3*len(data),'f')
 data.foreach_get('co',v);return v.reshape(-1,3)
# Compare the basal ring centroid to the exact station of each support.
lines=[(o,json.loads(o['axis_table']))for o in fans]
axes=0;reports=[]
for f in range(130,375):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 err=[];collars=[]
 for o,table in lines:
  v=vecs(o,g);parentel=vecs(D.objects[o['parent_id']],g)
  # The cage ring on the original source, before optional surface smoothing.
  head=D.objects[o['parent_id']].data.shape_keys.key_blocks[-1].data
  head=np.array([x.co[:]for x in head[:48]]).reshape(8,6,3).mean(1)
  begin=table[0][0]
  for i,base_ix,n,ll,parent,slot,born,duration in table:
   if f<born:continue
   if parent<0:pad=head[slot]
   else:
    _,pp,ww,_,_,_,_,_=table[parent-begin];pos=pp+slot*ww;pad=v[pos:pos+ww].mean(0)
   ctr=v[base_ix:base_ix+n].mean(0);dist=float(np.linalg.norm(ctr-pad))
   err.append(dist)
   if parent<0:collars.append(dist)
 reports.append(dict(frame=f,active=len(err),max_ring_delta_mm=round(1000*max(err,default=0),5)))
 if f%30==0:print('CONTACT',reports[-1],flush=True)
axes=sum(len(t)for _,t in lines)
out['laterals']={'fans':len(fans),'axes':axes,'comparisons':sum(a['active']for a in reports),'max_ring_delta_mm':max(a['max_ring_delta_mm']for a in reports),'frames_checked':[130,374],'details':reports}
print('LATEST',out['laterals']['max_ring_delta_mm'],flush=True)
# Sample cameras and count evaluated geometry, not static collection contents.
whole=S.camera
track=D.objects['Yoshino | growing leader']
def season(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 clusters=buds=flowers=leaves=petals=0
 pts=[];templ={};data=[]
 for inst in g.object_instances:
  k=inst.object;n=k.name
  if not inst.is_instance:
   if k.type!='MESH' or n=='Neutral matte ground' or not k.data.polygons or max(k.dimensions)<1.e-5:continue
   # Use actual wood points on the broad, curved fans, not their full axis-aligned enclosing boxes.
   if n.startswith('Fan '):
    v=np.empty(len(k.data.vertices)*3,'f');k.data.vertices.foreach_get('co',v)
    v=v.reshape(-1,3);pts.extend(v[::3]);continue
   pts.extend([tuple(inst.matrix_world@V(x))for x in k.bound_box]);continue
  if n.startswith('Cluster'):clusters+=1;flowers+=int(n.split('|')[1].split()[0])
  if n.startswith('Closed'):buds+=1
  if n.startswith('Blade'):leaves+=1
  if n.startswith('Loose'):petals+=1
  if n not in templ:
   box=np.array(k.bound_box);hi=box.max(0);lo=box.min(0);templ[n]=(len(templ),.5*(hi+lo),.5*(hi-lo))
  data.append([templ[n][0],*[x for row in list(inst.matrix_world)[:3]for x in row]])
 p=np.asarray(pts)
 if data:
  t=np.asarray(data);m=t[:,1:].reshape(-1,3,4);i=t[:,0].astype('i')
  centers=np.asarray([v[1]for v in templ.values()])[i];radii=np.asarray([v[2]for v in templ.values()])[i]
 limits=[]
 for c in [whole,track]:
  A=np.asarray(c.matrix_world.inverted());span=c.data.ortho_scale;world=p@A[:3,:3].T+A[:3,3]
  lo=world.min(0);hi=world.max(0)
  if data:
   trans=A[:3,:3]@m;trans[:,:,3]+=A[:3,3]
   mid=(trans[:,:,:3]*centers[:,None,:]).sum(axis=2)+trans[:,:,3]
   r=(np.abs(trans[:,:,:3])*radii[:,None,:]).sum(axis=2)
   lo=np.minimum(lo,(mid-r).min(0));hi=np.maximum(hi,(mid+r).max(0))
  limits.append([round(float(x),5)for x in [.5+lo[0]/span*6/5,.5-hi[1]/span,.5-hi[0]/span*6/5,.5+lo[1]/span]])
 return dict(frame=f,clusters=clusters,flowers=flowers,leaf_instances=leaves,buds=buds,petals=petals,whole_ltrb=limits[0],tracked_ltrb=limits[1])
out['season']=[]
for f in [1,13,25,37,49,61,73,85,100,111,126,149,173,195,221,245,261,282,304,322,349,373,385,402,421,440,451,461,481,514,557,580,598,610,620,625,626,644,658,681,703,727,760]:
 a=season(f);out['season'].append(a);print('SEASON',a,flush=True)
out['full_view_minimum_padding_fraction']=min(min(x['whole_ltrb'])for x in out['season'])
out['limits']='The direct comparison covers original wood shape-key coordinates. Fan attachments compare growth-ring centres against support axes, not surface-normal continuity, watertightness or free-space collision. Season counts include instanced templates even where occluded. Fit uses sampled fan vertices, original wood boxes and conservative organ boxes, not visible pixels. Tracking crops the ground when young. Profile is deliberately cropped. No device test.'
bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
D=bpy.data;out['prior_wood']=native_digest();out['same_wood_coordinates']=out['prior_wood']==out['source_wood']
dest.write_text(json.dumps(out,indent=2));assert out['same_wood_coordinates'] and sha(native)==out['sha256']and sha(base)==out['source_sha256']
print('PASS',out['source_wood'],out['full_view_minimum_padding_fraction'])
