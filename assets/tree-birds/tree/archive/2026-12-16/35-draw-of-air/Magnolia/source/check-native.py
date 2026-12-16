"""Reopen both native scenes, check exact seat/outline/matrices and local distal response."""
import bpy,sys,json,hashlib,collections,math,numpy as np
from pathlib import Path
from mathutils import Vector
R=sys.argv[sys.argv.index('--')+1:];D,C=map(Path,R[:2]);tag=R[2]
quick=len(R)>3 and R[3]=='small'
M=D/'Magnolia-Draw-of-Air.blend';H=json.loads((D/'draw-of-air-authoring.json').read_text())
def sha(p):
 with open(p,'rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H['parent_SHA256'] and sha(M)==H['master_SHA256']
h=H['scopes'][tag];Q=json.loads((C/f'air-survey-{tag}.json').read_text());assert H['parent_SHA256']==Q['parent_sha']
young={r['object']:r for r in h['first_year']}
mature={r['alias']:dict(**r,emitter=o['emitter']) for o in h['older']for r in o['marked']}
fromtab={r['name']:r for r in Q['first_year']}
def arr(seq,k='co',n=3):
 a=np.empty(len(seq)*n,'<f4');seq.foreach_get(k,a);return a.reshape(-1,n)
def sc():
 s=next(x for x in bpy.data.scenes if x.name.startswith(tag));bpy.context.window.scene=s;return s
def ev(s,f):
 s.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def mod(o):
 return next(m for m in o.modifiers if m.type=='NODES'and m.node_group.nodes.get('Rooted to the branch'))
def probe(s,o):
 q=o.copy();M=mod(q);g=M.node_group.copy();M.node_group=g;s.collection.objects.link(q);q.hide_render=True
 root=g.nodes['Rooted to the branch'];n=g.nodes.new('GeometryNodeStoreNamedAttribute')
 n.domain='POINT';n.data_type='FLOAT';n.inputs['Name'].default_value='Draw original living station'
 g.links.new(root.inputs['Points'].links[0].from_socket,n.inputs[0]);g.links.new(root.inputs['Selection'].links[0].from_socket,n.inputs['Value'])
 g.links.new(n.outputs[0],next(x for x in g.nodes if x.type=='GROUP_OUTPUT').inputs[0])
 return q
def sorted_draws(g):
 count=collections.Counter()
 for it in g.object_instances:
  if not it.is_instance:continue
  d=it.object.name;n=it.parent.name;E=np.asarray(it.matrix_world,dtype='<f4')
  canonical=mature.get(d,{}).get('source_donor',d)
  count[(n,canonical,E.tobytes())]+=1
 return count
def brief(q):
 return {k:v for k,v in q.items()if k not in ('settings',)}
def compare_base(A,B,depth_limit,scope,W):
 assert A.shape==B.shape,scope
 assert np.array_equal(A[:,:2],B[:,:2]),scope
 lock=A[:,0]<=depth_limit
 assert np.array_equal(A[lock],B[lock]),scope
 diff=B-A
 delta=float(np.linalg.norm(diff@W[:3,:3].T,axis=1).max())*1000.
 assert math.isfinite(delta) and delta<18.,(scope,delta)
 return delta,int(np.count_nonzero(lock)),int(np.count_nonzero(np.max(abs(diff),axis=1)>1.e-9))
S=sc()
select=sorted(young.values(),key=lambda o:o['leaf'])
F={}
U={}
for a in (select[2:3] if quick else select):
 n=a['object'];f=a['source_open'];end=a['source_fall']
 for p in ([f+19,end+1] if quick else [f+1,f+7,f+15,f+23,min(end-23,f+33),end-11,end-8,end,end+4]):
  F.setdefault(p,[]).append(n)
for a in mature.values():
 f=a['source_first'];d=a['source_release']
 for p in ([f+12,d+1] if quick else [f-1,f+5,f+9,f+12,f+16,f+24,f+39,d-15,d-8,d-7,d,d+5]):
  U.setdefault(p,[]).append(a['alias'])
fw=sorted(F);fu=sorted(U)
objects={x['emitter']:S.objects[x['emitter']]for x in h['older']}
ps={k:probe(S,o)for k,o in objects.items()}
orig_y={}
orig_r={}
stock={}
for f in fw:
 dg=ev(S,f)
 for n in F[f]:
  old=S.objects[n].evaluated_get(dg)
  orig_y[(f,n)]=(arr(old.data.vertices),np.asarray(old.matrix_world,dtype='<f4'),bool(old.hide_render))
 print('early control',tag,f,flush=True)
for f in fu:
 dg=ev(S,f)
 for k in U[f]:
  a=mature[k];d=a['emitter'];i=a['raw_index'];e=ps[d].evaluated_get(dg)
  a0=arr(e.data.attributes['Draw original living station'].data,'value',1)[:,0]
  ids=np.flatnonzero(a0>.5)
  mode=[]
  opts={}
  for it in dg.object_instances:
   if it.is_instance and it.parent.name==d and it.object.name.startswith('Blade '):
    key=it.object.name
    mode.append((key,np.asarray(it.matrix_world,dtype='<f4')))
    if key==a['source_donor'] and key not in opts:opts[key]=arr(it.object.data.vertices)
  if not len(mode):assert not (a['first_active']<=f<=a['last_active']);continue
  assert len(ids)==len(mode),(f,d,len(ids),len(mode))
  if i not in ids:
   assert not (a['first_active']<=f<=a['last_active']),(f,k)
   continue
  j=int(np.where(ids==i)[0][0]);don,T=mode[j]
  assert don==a['source_donor'],(f,k,don,a['source_donor'])
  s0=arr(e.data.vertices)[i];m0=np.asarray(e.matrix_world)
  assert np.linalg.norm(s0@m0[:3,:3].T+m0[:3,3]-T[:3,3])<4.5e-5
  orig_r[(f,k)]=(opts[don],T)
 if not quick or f in U:stock[f]=sorted_draws(dg)
 print('older control',tag,f,len(stock[f]),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(M),load_ui=False,use_scripts=False)
S=sc()
proof_y=[];proof_r=[];held=[]
for f in fw:
 dg=ev(S,f)
 for n in F[f]:
  e=S.objects[n].evaluated_get(dg);a,P,hide=orig_y[(f,n)]
  assert bool(e.hide_render)==hide and np.array_equal(P,np.asarray(e.matrix_world,dtype='<f4')),(f,n)
  p=arr(e.data.vertices)
  row=young[n];delta,seat,moved=compare_base(a,p,row['settings']['Protected stock X'],(tag,f,n),P)
  if f<=row['source_open']+5 or f>=row['source_fall']-8:assert np.array_equal(a,p),(f,n,delta)
  proof_y.append(dict(f=f,object=n,same_original_matrix=True,unchanged_proximal_vertices=seat,changed_points=moved,maximum_world_delta_mm=delta))
 print('early output',tag,f,flush=True)
for f in fu:
 dg=ev(S,f)
 current=sorted_draws(dg)
 if current!=stock[f]:
  print('missing',list((stock[f]-current).items())[:1],flush=True)
  print('unexpected',list((current-stock[f]).items())[:1],flush=True)
 assert current==stock[f],(tag,f,len(stock[f]),len(current),'native world instance inventory changed')
 active={}
 for it in dg.object_instances:
  if it.is_instance and it.object.name in mature:
   n=it.object.name;assert n not in active,(tag,f,n)
   active[n]=(arr(it.object.data.vertices),np.asarray(it.matrix_world,dtype='<f4'))
 for n in U[f]:
  q=mature[n];must=q['first_active']<=f<=q['last_active'] and (f,n) in orig_r
  assert (n in active)==must,(tag,f,n,must,list(active))
  if must:
   base,T=orig_r[(f,n)];after,T2=active[n];assert np.array_equal(T,T2),(tag,f,n,'old matrix')
   delta,seat,moved=compare_base(base,after,q['settings']['Protected stock X'],(tag,f,n),T)
   if f in (q['first_active'],q['last_active']):assert delta==0.,(f,n,delta)
  else:delta=0.;seat=0;moved=0
  proof_r.append(dict(f=f,object=n,raw_registered_point=q['raw_index'],same_original_matrix=True,selected_alias=must,unchanged_proximal_vertices=seat,
      changed_points=moved,maximum_world_delta_mm=delta))
 held.append(dict(frame=f,exact_all_instance_transforms_and_canonical_donors=sum(current.values()),matched_clearance_scope=list(U[f])))
 print('older output',tag,f,len(current),flush=True)
assert max(q['maximum_world_delta_mm']for q in proof_y)>.05
assert max(q['maximum_world_delta_mm']for q in proof_r)>.05
out=D/'proof';out.mkdir(exist_ok=True)
d=dict(parent_SHA256=H['parent_SHA256'],master_SHA256=H['master_SHA256'],first_year=proof_y,old_canopy=proof_r,inventory=held,
    limits='Exact donor-aware instance transforms, existing X/Y planform and proximal positions; Z deformation on the attached distal tissue only. No physical collision solver, real measured wind or device claim.')
name=('prototype-'if quick else 'flex-')+tag+'.json'
(out/name).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Native exact',name,len(proof_y),len(proof_r),sum(r['exact_all_instance_transforms_and_canonical_donors']for r in held),
   'max',max(r['maximum_world_delta_mm']for r in proof_y+proof_r),flush=True)
