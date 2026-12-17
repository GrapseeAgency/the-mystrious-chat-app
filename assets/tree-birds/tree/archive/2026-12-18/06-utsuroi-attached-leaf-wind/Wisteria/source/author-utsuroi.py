"""Utsuroi: localized leaflet edge motion on the same dry leaf, only while its original seat is still attached."""
from pathlib import Path
from collections import defaultdict
import bpy,sys,os,re,hashlib,math,json,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location('utsuroi_layer',Path(__file__).with_name('utsuroi-layer.py'));U=module_from_spec(sp);sp.loader.exec_module(U)
D=bpy.data;S=bpy.context.scene
SHA='b398e3be430971c104c5e55cbea096f66394eeacae4acd81150c0d76491e67ca'
PARENT='9651710f2bfd3d97660fbe8a6a27b410e61a8e65'
def hashfile(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fc(o,k,i=0,prior=False):
 a=o.animation_data
 alt=o.get('Ochiba exact stored original action',None)
 a=D.actions[alt] if prior and alt else (a.action if a and a.action else None)
 return a.fcurves.find(k,index=i)if a else None
def events(c):
 return [(float(k.co.x),float(k.co.y))for k in c.keyframe_points] if c else []
def sample(c,t):
 return float(c.evaluate(t))
def pulse(phase,event,release,since,revert):
 end=release-.45; b=round(max(since,end-(21.5 if phase=='young'else 25.2)),6)
 if end-b<12.:
  return None
 return dict(phase=phase,first_visible_aged_tissue=b,fully_settled_by=end,exact_native_release=release,
             original_visible_end=revert,old_seat_rule=event)
def young(o):
 if 'Ibuki attachment intervals'not in o or 'Ibuki release'not in o:return None
 release=float(o['Ibuki release']); intervals=json.loads(o['Ibuki attachment intervals'])
 if not intervals or abs(intervals[0][1]-release)>1.e-6 or not 102<release<137:return None
 red,h,mx=fc(o,'color'),fc(o,'hide_render'),fc(o,'scale')
 if not (red and h and mx):return None
 start=max(intervals[0][0]+4.,release-27.)
 ss=[t for t in np.arange(start,release-4.,.25) if sample(red,t)>.12 and sample(mx,t)>.25 and sample(h,t)<.5]
 if not ss or sample(red,release-.65)<.4:return None
 return pulse('young','Inherits exact first Ibuki supported interval end and keyed release',release,ss[0],float(o.get('Ibuki contact',release)))
def adult(o,limits,label):
 red,vis,old_vis,sca=fc(o,'color'),fc(o,'hide_render'),fc(o,'hide_render',prior=True),fc(o,'scale',prior=True)
 xyz=[fc(o,'location',i,True)for i in range(3)]
 if not (red and vis and old_vis and sca and all(xyz)):return None
 hides=[t for t,v in events(old_vis)if v>.5 and limits[0]<t<limits[1] and sample(vis,t-.25)<.5]
 if len(hides)!=1:return None
 gone=hides[0]
 s=[(t,v)for t,v in events(sca)if gone-43<t<gone+.02]
 if len(s)<3 or s[-1][1]>.02 or s[-2][1]<.32 or s[-3][1]<.5:return None
 release=s[-3][0]
 mk=[t for t,_ in events(xyz[2])if abs(t-release)<.0008]
 if len(mk)!=1 or not 9.<gone-release<38.:return None
 z=np.array([sample(z,release)for z in xyz]);later=np.array([sample(z,release+min(4.,(gone-release)/3.))for z in xyz])
 if np.linalg.norm(z-later)<.03:return None
 ts=np.arange(release-26.,release-4.,.25)
 ss=[t for t in ts if sample(red,t)>.135 and sample(sca,t)>.38 and sample(vis,t)<.5]
 if not ss or sample(red,release-.65)<.49:return None
 tol=max(float(np.linalg.norm(np.array([sample(z,t)for z in xyz])-z))for t in ss)
 if tol>.002: return None
 w=pulse(label,'Existing full-size key coincides with the first local falling rail key',release,ss[0],gone)
 if w:
  w['native_local_preflight_motion_m']=tol
 return w
def solve():
 src=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
 available=defaultdict(list);rows={}
 for o in sorted(src.all_objects,key=lambda a:a.name):
  if o.type!='MESH' or 'Leaflets'not in o or U.FIELD not in o.data.attributes:continue
  if 'Ochiba original falling leaf'in o or 'Nokori · real first autumn donor'in o:continue
  m=re.match(r'^A · arm([0-5])(?=[.__])',o.name)
  if 'Ibuki attachment intervals'in o:
   w=young(o)
   if w:available['young',-1].append((o,w))
  elif m:
   for phase,limits in [('trained',(548.,628.)),('mature',(865.,980.))]:
    w=adult(o,limits,phase)
    if w:available[phase,int(m[1])].append((o,w))
 def nonce(name):
  return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4],'big')/0xffffffff
 favored={'A · arm0__n1__leaf__9','A · arm1__n1__leaf__9','Juvenile · 01','Juvenile · 00'}
 candidates={str(k):len(v)for k,v in sorted(available.items())}
 for (kind,arm),v in sorted(available.items()):
  if len(v)<4:continue
  v=sorted(v,key=lambda t:t[1]['exact_native_release'])
  each=5 if kind=='young'else 3
  slots=3 if len(v)>=15 else 2
  keep=[]
  for chunk in np.array_split(np.arange(len(v)),slots):
   best=sorted((v[int(i)] for i in chunk),key=lambda t:(t[0].name not in favored,nonce(t[0].name+kind)))
   keep.extend(best[:each])
  for o,w in keep:
   q=rows.setdefault(o.name,dict(data=o.data.name,stem_arm=arm,leaflets=int(o['Leaflets']),
                  native_ancestry=o.parent.name if o.parent else None,
                  precise_old_modifiers=[[x.name,x.type]for x in o.modifiers],
                  native_mod_count=len(o.modifiers), amplitude_m=(.0033+.0016*nonce(o.name))*(.80 if arm==-1 else 1.),
                  phase=nonce(o.name+' independent attached wind')*14.,
                  windows={}))
   q['windows'][kind]=w
 assert len(rows)>65 and any('young'in h['windows']for h in rows.values()),(len(rows),candidates)
 assert all(any(f['stem_arm']==i and k in f['windows']for f in rows.values())for i in range(6)for k in ('trained','mature')),candidates
 return dict(published_parent_commit=PARENT,published_parent_sha256=SHA,groups=candidates,selected=rows,
     guard='Window stops 0.45 authored frames before each observed native detachment; no alteration to the old flight or authored finish.',
     scope='Attached, dry leaflet edge movement only. Native rachis, leaf positions, topology and earlier bends remain. This is authored, not an aerodynamic or collision model.')
def attach(r):
 g,k=U.make()
 for n,site in r['selected'].items():
  o=D.objects[n];assert len(o.modifiers)==site['native_mod_count']and o.data.name==site['data']
  mod=o.modifiers.new(U.MOD,'NODES');mod.node_group=g
  for i,phase in enumerate(('young','trained','mature')):
   a=site['windows'].get(phase)
   mod[k[U.S_NAMES[2*i]]]=a['first_visible_aged_tissue'] if a else 5000.
   mod[k[U.S_NAMES[2*i+1]]]=a['fully_settled_by'] if a else 5060.
  mod[k[U.S_NAMES[6]]]=site['amplitude_m'];mod[k[U.S_NAMES[7]]]=site['phase']
 return g,k
def xyz(o,g):
 x=o.evaluated_get(g);m=x.data
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
 c=np.empty_like(v);m.attributes[U.FIELD].data.foreach_get('vector',c)
 return v.reshape(-1,3),c.reshape(-1,3),x.matrix_world.copy(),len(m.polygons)
def at(n):
 f=math.floor(n);S.frame_set(f,subframe=n-f);return bpy.context.evaluated_depsgraph_get()
def trial(R):
 # The full scene and saved branch must not be touched by trial.
 keep={D.objects[n] for n in R['selected']}; tests={}
 for phase in ('young','trained','mature'):
  L=[(n,r['windows'][phase])for n,r in R['selected'].items()if phase in r['windows']]
  for n,w in [L[0],L[len(L)//2],L[-1]]:
   tests.setdefault(n,[]).extend([(w['first_visible_aged_tissue']-1,False),
                       ((w['first_visible_aged_tissue']+w['fully_settled_by'])*.5,True),
                       (w['exact_native_release'],False),(w['exact_native_release']+1,False)])
 obj={D.objects[n] for n in tests};focus=set(obj)
 for _ in range(6):
  last=len(focus)
  for o in list(focus):
   if o.parent:focus.add(o.parent)
   for k in o.constraints:
    if getattr(k,'target',None):focus.add(k.target)
   for m in o.modifiers:
    if m.type=='NODES':
     for n in m.node_group.nodes:
      for i in n.inputs:
       q=getattr(i,'default_value',None)
       if isinstance(q,bpy.types.Object):focus.add(q)
   for a in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
    if a:
     for c in a.drivers:
      for v in c.driver.variables:
       focus.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
  if len(focus)==last:break
 before={}
 D.batch_remove(ids=[o for o in D.objects if o not in focus])
 # re-read old coordinates at the real pose; surfaces are paired after enabling only this one modifier.
 for n,rows in tests.items():
  o=D.objects[n]
  for f,open_ in rows:before[n,f]=xyz(o,at(f))
 nr=dict(R);nr['selected']={n:R['selected'][n]for n in tests}
 attach(nr)
 evidence=[]
 for n,rows in tests.items():
  o=D.objects[n]
  for f,open_ in rows:
   a,d,A,p=before[n,f];b,e,B,q=xyz(o,at(f));delta=np.linalg.norm(b-a,axis=1)
   pinned=(np.abs(d[:,1])<=.11999)|(d[:,0]<=.13999)
   assert A==B and p==q and np.array_equal(d,e) and len(a)==len(b)
   assert np.all(delta[pinned]==0.)
   assert float(delta.max())<.0095
   if not open_:assert np.all(delta==0.),(n,f,float(delta.max()))
   else:assert delta.max()>.0006,(n,f)
   evidence.append((n,f,open_,float(delta.max()),int(np.count_nonzero(pinned)),len(a)))
 return evidence
if __name__=='__main__':
 assert hashfile(D.filepath)==SHA,(D.filepath,hashfile(D.filepath))
 assert (S.frame_start,S.frame_end)==(1,1092)
 r=solve();report=Path(os.environ['UTSUROI_REPORT'])
 print('AUTHENTIC LEAF WINDOWS',len(r['selected']),{k:sum(k in x['windows']for x in r['selected'].values())for k in ('young','trained','mature')},flush=True)
 if os.environ.get('UTSUROI_TRIAL'):
  r['in_memory_checks']=trial(r)
  report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  print('INDEPENDENT FIXED HEEL AND ROUTE IN-MEMORY CHECK',len(r['in_memory_checks']),max(q[3]for q in r['in_memory_checks']),flush=True)
 else:
  g,k=attach(r);r['node_group']=g.name;r['modifier']=U.MOD;r['socket_ids']=k
  report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  p=Path(os.environ['UTSUROI_SAVE']).resolve()
  assert not p.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=False,relative_remap=False)
