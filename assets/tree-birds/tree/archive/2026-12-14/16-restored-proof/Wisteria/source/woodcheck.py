"""Section contacts, correlated winding clocks and branch collars, on
the reopened native scene. No model creation module is imported here."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
D=bpy.data;s=bpy.context.scene
assert s['Source Git blob']=='3dfedd76707392a923b1dcef2194c05253a24aec'
sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
def ro(q,n):
 p=np.empty(len(q.data)*3,'f');q.data.foreach_get('co',p)
 return p.reshape(-1,n,3).astype('d')
def curves(o):
 b=o.data.shape_keys
 z=[]
 for k in list(b.key_blocks)[1:]:
  f=b.animation_data.action.fcurves.find(k.path_from_id('value'))
  z.append([(float(p.co.x),float(p.co.y),p.interpolation)for p in f.keyframe_points])
 return z
def frames(o):
 return [max(seq,key=lambda p:p[1])[0] for seq in curves(o)]
def positions(o,n,fs):
 b=o.data.shape_keys
 u=np.stack([ro(q,n) for q in b.key_blocks])
 keys=[b.animation_data.action.fcurves.find(k.path_from_id('value'))for k in list(b.key_blocks)[1:]]
 w=np.array([[k.evaluate(f) for k in keys]for f in fs])
 return u[0][None,...]+np.einsum('ij,jklm->iklm',w,u[1:]-u[0],optimize=True)
def edge(r,angle):
 n=r.shape[2];g=angle*n/(np.pi*2);indices=np.floor(g).astype(int);t=(g-indices)[None,:,None]
 v=r[:,np.arange(len(indices)),indices%n]
 w=r[:,np.arange(len(indices)),(indices+1)%n]
 return v+(w-v)*t
def interpolate(h,t):
 j=np.minimum(h.shape[1]-2,t.astype(int));w=(t-j)[None,:,None,None]
 return h[:,j]*(1.-w)+h[:,j+1]*w
def report(dist):
 return {'count':int(dist.size),'max_mm':float(dist.max()*1000),'median_mm':float(np.median(dist)*1000)}
def rings(a,b):
 return np.linalg.norm(a-b,axis=-1)
out={'master_sha256':sha,'source_commit':s['Source commit'],'scope':'Control-mesh ring witnesses at stored poses. Synchronization checks cover every keyed weight and date on the eleven long ridges. Cores intentionally have open gaps between separate canes. This does not certify mesh intersection, bark continuity everywhere, or subframe contact on differently keyed objects.'}
pairs=[];old=0;peak=0.;count=0;root=0.
for o in sorted([q for q in s.objects if 'Kioku host' in q],key=lambda x:x.name):
 host=D.objects[o['Kioku host']];n,m=o['Kioku sides']
 assert curves(host)==curves(o)
 assert all(p[2]=='LINEAR' for g in curves(host)for p in g)
 assert host.parent==o.parent==None and np.max(np.abs(np.array(host.matrix_world)-np.array(o.matrix_world)))<1.e-6
 e=np.stack([ro(b,n)for b in host.data.shape_keys.key_blocks])
 v=np.stack([ro(b,m)for b in o.data.shape_keys.key_blocks])[:,:,0,:]
 t=np.array(o['Kioku ray radians']);a=np.array(o['Kioku buried fraction'])
 q=e.mean(2)
 target=q+(edge(e,t)-q)*a[None,:,None]
 err=rings(target,v)
 assert np.isfinite(err).all() and err.max()<.000005 and np.all((a>0)&(a<.92)), (o.name,err.max(),a.max())
 before=o['Old separated rings over 0.5 mm']
 old+=before;peak=max(peak,float(o['Old max separation mm']))
 count+=err.size;root=max(root,err.max())
 pairs.append({'ridge':o.name,'parent':host.name,'poses':len(e),'rings_per_pose':e.shape[1],'max_buried_radius_fraction':float(a.max()),'seated_edge_error':report(err),'prior_0_5mm_section_gaps':before})
out.update(ridges=pairs,total_seating_checks=int(count),max_seating_error_mm=float(root*1000),prior_0_5mm_section_gaps=old,prior_max_section_gap_mm=peak,prior_method='Historical Kioku versus Kasumi metadata only: number of pre-Kioku per-key ring pairs whose projections along the old separation direction were disjoint by over 0.5 mm with parent reach over 0.4 mm. Not a count of distinct visible defects or frames.')
assert len(pairs)==11
ribs=[]
for o in sorted([q for q in s.objects if 'Kioku supporting rings' in q],key=lambda x:x.name):
 h=D.objects['A · stem'];ts=frames(o)+[527]
 z=np.array(o['Kioku supporting rings']);d=np.array(o['Kioku ray radians']);a=np.array(o['Kioku buried fraction'])
 e=interpolate(positions(h,24,ts),z)
 q=e.mean(2);ray=edge(e,d)-q
 v=positions(o,10,ts)[:,:,0,:]
 inward=a[None,:,None]*(.872+.128*np.array([max(0.,min(1.,(f-ts[0])/32)) for f in ts])[:,None,None]**2*(3.-2.*np.clip((np.array(ts)[:,None,None]-ts[0])/32,0.,1.)))
 diff=rings(q+inward*ray,v)
 ribs.append(dict(name=o.name,checks=report(diff)))
 assert diff.max()<.00001,(o.name,diff.max())
assert len(ribs)==8
out['primary ribs']=ribs
marks=[]
for o in sorted([q for q in s.objects if 'Previous branch' in q],key=lambda x:x.name):
 source=D.objects[o['Previous branch']]
 assert o['Cut frame']==source['Head back']
 host=D.objects[o['Living parent']]
 n=24 if host.name=='A · stem' else 18
 mark_frames=frames(o)+[527]
 tissue=positions(o,29,mark_frames)
 e=interpolate(positions(host,n,mark_frames),np.array([o['Axial station']]))[:,0]
 center=e.mean(1)
 intended=center+.214*(e[:,int(o['Rim side'])]-center)
 diff=rings(tissue[:,0].mean(1),intended)
 size=tissue[:,8];radius=rings(size,size.mean(1)[:,None]).mean(1)*1000
 assert np.max(diff)<.000005 and np.max(np.diff(radius))<.005 and radius[-1]<.20*radius[0],(o.name,np.max(diff),np.max(np.diff(radius)),radius[-1]/radius[0])
 assert o.animation_data.action.fcurves.find('hide_render').evaluate(o['Cut frame']-1)>.5
 assert o.animation_data.action.fcurves.find('hide_render').evaluate(o['Cut frame'])<.5
 marks.append(dict(wound=o.name,source=source.name,cut=int(o['Cut frame']),parent=host.name,socket=report(diff),cut_radius_mm=float(radius[0]),trace_radius_mm=float(radius[-1])))
assert len(marks)==8
out['training_cuts']=marks
print('Kioku readback',len(pairs),len(ribs),len(marks),int(count),float(root)*1000,old,peak,flush=True)
Path('wood-check.json').write_text(json.dumps(out,indent=2))
