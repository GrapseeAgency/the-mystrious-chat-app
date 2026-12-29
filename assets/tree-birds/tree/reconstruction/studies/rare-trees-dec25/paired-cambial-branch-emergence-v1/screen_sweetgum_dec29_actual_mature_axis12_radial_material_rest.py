"""All original mature primary-axis12 shaft leaf actors physically outward
at their existing real material node, scoped host and entire actual crown
AABB neighboring actor comparison. Existing mature donor/IDs/clocks exact.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,rotate_between,geom,wood_contacts,peer_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh mature primary actor source')
 cache=W/'sweetgum-dec28-cold-source/geometry';j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');proof=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9');dat=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances'
 def data(n,t):q=dat/n;need(sha(q)==proof['members'][n]['sha256'],'actual mature instance array');return np.fromfile(q,t)
 def read(n,t=None):q=cache/n;need(sha(q)==j['members'][n]['sha256'],'actual source topology');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 key=W/'sweetgum-dec28-mature-material-candidate/Sweetgum-Dec28-Actual-Adult-Source-Transport-Age-1p000.f32le';need(sha(key)==proof['actual_source_geometry_sha256'],'actual mature source coordinates');V=np.fromfile(key,'<f4').reshape(-1,3);m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4')
 ids=data('SourceActorId.i32le','<i4');host=data('SourceHostId.i32le','<i4');br=data('BranchId.i32le','<i4');var=data('DonorVariant.i32le','<i4');size=data('SourceMatureSummerWeight.f64le','<f8');M=data('RestMatrix.f64le','<f8').reshape(-1,3,3);B=data('WorldBounds.f32le','<f4').reshape(-1,2,3);need(len(ids)==49035,'all original mature source actors')
 donors={}
 for q in dm['actual_all8_original_source_donors']:
  if q['nursery']:continue
  z=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/q['actual_output_file'],q['actual_output_sha256']);donors[q['source_variant']]=(np.asarray(z['vertices']),z['faces'],z['roles'])
 pick=np.flatnonzero(br==12);need(len(pick)==5,'actual all original mature primary-axis12 actors; previous whole first-primary scope held')
 new={};meta=[];newbounds=B.copy()
 for k in pick:
  q=m['axes'][int(br[k])];i=m['offset'][q['id']];ring=d[i:i+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kr,sj,ax,rad,_=ring_basis(V,ring,int(host[k]));dot=float(np.dot(M[k,:,1],rad));row={'source_actor_id':int(ids[k]),'source_branch':int(br[k]),'source_host':int(host[k]),'actual_ring':kr,'actual_ring_side':sj,'actual_radial_dot_before':dot}
  if dot<=0:
   tangent=M[k,:,1]-dot*rad;tangent/=max(np.linalg.norm(tangent),1e-12);direction=rad*.65+tangent*np.sqrt(1-.65**2);direction/=np.linalg.norm(direction);A=rotate_between(M[k,:,1],direction)@M[k];need(np.dot(A[:,1],rad)>.649999,'actual positive material radial petiole')
   vv,_,_=donors[int(var[k])];world=np.asarray(vv*size[k]@A.T+V[host[k]],'<f4');newbounds[k]=np.asarray([world.min(0),world.max(0)]);new[k]=A;row.update(actual_current_rest_matrix=A.tolist(),actual_radial_dot_after=float(np.dot(A[:,1],rad)),actual_exact_original_donor_world_sha256=hashlib.sha256(world.tobytes()).hexdigest())
  meta.append(row)
 lo=np.minimum.reduceat(V[f],off[:-1],axis=0);hi=np.maximum.reduceat(V[f],off[:-1],axis=0);act=np.sum(hi-lo>1e-9,axis=1)>=2
 def get(k,diag):
  row={'index':int(ids[k]),'branch':int(br[k]),'host':int(host[k]),'variant':int(var[k]),'spur':0};A=new.get(k,M[k]);return geom(row,float(size[k]),V,A,lambda kind,var,nur:donors[var],diag)
 reports=[]
 for dia in (0,1):
  bank={}
  for k in new:
   x=get(k,dia);l,h=newbounds[k];cand=np.flatnonzero(act&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(cand)<40000,'unchanged source local face cap');faces={int(i):f[off[i]:off[i+1]]for i in cand};ss,ff=triangulate(list(faces.values()),list(faces),dia);_,ff,T=valid(V,ss,ff);hold,e=wood_contacts(x,T,ff,faces)if len(T)else(set(),0)
   near=np.flatnonzero(np.all((newbounds[:,0]<=h+1e-9)&(newbounds[:,1]>=l-1e-9),axis=1));peer={}
   for z in near:
    if z==k:continue
    if z not in bank:bank[z]=get(z,dia)
    h0=peer_contacts(x,bank[z])
    if h0:peer[int(ids[z])]=sorted(h0)
   reports.append({'source_id':int(ids[k]),'diag':dia,'actual_local_source_face_count':len(cand),'actual_local_source_triangle_count':len(T),'actual_intentional_true_seat_contacts':e,'actual_all_crown_actor_bounds_peer_overlap_count':len(near)-1,'actual_held_wood_pairs':sorted(hold),'actual_held_peer_pairs':peer})
 result={'schema':'anuxeve.sweetgum.dec29.actual_mature_axis12_radial_material_rest','actual_mature_stage_geometry_sha256':sha(key),'actual_instance_table_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json'),'actual_all_mature_first_primary_actors':meta,'actual_source_corrected_inward_or_tangent_actor_count':len(new),'actual_other_original_source_actors_unchanged':len(ids)-len(new),'actual_current_source_scoped_checks':reports,'actual_held_rows':[r for r in reports if r['actual_held_wood_pairs']or r['actual_held_peer_pairs']],'scope':'All original primary-axis12 actors assessed using exact opposed material ring radial basis; only inward/tangent actor rest rotation candidate, exact original donor/size/seat/clocks. Against actual local wood and all 49,035 actual mature actor bounds, checked targets only. No global physical or native/art claim.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(new),len(result['actual_held_rows']),flush=True)
if __name__=='__main__':main()
