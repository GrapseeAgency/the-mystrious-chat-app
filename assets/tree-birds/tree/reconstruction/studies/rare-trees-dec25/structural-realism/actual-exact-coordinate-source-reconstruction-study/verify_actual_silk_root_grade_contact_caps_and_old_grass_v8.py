"""Actual changed source roof vs old source low branch cap ray classifications
and original retained grass/mineral geometry. Existing prior old root cap
all-halfdate seal applies if changed projected faces cannot contribute; for
all possible cap rays actual original/new exact classifications independently
re-evaluated. Old grass polygon continuous shape corners held if potential."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate,rays,matrix,soil
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,plan,pin,out):
 assert not out.exists()and sha(plan)==pin;P=json.loads(plan.read_bytes());assert P['actual_root_only_nonpositive_z'];n=plan.parent/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';old=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==P['actual_new_source_numeric_sha256']and sha(old)==P['actual_prior_numeric_sha256'];Z=np.load(n);O=np.load(old);V=Z['vertices'];W=O['vertices'];d=Z['dates'];assert np.array_equal(d,O['dates'])and np.array_equal(V[:,:,:2],W[:,:,:2]);changed=np.flatnonzero(np.any(V[:,:,2]!=W[:,:,2],axis=0));F=[Z['faces_flat'][Z['face_offsets'][j]:Z['face_offsets'][j+1]].tolist()for j in range(len(Z['face_offsets'])-1)];top=[triangulate(F,f)for f in(0,1)];T=[t[np.isin(t,changed).any(1)]for t in top];prior=D/'ACTUAL-SILK-INTEGRATED-ROOT-CROWN-ALL-AGE-V5-FULL-SOURCE-SEAL-v1.json';Q=json.loads(prior.read_bytes());assert Q['actual_full_halfdate_distal_and_low_branch_seating_pass'];E=orig.binding(base,'silk');owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha'];Q={};U={}
 with np.load(E['arr'],allow_pickle=False)as q,np.load(owner,allow_pickle=False)as o:
  for i in (451,453,455,457,459):
   k=f'axis_{i:04d}';Q[i]=(q[k+'_dates'],E['combined'].get(i,q[k+'_rings']));U[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location'])
 mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])];capcount=capdisjoint=caprecheck=0;held=[];minclear=1e9
 for f in np.arange(221,840.01,.5):
  a=E['sample'](d,V,float(f)).astype('f8');b=E['sample'](d,W,float(f)).astype('f8');assert np.array_equal(a[:,:2],b[:,:2]);pts=[];ids=[]
  for i,(dd,x)in Q.items():
   od,s,l=U[i];scale=float(np.interp(f,od,s));
   if f<od[1]or scale<=1e-8:continue
   p=E['sample'](dd,x,float(f)).astype('f8')*scale+np.asarray([np.interp(f,od,l[:,k])for k in range(3)]);pts.extend([p[0].mean(0),*p[0]]);ids.extend([(i,k)for k in range(12)])
  if not pts:continue
  p=np.asarray(pts);capcount+=len(p);possible=np.zeros(len(p),bool)
  for t in T:
   for m in mats:
    # Roof changed vertex swept envelope between old/current candidate;
    # if projected ray origin XY not inside any complete triangle box OR
    # projected face max below origin, old/new ray contribution identical.
    x=a[t]@m;y=b[t]@m;lo=np.minimum(x.min(1),y.min(1));hi=np.maximum(x.max(1),y.max(1));q=p@m;minclear=min(minclear,float(q[:,2].min()-hi[:,2].max()));ids0=np.flatnonzero(q[:,2]<=hi[:,2].max()+1e-9)
    if not len(ids0):continue
    q0=q[ids0];h=((q0[:,None,:2]>=lo[None,:,:2]-1e-9)&(q0[:,None,:2]<=hi[None,:,:2]+1e-9)).all(2)&(q0[:,None,2]<=hi[None,:,2]+1e-9);possible[ids0]|=h.any(1)
  capdisjoint+=int((~possible).sum());caprecheck+=int(possible.sum())
  if possible.any():
   x=p[possible];oldhits=[rays(b,t,x,m)for t in top for m in mats];newhits=[rays(a,t,x,m)for t in top for m in mats]
   for j,k in enumerate(np.flatnonzero(possible)):
    if not all(q0[j] for q0 in oldhits+newhits):held.append(dict(frame=float(f),axis=ids[k][0],actual_cap_point=ids[k][1],actual_old_hits=[bool(v[j])for v in oldhits],actual_new_hits=[bool(v[j])for v in newhits]))
 # Existing old native grass/mineral donor topology + complete shape pose
 # convex hull: all polygon interiors bounded by both original mesh shapes.
 op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(op)=='3dec1a25965445a7ed62f2def8a44ae1fe234d407c72488327d9f56e3b8873ef';O0=json.loads(op.read_bytes());on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(on)==O0['actual_numeric_archive_sha256'];g=np.load(on);r=next(x for x in O0['rows']if x['actor']=='Native uneven grass and shallow pebbles');k=r['archive_tag'];co=g[k+'_corners'];of=g[k+'_offsets'];mi=g[k+'_material_index'];wf=np.stack([g[x['archive']]for x in r['actual_shape_keys']]);faces=[co[of[j]:of[j+1]]for j in range(len(mi))];lo=np.asarray([wf[:,x].min(axis=(0,1))for x in faces]);hi=np.asarray([wf[:,x].max(axis=(0,1))for x in faces]);potential=set();cc=0
 for i in range(len(d)-1):
  if d[i+1]<=221:continue
  for t in T:
   a=V[i,t].astype('f8');b=V[i+1,t].astype('f8');l=np.minimum(a.min(1),b.min(1));h=np.maximum(a.max(1),b.max(1));ids=np.flatnonzero(((lo<=h.max(0))&(hi>=l.min(0))).all(1));cc+=len(t)*len(ids)
   if len(ids):j=((lo[ids,None,:]<=h[None,:,:])&(hi[ids,None,:]>=l[None,:,:])).all(2).any(1);potential.update(int(x)for x in ids[j])
 R=dict(scope='Actual unchanged old source low branch cap rays vs changed root roof projected faces: broad unaffected or original/new exact both fans three ray classifications. Existing original old grass/mineral all shape corner face continuous changed-root envelope, any potential held. Distal old skirt/under exactly unchanged, original soil proof preserved; no native/optic.',actual_grade_source_sha256=pin,actual_old_full_root_seal_sha256=sha(prior),actual_all_low_branch_cap_source_points_checked=capcount,actual_cap_rays_proven_unaffected=capdisjoint,actual_cap_rays_exact_rechecked=caprecheck,actual_low_branch_cap_held=held,actual_low_branch_cap_source_pass=not held,actual_old_original_grass_donor_source_sha256=sha(op),actual_old_grass_and_mineral_triangle_polygon_envelope_pairs=cc,actual_old_grass_possible_faces=sorted(x for x in potential if mi[x]==0),actual_old_mineral_possible_faces=sorted(x for x in potential if mi[x]==1),actual_original_old_groundcover_source_separation_pass=not potential,actual_native_and_optics_held=True)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps(R),flush=True)
 if held or potential:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
