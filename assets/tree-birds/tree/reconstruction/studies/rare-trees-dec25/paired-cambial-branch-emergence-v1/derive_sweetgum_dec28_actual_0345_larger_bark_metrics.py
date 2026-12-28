"""Actual larger Sweetgum .345 source bark metric binding.
Derive visible live ring/loft longitudinal skin direction from the final
older source geometry, derive current actual root/base ring tangent and retain
original source Birth field. Compact sign-invariant Q=u*u^T attributes
avoid vector cancellation under interpolated grain lines. No native."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE
KEY='97146e8b2d8eb19a1b89e6a7d2bbedd933a0c46073de69162fd4eb57bdfa41a2'
BARK='608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240'
CLEAR='3fa08ed52f78d6cdd9d664b98a0c1b44c73aa644922418a23d686de6cd9c6292'
RET='3537953bd2bd08b508a2ba7b78213f0491978c89c30060dc449a1100cb043c82'
NEW='85bcc5139f42d2ba5ac9a396f2b4706f8cc3421330d851ab9191997ca85fa07e'
AGE=.345
def unit(v):
 n=np.linalg.norm(v,axis=-1,keepdims=True);return v/np.maximum(n,1e-12)
def center(V,row):
 n=len(row);p=[(V[int(row[i])].astype(float)+V[int(row[i+n//2])].astype(float))*.5 for i in range(n//2)if row[i]>=0 and row[i+n//2]>=0]if n%2==0 else []
 return np.mean(p,axis=0)if len(p)>=2 else V[row[row>=0]].astype(float).mean(0)
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','outdir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;g=a.cold/'geometry';b=a.cold/'bark';mf=g/'Reconstructed-Cambial-Source-Cache.json';bf=b/'Reconstructed-Living-Bark-Source.json';cp=D/'Sweetgum-Dec28-Actual-V6-Transported-0290-0345-Collar-Contacts-Source.json'
 need(not a.out.exists()and not a.outdir.exists()and sha(mf)==BASE and sha(bf)==BARK and sha(a.key)==KEY and sha(cp)==CLEAR,'actual final qualified source geometry and original material field')
 need(all(not q['actual_new_crossing_pairs']for r in json.loads(cp.read_bytes())['actual_older_key_rows']if r['age']==AGE for q in r['checks']) and sha(D/'Sweetgum-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json')==RET and sha(D/'Sweetgum-Dec28-Actual-0345-New-Primary-Extension-Contacts-Source.json')==NEW,'actual scoped .345 root/collar and 23 target clearance, legacy peers not claimed')
 j=json.loads(mf.read_bytes());bak=json.loads(bf.read_bytes())
 def read(n,t=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original material topology');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 def bark(n):
  p=b/n;need(sha(p)==bak['members'][n]['sha256'],'exact original source bark field');return np.fromfile(p,'<f4')
 V=np.fromfile(a.key,'<f4').reshape(-1,3);m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');axes=m['axes'];nv=len(V);old=bark('Flow.f32le').reshape(-1,3);birth=bark('Birth.f32le');flow=old.copy()
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);live=np.sum(hi-lo>1e-9,axis=1)>=2;vf=np.zeros(nv,bool);vf[f[np.repeat(live,np.diff(o))]]=True
 def rr(q):
  k=m['offset'][q['id']];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def cs(q):return [d[k:k+q['sides']]for k in m['collar_offsets'][q['id']]]
 # At larger .345 age physical root growth materially changes grain
 # direction. Derive actual root/base geometry now instead of keeping
 # the prior stationary material field; original biological birth stays.
 protected=np.zeros(nv,bool)
 known=np.zeros(nv,bool);centers={};tangent={};rings={};collars={}
 active=[q for q in axes if q['start']<=AGE];counts=[]
 for q in active:
  i=q['id'];r=rr(q);rings[i]=r;c=np.asarray([center(V,row)for row in r]);v=np.zeros_like(c);v[0]=c[1]-c[0];v[-1]=c[-1]-c[-2];v[1:-1]=c[2:]-c[:-2];fallback=np.array((0.,0.,1.))if i==0 else unit(np.asarray((np.cos(q['angle']),np.sin(q['angle']),q['rise'])));v[np.linalg.norm(v,axis=1)<1e-10]=fallback;v=unit(v);centers[i]=c;tangent[i]=v
  for k,row in enumerate(r):
   ix=row[row>=0];known[ix]=True;change=ix[vf[ix]&~protected[ix]];flow[change]=v[k].astype(np.float32)
  counts.append({'axis':i,'source_birth':q['start'],'actual_shaft_reach_m':float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),'actual_visible_ring_material_rows':int(vf[r[r>=0]].sum())})
 for q in axes[1:]:
  i=q['id'];pa=q['parent']
  if pa not in centers:continue
  rr0=rr(q)[0];r=rr0[rr0>=0];c=V[r].astype(float).mean(0);pi=int(np.argmin(np.linalg.norm(centers[pa]-c,axis=1)));pv=tangent[pa][pi];cv=tangent[i][0]if i in tangent else pv
  c0=cs(q);collars[i]=c0
  for k,row in enumerate(c0):
   ix=row[row>=0];known[ix]=True;t=(.16,.64)[k]if len(c0)==2 else .5;direction=unit((1.-t)*pv+t*cv)
   change=ix[vf[ix]&~protected[ix]];flow[change]=direction.astype(np.float32)
 fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o))
 def edges(a,b):
  A=set(map(int,a[a>=0]));B=set(map(int,b[b>=0]));adj={i:set()for i in A};ff=np.unique(fi[np.isin(f,np.asarray(sorted(A),np.int32))])
  for z in ff:
   face=f[o[z]:o[z+1]]
   for x,y in zip(face,np.roll(face,-1)):
    x=int(x);y=int(y)
    if x in A and y in B:adj[x].add(y)
    if y in A and x in B:adj[y].add(x)
  return{k:next(iter(v))for k,v in adj.items()if len(v)==1}
 skin=[]
 # Four widened actual primaries plus living smaller original laterals.
 # Use actual source edge phase in real wood skin, not generic species
 # bark direction. Root and base remain exact source material.
 for q in active:
  i=q['id']
  if q['order']<=0:continue
  r=rings[i];sets=[*collars[i],*r];maps=[edges(a0,b0)for a0,b0 in zip(sets,sets[1:])];back=[{v:k for k,v in x.items()}for x in maps];n=0
  for k,row in enumerate(sets[:-1]):
   for z in row[row>=0]:
    z=int(z)
    if not vf[z]or protected[z]or z not in maps[k]:continue
    u=V[maps[k][z]].astype(float)-V[z].astype(float)
    if np.linalg.norm(u)<1e-9:continue
    u=unit(u)
    if k and z in back[k-1]:
     w=V[z].astype(float)-V[back[k-1][z]].astype(float)
     if np.linalg.norm(w)>1e-9:
      vv=unit(w)+u
      if np.linalg.norm(vv)>1e-8:u=unit(vv)
    if float(u@old[z])<0:u=-u
    flow[z]=u.astype(np.float32);n+=1
  skin.append({'axis':i,'actual_skin_longitudinal_material_rows':n})
 # Visible dormant ring fragments remain the same exact old material
 # rows. Their own direct phase-matched collar1 is the actual physical
 # surface attachment. Preserve biological Birth, using a known current
 # tangent from that original collar instead of new virtual anatomy.
 inherited=[]
 for i,c0 in collars.items():
  if i in tangent or not c0:continue
  r0=rr(axes[i])[0];mp=edges(r0,c0[-1])
  for z in r0[r0>=0]:
   z=int(z)
   if vf[z]and not known[z]and z in mp and known[mp[z]]:
    flow[z]=flow[mp[z]];known[z]=True;inherited.append((z,int(mp[z])))
 remain=np.flatnonzero(vf&~known);initial_unbound=len(remain)
 # Original full source includes actual visible fragments of partially
 # emerged and dormant descendant collars. Bind them through their real
 # original axis parent hierarchy, not a spatially nearest unrelated
 # organ or invented leaf. Actual local finite skin geometry governs
 # direction; collapsed axis derivatives inherit the true parent tangent.
 required=set()
 for q in axes:
  i=q['id'];ix=np.r_[rr(q).ravel(),*cs(q)];ix=ix[ix>=0]
  if np.any(vf[ix]&~known[ix]):
   while i not in required and i not in centers:
    required.add(i);i=axes[i]['parent']
 dormant=[]
 for q in axes:
  i=q['id'];pa=q['parent']
  if i not in required:continue
  need(pa in centers,'actual ordered material parent hierarchy')
  r=rr(q);c=np.asarray([center(V,row)for row in r]);v=np.zeros_like(c);v[0]=c[1]-c[0];v[-1]=c[-1]-c[-2];v[1:-1]=c[2:]-c[:-2];parent_i=int(np.argmin(np.linalg.norm(centers[pa]-c[0],axis=1)));pv=tangent[pa][parent_i]
  collapsed=np.linalg.norm(v,axis=1)<1e-10;v[collapsed]=pv;v=unit(v);centers[i]=c;tangent[i]=v
  n0=n1=0
  for k,row in enumerate(r):
   ix=row[row>=0];change=ix[vf[ix]&~known[ix]&~protected[ix]];flow[change]=v[k].astype(np.float32);known[change]=True
   if collapsed[k]:n1+=len(change)
   else:n0+=len(change)
  for k,row in enumerate(cs(q)):
   ix=row[row>=0];change=ix[vf[ix]&~known[ix]&~protected[ix]];t=(.16,.64)[k];direction=unit((1-t)*pv+t*v[0]);flow[change]=direction.astype(np.float32);known[change]=True;n1+=len(change)
  dormant.append({'axis':i,'actual_parent_axis':pa,'actual_original_birth':q['start'],'actual_finite_geometry_rows':n0,'actual_inherited_true_parent_rows':n1,'actual_parent_material_ring':parent_i})
 remain=np.flatnonzero(vf&~known);need(len(remain)==0,'actual visible source material rows without native geometry binding; held')
 need(np.array_equal(flow[protected],old[protected])and np.isfinite(flow).all() and np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))<2e-6,'actual current root/base rebound and complete normalized field')
 a.outdir.mkdir(mode=0o700);u=unit(flow.astype(float));x,y,z=u.T;diag=np.column_stack((x*x,y*y,z*z)).astype('<f4');off=np.column_stack((x*y,x*z,y*z)).astype('<f4')
 # Actual sign-invariant projector field after native interpolation.
 qv=np.column_stack((diag[:,0]*x+off[:,0]*y+off[:,1]*z,off[:,0]*x+diag[:,1]*y+off[:,2]*z,off[:,1]*x+off[:,2]*y+diag[:,2]*z));fit=float(np.max(np.abs(qv-u)));tr=float(np.max(np.abs(diag.astype(float).sum(1)-1.)));need(fit<1e-6 and tr<1e-6,'actual full projector field source law')
 members={}
 for n,A in (('Flow.f32le',flow),('Birth.f32le',birth),('GrainProjectorDiagonal.f32le',diag),('GrainProjectorOffDiagonal.f32le',off)):
  Z=np.ascontiguousarray(A,dtype='<f4').tobytes();p=a.outdir/n
  with p.open('xb')as fp:fp.write(Z)
  need(sha(p)==hashlib.sha256(Z).hexdigest(),'actual generated source field readback');members[n]={'bytes':len(Z),'sha256':sha(p)}
 need(members['Birth.f32le']['sha256']==bak['members']['Birth.f32le']['sha256'],'actual source biological birth field unchanged')
 r={'schema':'anuxeve.sweetgum.dec28.actual_0345_larger_geometry_bound_bark_metrics','actual_source_key_sha256':KEY,'actual_scoped_collar_source_clearance_sha256':CLEAR,'actual_scoped_23_target_source_clearance_sha256':[RET,NEW],'actual_original_bark_source_sha256':BARK,'actual_protected_root_base_flow_rows':int(protected.sum()),'actual_visible_material_rows':int(vf.sum()),'actual_visible_source_faces':int(live.sum()),'actual_bound_visible_material_rows':int((vf&known).sum()),'actual_inherited_dormant_direct_source_rows':len(inherited),'actual_initial_unbound_visible_rows':initial_unbound,'actual_true_parent_hierarchy_material_rows':dormant,'actual_rebound_flow_rows':int(np.any(flow!=old,axis=1).sum()),'actual_unchanged_prior_flow_rows':int(np.all(flow==old,axis=1).sum()),'actual_live_axis_source_rows':counts,'actual_primary_skin_edge_rows':skin,'actual_projector_fit_projection_max_error':fit,'actual_projector_trace_max_error':tr,'actual_native_projector_attribute_contract':{'source_grain_projector_diag':['xx','yy','zz'],'source_grain_projector_offdiag':['xy','xz','yz']},'members':members,'scope':'Actual current larger .345 Sweetgum metric grain lines from true material ring/loft geometry, including actual living root/base geometry. Original biological source Birth exact. Symmetric sign-invariant compact projector fields. No native graph, visual or continuous-age acceptance yet.'}
 with a.out.open('x')as fp:json.dump(r,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),r['actual_rebound_flow_rows'],r['actual_visible_material_rows'],len(inherited),flush=True)
if __name__=='__main__':main()
