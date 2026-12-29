"""Transport every same source Sweetgum leaf and fruit and wood grain after
actual qualified material primary arch source. No source actor deletion,
new clock or cosmetic scaling; remaining all-body contacts held."""
import argparse,json,hashlib,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'new source only')
 src=pin(D/'Sweetgum-Dec29-Actual-Mature-Terminal-Yard-Native-Source.json','53f13c086ba7474be47ab7d9d89497be83390912edc7bfb4b8a6b1bfa4b24c5f')
 arch=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Material-Curve-Source.json','d6872b979dd132e8f7799076cf201c995823a83691240c62deba1d4700f0e4a9')
 repair=pin(D/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two-Source.json','94ba65853e5a8e612a6cd21682f7afc1cae05ba19cef9001fc9e62fcfee76990');need(not repair['actual_held'],'actual all source relative normals qualified')
 R=W/'sweetgum-dec29-actual-mature-terminal-yard-native-source';key=W/'Sweetgum-Dec29-Actual-Mature-Living-Leader-Curve-Float-Material-Repair-Two.f32le';need(sha(key)==repair['actual_representable_source_geometry_sha256'],'actual exact repaired source geometry')
 def rd(root,m,n,t):q=root/n;need(sha(q)==m['members'][n]['sha256'],'exact '+n);return np.fromfile(q,t)
 previous=pin(D/'Sweetgum-Dec29-Actual-Mature-Irregular-Arch-Actors-Hull-Source.json','08cec48375a17c514904de78ee302f023b70597303b01f0b35bf72448c890de2');prior=W/'Sweetgum-Dec29-Actual-Mature-Irregular-Primary-Arch-Float-Material-Repair.f32le';need(sha(prior)==previous['actual_repaired_wood_source_sha256'],'actual prior material source');V=np.fromfile(prior,'<f4').reshape(-1,3);X=np.fromfile(key,'<f4').reshape(-1,3)
 g=W/'sweetgum-dec28-cold-source/geometry';m=pin(g/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');dd=rd(g,m,'Dense-Vertex-Map.i32le','<i4');meta=pin(g/'Source-Geometry-Metadata.json',m['members']['Source-Geometry-Metadata.json']['sha256']);ax=meta['axes']
 def ring(i):q=ax[i];k=meta['offset'][i];return dd[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 owner=np.full(len(V),-1,np.int32);rot=np.tile(np.eye(3),(len(V),1,1))
 for q in ax:
  i=q['id'];ids=np.r_[ring(i).ravel(),*[dd[k:k+q['sides']]for k in meta['collar_offsets'][i]]];owner[ids[ids>=0]]=i
 owner[290461:src['actual_prior_vertices']]=0;extra=src['actual_prior_vertices'];caps={}
 for q in src['actual_live_cap_rows']:
  ids=np.arange(extra,extra+q['actual_new_vertex_count']);owner[ids]=q['source_axis'];caps[q['source_axis']]=ids;extra+=len(ids)
 need(extra==len(V)and np.all(owner>=0),'all actual original material owner rows exact')
 R0=ring(0);dr=arch['actual_main_ring_transforms'];need(len(R0)==len(dr),'exact original main source ring rotations')
 for row,q in zip(R0,dr):rot[row[row>=0]]=q['rotation']
 if 0 in caps:rot[caps[0]]=dr[-1]['rotation']
 sub=np.full(len(ax),-1,np.int32)
 for q in ax:
  j=q['id'];parent=q['parent']
  if parent==0:sub[j]=j
  elif parent>=0:sub[j]=sub[parent]
 for q in arch['actual_child_aperture_transforms']:
  ids=np.flatnonzero(sub[owner]==q['source_child_axis']);need(len(ids)==q['actual_descendant_material_point_count'],'same exact material subtree');rot[ids]=q['actual_rigid_rotation']
 need(np.max(np.abs(rot@rot.transpose(0,2,1)-np.eye(3)))<1e-12,'exact rigid material local transport')
 inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9')
 dat=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances';old=W/'sweetgum-dec29-actual-mature-whole-source';priorActors=W/'sweetgum-dec29-actual-mature-irregular-arch-actors-hull';ids=rd(dat,inst,'SourceActorId.i32le','<i4');h=rd(dat,inst,'SourceHostId.i32le','<i4');var=rd(dat,inst,'DonorVariant.i32le','<i4');w=rd(dat,inst,'SourceMatureSummerWeight.f64le','<f8');M=rd(priorActors,previous,'MatureLeafRest.f64le','<f8').reshape(-1,3,3);seat=rd(priorActors,previous,'MatureLeafHostPosition.f32le','<f4').reshape(-1,3);need(np.array_equal(seat,V[h])and len(ids)==49035,'all original actors material seats')
 M1=rot[h]@M;seat1=X[h]
 dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9');B=np.empty((len(ids),2,3),'<f4');hullrows=[]
 for q in dm['actual_all8_original_source_donors']:
  if q['nursery']:continue
  d=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/q['actual_output_file'],q['actual_output_sha256']);v=np.asarray(d['vertices'],float);hull=ConvexHull(v);need(np.max(v@hull.equations[:,:3].T+hull.equations[:,3])<1e-12,'actual every donor vertex inside exact source hull');hullrows.append({'variant':q['source_variant'],'full_count':len(v),'actual_hull_vertex_count':len(hull.vertices),'actual_hull_source_vertex_ids':hull.vertices.tolist()});v=v[hull.vertices];I=np.flatnonzero(var==q['source_variant'])
  for j in range(0,len(I),256):
   ix=I[j:j+256];P=(v[None,:,:]@M1[ix].transpose(0,2,1))*w[ix,None,None]+seat1[ix,None,:];P=P.astype('<f4');B[ix,0]=P.min(1);B[ix,1]=P.max(1)
 # Recompute actual wood orientation grain projectors using same exact local
 # material rotations; lower roots and bark patch unchanged where identity.
 dg=rd(priorActors,previous,'GrainProjectorDiagonal.f32le','<f4').reshape(-1,3);off=rd(priorActors,previous,'GrainProjectorOffDiagonal.f32le','<f4').reshape(-1,3);P=np.zeros((len(V),3,3),float);i=np.arange(3);P[:,i,i]=dg
 for j,(u,v) in enumerate(((0,1),(0,2),(1,2))):P[:,u,v]=P[:,v,u]=off[:,j]
 P1=rot@P@rot.transpose(0,2,1);need(np.max(np.abs(np.trace(P1,axis1=1,axis2=2)-np.trace(P,axis1=1,axis2=2)))<1e-10,'actual preserved grain trace')
 # Fruit maintains gravity pendant rotation; material source site moves,
 # exact donor weight/clock/identity and previous fruit source retained.
 fv=rd(old,full,'MatureFruitDonor.f64le','<f8').reshape(-1,3);fr=[];fb=[]
 for q in full['actual_mature_current_fruit_rows']:
  j=q['source_host'];M0=np.asarray(q['source_calm_pendant_rest']);Z=(fv*q['source_weight']@M0.T+X[j]).astype('<f4');fr.append(dict(q,actual_new_world_sha256=dig(Z),actual_current_host_m=X[j].tolist()));fb.append([Z.min(0),Z.max(0)])
 # Real full geometry camera fit. Root and original terrain unchanged.
 corners=np.concatenate((B,np.asarray(fb,'<f4')));Q=np.vstack((X,*[np.where(np.asarray(z)[None,:],corners[:,1],corners[:,0])for z in itertools.product((0,1),repeat=3)]));center=(Q.min(0)+Q.max(0))*.5;C=np.asarray([2.8,-3.6,1.4]);C/=np.linalg.norm(C);right=np.cross(-C,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-C);A=Q-center;x=A@right;y=A@up;z=A@C;tv=36/(2*52);th=tv*360/540;fraction=.88;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(depth.min()>0 and np.max(np.abs(ndc))<=fraction+1e-12,'whole current actual body fits')
 a.outdir.mkdir();members={}
 for n,A,t in [('MatureLeafRest.f64le',M1,'<f8'),('MatureLeafHostPosition.f32le',seat1,'<f4'),('MatureLeafBounds.f32le',B,'<f4'),('GrainProjectorDiagonal.f32le',P1[:,i,i],'<f4'),('GrainProjectorOffDiagonal.f32le',P1[:,[0,0,1],[1,2,2]],'<f4')]:
  p=a.outdir/n;np.ascontiguousarray(A,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.sweetgum.dec29.actual.mature.living.leader.actors.hull.source','actual_repaired_wood_source_sha256':sha(key),'actual_prior_arch_actor_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Irregular-Arch-Actors-Hull-Source.json'),'actual_original_actor_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json'),'actual_exact_affine_bound_hull_rows':hullrows,'actual_actor_count':len(ids),'actual_actor_ids_sha256':dig(ids,'<i4'),'actual_actor_hosts_sha256':dig(h,'<i4'),'actual_actor_weight_sha256':dig(w,'<f8'),'actual_actor_moved_count':int(np.any(seat1!=seat,axis=1).sum()),'actual_current_fruit_rows':fr,'actual_source_camera_fit':{'location_m':(center+dist*C).tolist(),'target_m':center.tolist(),'lens_mm':52,'normalized_screen_bounds':[ndc.min(0).tolist(),ndc.max(0).tolist()]},'members':members,'scope':'Actual all original 49035 leaf actors and180 fruit transported to same living material seats; original donor meshes, weight, age and annual clocks unchanged. Local grain direction rotates through exact material transfer. All broad crown contact, actual new illumination bands, native and artist acceptance remain held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(ids),out['actual_actor_moved_count'])
if __name__=='__main__':main()
