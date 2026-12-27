"""Independent strict mature source integrated Jacaranda crown geometry. Both face
fans, actual source nonadjacent self triangle witnesses, all actual old non-
root wood changed-region contacts, exact old upper source vertices. Native
optics and age keys still separate. No baked old source mesh replacement."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,plan,expected,out):
 assert not out.exists()and sha(plan)==expected;r=json.loads(plan.read_bytes())
 n=next(plan.parent.glob('*.npz'));assert sha(n)==r['actual_mature_native_source_numeric_sha256'];z=np.load(n);v=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 E=orig.binding(base,'jac');K=E['K'];owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha'];merged=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(merged)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3';Q=np.load(merged,allow_pickle=False);d=Q['axis_0000_dates'];a=E['sample'](d,Q['axis_0000_rings'],474).astype('f4')
 assert np.array_equal(v[11:132],a[2:].reshape(-1,3))and hd(v[11:132].reshape(11,11,3))==r['actual_original_upper_trunk_source_sha256']
 W={};T={}
 with np.load(E['arr'],allow_pickle=False)as q,np.load(owner,allow_pickle=False)as o:
  for i in range(7,orig.RING_PINS['jac']['total_axes']):
   k=f'axis_{i:04d}';d=q[k+'_dates'];x=Q[k+'_rings']if k+'_rings'in Q else E['combined'].get(i,q[k+'_rings']);v0=E['sample'](d,x,474.).reshape(-1,3);dd=o[k+'_dates'];g=o[k+'_uniform_scale'];l=o[k+'_location'];s=np.interp(474.,dd,g)
   if s==0:continue
   w=v0*s+np.array([np.interp(474.,dd,l[:,j])for j in range(3)]);W[i]=w;T[i]=[K['indices'](*x.shape[1:3],f)for f in(0,1)]
 def exact(a,b,ix,jx):
  if not len(ix):return []
  s=K['sat'](a[ix],b[jx]);out=[]
  for i,j in zip(ix[s],jx[s]):
   d,p,q=closest(a[i],b[j])
   if d<=K['TOL']+1.e-10:out.append([int(i),int(j),float(d)])
  return out
 reports=[]
 for fan in(0,1):
  inds=[];sourcefaces=[]
  for i,p in enumerate(F):
   a=p if fan==0 else p[1:]+p[:1];inds.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1));sourcefaces.extend([i]*(len(a)-2))
  ind=np.asarray(inds,dtype='i4');A=v[ind].astype('f8');al=A.min(1);ah=A.max(1);sourcefaces=np.asarray(sourcefaces);changed=np.any((ind<11)|(ind>=132),axis=1)
  nn=len(ind);order=np.argsort(al[:,0],kind='stable');lo=al[order,0];raw=0;adj=0;checks=0;hits=[]
  # Exact all unordered AABB triangle pairs; exclude only source faces
  # sharing a real topological vertex (common welded local boundary).
  for i in range(nn):
   jj=order[:np.searchsorted(lo,ah[i,0]+K['TOL'],'right')];jj=jj[(jj>i)&np.all(ah[jj]>=al[i]-K['TOL'],axis=1)&np.all(al[jj]<=ah[i]+K['TOL'],axis=1)]
   if not len(jj):continue
   raw+=len(jj);common=np.any(ind[jj,:,None]==ind[i][None,None,:],axis=(1,2));adj+=int(common.sum());jj=jj[~common];checks+=len(jj);ix=np.full(len(jj),i,dtype='i4');h=exact(A,A,ix,jj);hits.extend(h)
  U=132;N=132;M=30;roof=np.all((ind>=U)&(ind<U+N*M),axis=1)
  # Refined roof face projections strictly positive; this certifies no
  # local radial roof inversion in either fan, with real XY embedding.
  t=A[roof];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2];assert len(cross)==2*(M-1)*N
  changedA=A[changed];cl=changedA.min(1);ch=changedA.max(1);test=0;wh=[];broad=0
  for i,w in W.items():
   if np.any(cl.min(0)>w.max(0)+K['TOL'])or np.any(w.min(0)>ch.max(0)+K['TOL']):continue
   B=w[T[i][fan]];bl=B.min(1);bh=B.max(1);ai=np.flatnonzero(np.all((cl<=bh.max(0)+K['TOL'])&(ch>=bl.min(0)-K['TOL']),axis=1));bi=np.flatnonzero(np.all((bl<=ch.max(0)+K['TOL'])&(bh>=cl.min(0)-K['TOL']),axis=1));broad+=1
   if not len(ai)or not len(bi):continue
   for start in range(0,len(ai),256):
    aa=ai[start:start+256];ii,jj=np.nonzero(np.all((cl[aa,None,:]<=bh[bi][None,:,:]+K['TOL'])&(bl[bi][None,:,:]<=ch[aa,None,:]+K['TOL']),axis=2));ix=aa[ii];jx=bi[jj];test+=len(ix)
    h=exact(changedA,B,ix,jx)
    if h:wh.append(dict(axis=i,actual_contact_count=len(h),actual_first_witnesses=h[:12]))
  reports.append(dict(fan=fan,actual_triangle_count=nn,actual_self_broad_triangle_pairs=raw,actual_welded_shared_vertex_pairs_excluded=adj,actual_strict_nonadjacent_self_narrow_checks=checks,actual_self_hits=hits,actual_roof_xy_projected_min_double_area=float(cross.min()),actual_other_wood_broad_axes=broad,actual_other_wood_changed_triangle_narrow_checks=test,actual_other_wood_held=wh))
 result=dict(scope='Independent actual mature source one connected integrated root crown. All nonadjacent triangle self pairs both original fans, refined roof projected orientation, exact previous upper trunk rings and changed source region against every actual old non-root wood source pose. Shared topology adjacent face boundaries excluded. No age/native/optic acceptance.',actual_source_plan_sha256=expected,actual_native_current_source_mature_frame=474,actual_old_nonroot_wood_axes=len(W),actual_all_actual_mature_geometry_contacts_pass=all(not x['actual_self_hits']and not x['actual_other_wood_held']and x['actual_roof_xy_projected_min_double_area']>0. for x in reports),rows=reports)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='rows'}))
 if not result['actual_all_actual_mature_geometry_contacts_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
