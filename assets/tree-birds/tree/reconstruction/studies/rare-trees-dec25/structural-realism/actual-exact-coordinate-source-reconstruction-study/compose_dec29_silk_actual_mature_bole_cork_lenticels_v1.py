"""Raised cork dots/dashes on exact mature Albizia bole V5 surface, not
generic fissures or image-based bark. Botanical morphology: USDA SRS
gtr_srs062 pp 10–11 and Virginia Tech dendrology fact166. Numerical
sizes/density are illustrative, not empirical specimen measurement.
Each small closed solid must physically intersect only its actual source
support triangle, with conservative whole original wood/leaf exclusion."""
import json,sys,collections,math
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs,CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 H=D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5';a=need(H/'silk-mature-bole-source-coherent-radial-growth.npz','12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5');ar=need(H/'silk-mature-bole-source-coherent-radial-growth-receipt.json','106ab5810785f9e8f1336b77f9309c86ee885ffadb7a0e7952a8fc4c4987dfd7');W=need(D/'dec29-silk-coherent-radial-growth-wood-external-v2/silk-coherent-radial-growth-wood-external-receipt.json','07efaf73d60615d45b0b673be683859e59cfa4635ea6a237f6c3a108d9bde931');L=need(D/'dec29-silk-coherent-radial-growth-leaf-external-v1/silk-coherent-radial-growth-leaf-external-receipt.json','5d68a6691cf84ce2fa193a23b1d7c8424f60907a282786067a10cbc44256c901');assert all(json.loads(p.read_bytes())['actual_changed_external_no_introduced_pairs']for p in(W,L))
 P=need(D/'dec29-silk-moving-ray-root-physical-cortex-relief-v1/silk-moving-ray-root-physical-cortex-relief.npz','afd52150f656200e16941e88573892f151b94eb7bf348a0d24a90dcac75f25ef');C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');Q=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a');Z=np.load(a);B=np.load(P);X=np.load(C);Y=np.load(Q);assert np.array_equal(Z['actual_old_physical_cortex_vertices'],B['vertices'])
 v=Z['actual_new_physical_cortex_vertices'].astype('f8');F=Z['actual_physical_cortex_triangles'];T=v[F];cent=T.mean(1);cross=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);norm=np.linalg.norm(cross,axis=1);N=cross/norm[:,None];sizes=np.linalg.norm(T-np.roll(T,-1,axis=1),axis=2);inr=norm/sizes.sum(1)
 raw=Z['actual_new_raw_wood'];o=Z['actual_raw_wood_ring_offsets'];sh=Z['actual_raw_wood_ring_shapes'];tr=raw[o[0]:o[1]].reshape(*sh[0],3);cc=tr.mean(1);rr=np.linalg.norm(tr-cc[:,None],axis=2).mean(1);centcurve=PchipInterpolator(cc[:,2],cc[:,:2],axis=0);radcurve=PchipInterpolator(cc[:,2],rr);d=cent[:,:2]-centcurve(cent[:,2]);r=np.linalg.norm(d,axis=1);dot=np.sum(N[:,:2]*d,axis=1)/np.maximum(r,1e-9);weight=B['old_cortex_weight'][F].mean(1);eligible=np.flatnonzero((cent[:,2]>.28)&(cent[:,2]<2.85)&(abs(r-radcurve(cent[:,2]))<.025)&(dot>.63)&(weight>.65)&(inr>.0018))
 # Complete conservative external raw axis bounds and complete old compound bounds.
 other=[raw[o[i]:o[i+1]].astype('f8')for i in range(7,len(sh))if i not in (451,459)];wb=np.asarray([[r.min(0),r.max(0)]for r in other]);loc=X['source_actor_world_locations'][0];basis=X['source_actor_world_basis'][0];var=X['source_actor_donor_variants'];corn={}
 for k in range(2,7):
  t=f'donor_{k}';u=np.concatenate((Y[t+'_root_vertices'],Y[t+'_distal_vertices']));lo=u.min(0);hi=u.max(0);corn[k]=np.array([[x,y,z]for x in(lo[0],hi[0])for y in(lo[1],hi[1])for z in(lo[2],hi[2])])
 lb=np.asarray([[q.min(0),q.max(0)]for i,k in enumerate(var)for q in[corn[int(k)]@basis[i].T+loc[i]]])
 K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];step=.025;L0=T.min(1);H0=T.max(1);lower=np.floor((L0-tol)/step).astype('i4');upper=np.floor((H0+tol)/step).astype('i4');G=collections.defaultdict(list)
 for i in range(len(T)):
  x0,y0,z0=lower[i];x1,y1,z1=upper[i]
  if H0[i,2]<.27 or L0[i,2]>2.86:continue
  for x in range(x0,x1+1):
   for y in range(y0,y1+1):
    for z in range(z0,z1+1):G[x,y,z].append(i)
 def bbox_candidates(mn,mx):
  a=np.floor((mn-tol)/step).astype(int);b=np.floor((mx+tol)/step).astype(int);ids=set()
  for x in range(a[0],b[0]+1):
   for y in range(a[1],b[1]+1):
    for z in range(a[2],b[2]+1):ids.update(G.get((x,y,z),()))
  q=np.asarray(sorted(ids),'i4');return q[np.all((H0[q]>=mn-tol)&(L0[q]<=mx+tol),axis=1)]
 def overlaps(box,mn,mx):return bool(np.any(np.all((box[:,0]<=mx+tol)&(box[:,1]>=mn-tol),axis=1)))
 # Deterministic weighted random ordering gives irregular plausible surface distribution.
 rng=np.random.default_rng(535741);order=eligible[np.argsort(-np.log(rng.uniform(1e-8,1.,len(eligible)))/norm[eligible],kind='stable')];rows=[];verts=[];faces=[];colors=[];prior=[];sp=collections.defaultdict(list);qstep=.009;reject=collections.Counter();theta=np.arange(10)*2*np.pi/10
 def patch(c,n,dx,dy,l,w,h):
  v0=[];f=[]
  # Closed slightly raised lenticel lenticular geometry; buried thin base
  # intersects only designated actual woody support triangle.
  for scale,z in ((1.,-.000055),(.67,.45*h)):
   v0.extend((c+scale*(l*np.cos(theta)[:,None]*dx+w*np.sin(theta)[:,None]*dy)+z*n).tolist())
  v0 += [(c-.000055*n).tolist(),(c+h*n).tolist()]
  for i in range(10):
   j=(i+1)%10;f.extend([[20,j,i],[i,j,i+10],[j,j+10,i+10],[21,i+10,j+10]])
  return np.asarray(v0,'f4'),np.asarray(f,'i4')
 for i in order:
  c=cent[i];n=N[i];key=np.floor(c/qstep).astype(int);near=[]
  for x in range(key[0]-1,key[0]+2):
   for y in range(key[1]-1,key[1]+2):
    for z in range(key[2]-1,key[2]+2):near.extend(sp.get((x,y,z),()))
  if any(np.linalg.norm(c-prior[j])<.008 for j in near):reject['peer_spacing']+=1;continue
  long=B['actual_bark_longitudinal_tangent'][F[i]].mean(0).astype('f8');long=unit(long-n*(long@n));trans=unit(np.cross(long,n));alpha=float(rng.uniform(-.4,.4));dx=unit(trans*np.cos(alpha)+long*np.sin(alpha));dy=unit(np.cross(n,dx));length=float(rng.uniform(.00075,.002));width=float(rng.uniform(.00032,.00073));height=float(rng.uniform(.000075,.00022))
  # Centroid distance to each actual triangle edge is altitude/3.
  # Keep complete lenticel projection inside triangle by strict margin.
  margin=min(float(norm[i]/(3*s))for s in sizes[i])
  if length+.00015>=margin:reject['triangle_support_margin']+=1;continue
  u,f=patch(c,n,dx,dy,length,width,height);tri=u.astype('f8')[f];mn=tri.min((0,1));mx=tri.max((0,1))
  if overlaps(wb,mn,mx)or overlaps(lb,mn,mx):reject['external_raw_or_complete_leaf_broad']+=1;continue
  ix=bbox_candidates(mn,mx);nn,hit=fastpairs(tri,T[ix],K);ids=ix[hit[:,1]]if len(hit)else np.empty(0,int)
  if not len(ids)or np.any(ids!=i):reject['actual_cortex_own_support_contact_or_other_hit']+=1;continue
  # Real source base support and exact finite closure; peer boxes
  # separated by physical spacing, no artificial floating lenticels.
  edges=collections.Counter(tuple(sorted((int(a),int(b))))for q in f for a,b in zip(q,np.roll(q,-1)));assert all(x==2 for x in edges.values())and len(u)-len(edges)+len(f)==2
  tt=u.astype('f8')[f];signed=float(np.einsum('ij,ij->i',tt[:,0]-c,np.cross(tt[:,1]-c,tt[:,2]-c)).sum()/6);assert signed>0
  base=B['color_linear'][F[i]].mean(0).astype('f8');delta=float(rng.uniform(.038,.081));color=np.clip(base+np.array([delta,delta*1.03,delta*1.05]),0,1).astype('f4')
  idx=len(prior);sp[tuple(key)].append(idx);prior.append(c);off=len(verts)*len(u);verts.append(u);faces.append(f+off);colors.append(np.tile(color,(len(u),1)));rows.append(dict(actual_source_face=int(i),actual_center=c.tolist(),actual_half_length_m=length,actual_half_width_m=width,actual_raised_height_m=height,actual_face_edge_margin_m=margin,actual_narrow_pairs=nn,actual_intended_own_triangle_contacts=int(len(ids)),actual_nonown_triangle_contacts=0,actual_cork_linear_color=color.tolist()))
  if len(rows)>=1100:break
 assert len(rows)>300;V=np.concatenate(verts);FF=np.concatenate(faces);Cl=np.concatenate(colors);assert len(V)==len(rows)*22 and len(FF)==len(rows)*40;assert not out.exists();out.mkdir();p=out/'silk-actual-mature-bole-cork-lenticels.npz';arr=dict(actual_lenticel_vertices=V,actual_lenticel_triangles=FF,actual_lenticel_color_linear=Cl,actual_source_face_ids=np.array([r['actual_source_face']for r in rows],'i4'),actual_source_center_m=np.asarray(prior,'f4'));np.savez_compressed(p,**arr);rec=out/'silk-actual-mature-bole-cork-lenticels-receipt.json';rec.write_text(json.dumps(dict(scope='Illustrative anatomically rooted raised cork dots and short dashes on actual mature Albizia V5 physical cortical surface, USDA SRS gtr_srs062 and Virginia Tech fact166 support smooth gray-brown bark with raised cork dots/dashes. Dimensions/density are authored physically plausible illustrative source, not measured species specimen. Closed lenticel microgeometry physically intersects only exact designated source support triangle; external old raw/complete leaf bounds absent. No native, zoomed optical or production art claim.',reference_urls=['https://www.srs.fs.usda.gov/pubs/gtr/gtr_srs062.pdf','https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=166'],source_hashes={str(x.relative_to(R)):sha(x)for x in(a,ar,W,L,P,C,Q,CK)},actual_source_pass=True,actual_eligible_source_faces=len(eligible),actual_lenticel_count=len(rows),actual_all_patches_closed=True,actual_old_source_geometry_unchanged=True,actual_complete_old_wood_leaf_broad_exclusion=True,actual_peer_min_spacing_m=.008,actual_rejections=dict(reject),actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(rec),sha(p),len(rows),len(eligible),dict(reject),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
