"""Stock editable readback. Repeat selected local comparisons without Awase."""
import bpy,numpy as np,os,json,hashlib,math,re
from pathlib import Path
from collections import defaultdict,Counter
D=bpy.data;S=bpy.context.scene
PARENT='2a9f0d26be36554b730f44b9b0866e9eed573cf38da9250880cf1e16697d1d48'
with open(D.filepath,'rb')as f: master=hashlib.file_digest(f,'sha256').hexdigest()
assert S.name.startswith('Awase •')and master!=PARENT
R=json.loads(Path(os.environ.get('AUTHOR','tmp/awase-author.json')).read_text())
L=('Training','First adult spring','Next adult spring')
MOD=R['modifier'];ATTR=R['attribute']
N=D.node_groups[MOD]
def pack(x,key,dims):
 a=np.empty((len(x),dims),'f');x.foreach_get(key,a.ravel());return a
acts={o.name:o for o in S.objects if MOD in o.modifiers}
assert len(acts)==R['actors'] and acts.keys()==R['edits'].keys()
A={n:R['edits'][n] for n in acts}
exacts=0;sum_protected=0; cc=Counter();catalog=Counter()
for n,o in acts.items():
 a=A[n];m=o.modifiers[0]
 assert m==o.modifiers[MOD] and m.node_group==N and m.show_render and m.show_viewport
 assert 'Ibuki attachment intervals'not in o and 'Nokori · real first autumn donor'not in o
 C=o.data.color_attributes[ATTR]; assert C.data_type=='BYTE_COLOR' and C.domain=='POINT'
 q=pack(C.data,'color',4)
 assert len(q)==a['vertices'] and np.count_nonzero(q[:,3]>.10)==a['affected_vertices']
 assert (q[:a['rachis_vertices'],3]==0).all()
 assert 'Full form' in o.data.shape_keys.key_blocks
 assert (o.parent.name if o.parent else None)==a['support']
 for j,k in enumerate(L):
  x,y=a['windows'].get(k,(5000,40))[:2]
  assert abs(m[R['sockets'][j*2]]-x)<0.0003 and abs(m[R['sockets'][j*2+1]]-y)<.0001
  if k in a['windows']:cc[k]+=1
  exacts+=1
 sum_protected+=a['rachis_vertices'];catalog[a['leaflet_count']]+=1
assert dict(cc)==R['counts']
# Deterministic sample late and early position on each of all six trained arm
# groups, in each phase. Include one originally ambiguous inner arm station.
spec=defaultdict(list)
for n,a in A.items():
 m=re.search(r'arm([0-5])',n)
 if not m:continue
 for l,q in a['windows'].items():spec[(l,int(m.group(1)))].append((n,q))
W={}
for (l,arm),v in sorted(spec.items()):
 v=sorted(v,key=lambda z:z[1][0]); n,q=v[(len(v)*3)//7];W[(l,arm)]=(acts[n],q)
assert len(W)==18
cams={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
assert len(cams)==4 and all(c.data.type=='ORTHO'for c in cams.values())
use={o for o,q in W.values()}
use|=set(cams.values())
for o in list(use):
 p=o.parent
 while p:use.add(p);p=p.parent
 for c in o.constraints:
  if getattr(c,'target',None):use.add(c.target)
D.batch_remove(ids=[o for o in D.objects if o not in use]);D.orphans_purge(do_recursive=True)
def time(f):
 j=math.floor(f);S.frame_set(j,subframe=f-j)
def ev(o):
 bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 e=o.evaluated_get(d)
 M=np.array(e.matrix_world,dtype='d')
 a=pack(e.data.vertices,'co',3)
 return a,M,bool(e.hide_render),tuple(e.scale)
def change(o,b):
 m=o.modifiers[MOD];m.show_viewport=b;o.update_tag()
def project(c,xyz):
 M=np.asarray(c.matrix_world.inverted());v=xyz@M[:2,:3].T+M[:2,3]
 hh=float(c.data.ortho_scale);bb=hh*float(c['Width'])/float(c['Height'])
 x=v[:,0]/bb+.5;y=.5-v[:,1]/hh
 m=float(min(x.min(),y.min(),1-x.max(),1-y.max())); return m
G=[]
for (l,arm),(o,(a,d,e,orig))in sorted(W.items()):
 print(l,arm,o.name,flush=True)
 def clip(array,C):
  return array@C[:3,:3].T+C[:3,3]
 M=o.modifiers[MOD];before=[(j,j.show_viewport)for j in o.modifiers if j!=M]
 for j,_ in before:j.show_viewport=False
 src=R['edits'][o.name];start=src['rachis_vertices'];n=src['leaflet_count']
 V=pack(o.data.color_attributes[ATTR].data,'color',4)
 B=pack(o.data.shape_keys.key_blocks['Full form'].data,'co',3)-pack(o.data.shape_keys.key_blocks['Folded primordium'].data,'co',3)
 active=[];snap=[]
 for u in (-.01,.22,.37,.5,.65,.8,1.01):
  t=a+d*u;time(t);change(o,False);v0,C0,h0,z0=ev(o);change(o,True);v1,C1,h1,z1=ev(o)
  assert len(v0)==len(v1)==src['vertices'] and np.array_equal(C0,C1)and z0==z1 and h0==h1
  assert np.array_equal(v0[V[:,3]<=.1],v1[V[:,3]<=.1]) and np.array_equal(v0[:start],v1[:start])
  mm=np.linalg.norm((v1-v0)@C1[:3,:3].T,axis=1)*1000.
  ext=float(mm.max());sign=((v1-v0)*B).sum(axis=1)
  v=int(V[:,3].argmax())
  near=float(np.percentile(sign[(V[:,3]>.1)&(V[:,3]<.43)],80))
  far=float(np.percentile(sign[V[:,3]>.77],20))
  if u<0 or u>1:assert ext==0.
  else:
   assert near>0 and far<0 and ext>.05 and ext<22,(l,arm,u,near,far,ext)
   active.append(ext)
  old_values={k:project(c,clip(v0,C0))for k,c in cams.items()}
  values={k:project(c,clip(v1,C1))for k,c in cams.items()}
  assert not any(old_values[k]>0. and values[k]<=0. for k in cams),(l,arm,t,old_values,values)
  snap.append(dict(frame=round(t,6),relative_fraction=u,peak_world_mm=ext,basal_advance_fraction=near,distal_hold_fraction=far,
        hide_render=h1,unchanged_exact_root_vertices=start,same_world_transform=True,native_camera_inset=values,matched_prior_camera_inset=old_values))
 for j,v in before:j.show_viewport=v
 time(a+d*.5);change(o,False);b0,C0,_,_=ev(o);change(o,True);b1,C1,_,_=ev(o)
 assert len(b0)==len(b1) and np.array_equal(C0,C1)
 post=float(np.max(np.linalg.norm((b1-b0)@C1[:3,:3].T,axis=1))*1000.)
 assert .05<post<22
 # No seal if the authored add does not actually reach rendered-preview mesh.
 G.append(dict(phase=l,arm=arm,native_leaf=o.name,start=a,duration=d,native_frames=snap,final_modifier_stack_max_mm=post,
   peak_world_delta_mm=max(active)))
q=dict(parent_sha256=PARENT,master_sha256=master,exact_members=len(acts),exact_per_phase_windows=exacts,
      exact_native_rachis_vertices_in_every_stored_mask=sum_protected,ranks=dict(catalog),native_comparisons=sum(len(v['native_frames'])for v in G),
      actual_final_stack_checks=len(G),matched_four_camera_projection_checks=4*sum(len(v['native_frames'])for v in G),added_native_edge_crossings=0,worst_peak_mm=max(g['peak_world_delta_mm']for g in G),per_phase_and_arm=G,
      scope='Seven phases of geometry before/after per arm, original footage not replaced. Farther pair delayed while the nearer starts open. Exact cage root and enable endpoints. Not a global collision audit, a measured growth rate, distinct new years or phone-app footage.')
Path('tmp/awase-readback.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print('STOCK AWASE VERIFIED',q['exact_members'],q['native_comparisons'],q['worst_peak_mm'],flush=True)
