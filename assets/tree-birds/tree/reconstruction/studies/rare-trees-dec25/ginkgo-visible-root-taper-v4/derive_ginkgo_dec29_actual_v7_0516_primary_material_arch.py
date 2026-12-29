"""Actual live later Ginkgo primary architecture, not cosmetic fan scaling.
Root-fixed, source-established rings curve with a modest upturned distal
growth direction. Free axial intervals follow measured same-age leader
material-development factor; actual child aperture intervals transform
rigidly with original whole descendants; preserve all source branch clocks,
cross-section radii, root, and unrelated geometry. Candidate source only.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from derive_ginkgo_dec28_actual_young236_primary_subordinate_taper import paired_center
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def unit(x):return x/np.linalg.norm(x)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--out-key',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.out_key.exists(),'fresh actual later architecture')
 src=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Root-Flare-Recession-Source.json','671b8c8b0295a8072060c585ede23409f4d5a16b4b7637864a4582b6c55978a9');need(not src['actual_held_source_stages'],'actual current rooted later source')
 old=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d');rr=next(x for x in old['actual_source_mother_rows']if x['age']==.516);ratio=rr['actual_new_main_top_m']/rr['actual_source_old_main_top_m'];need(.65<ratio<.8,'actual same-stage leader-growth development ratio')
 key=W/'ginkgo-dec29-actual-v7-0516-root-flare-recession/Ginkgo-Dec29-Actual-V7-Root-Flare-Recession-Age-0p516.f32le';need(sha(key)==src['actual_root_stage_rows'][0]['actual_new_geometry_sha256'],'actual exact later root shape');V=np.fromfile(key,'<f4').reshape(-1,3);B=V.copy()
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t=None):q=g/n;need(sha(q)==j['members'][n]['sha256'],'actual source topology');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 m=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));ax=m['axes']
 def rings(i):q=ax[i];k=m['offset'][i];return dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def cols(i):q=ax[i];return [dense[k:k+q['sides']]for k in m['collar_offsets'][i]]
 owner=np.full(len(V),-1,np.int32);primary=np.full(len(ax),-1,np.int32)
 for q in ax:
  i=q['id'];rr0=np.r_[rings(i).ravel(),*(cols(i)or [])];owner[rr0[rr0>=0]]=i
  if q['parent']==0:primary[i]=i
  elif q['parent']>=0:primary[i]=primary[q['parent']]
 need(np.all(owner>=0),'actual source owner for every material vertex')
 selected=[];newborn=[];eligible=np.zeros(len(V),bool)
 # Existing actual lower first-order limbs are disproportionately long
 # relative to corrected leader; only their genuinely free material arcs
 # receive measured developmental ratio, and distal tips subtly turn up.
 for aid in range(8,24):
  q=ax[aid];R=rings(aid);C=np.asarray([paired_center(V,row)for row in R]);seg=np.diff(C,axis=0);s=np.r_[0.,np.cumsum(np.linalg.norm(seg,axis=1))];
  if s[-1]<=.1:newborn.append({'source_axis':aid,'source_birth':q['start'],'actual_current_arc_length_m':float(s[-1]),'scope':'genuine newly extending material retains original exact source, not cosmetically distorted'});continue
  U=s/s[-1];base=unit(C[-1]-C[0]);curlaxis=unit(np.cross(base,[0.,0.,1.]));zaxis=np.array([0.,0.,1.]);pmap={int(k):i for i,row in enumerate(R)for k in row if k>=0}
  rad=float(np.median(np.linalg.norm(V[R[0][R[0]>=0]]-C[0],axis=1)))
  child=[x for x in ax if x['parent']==aid];groups=[(0,1)];apertures={}
  for ch in child:
   c0=cols(ch['id'])[0];loc=np.unique(fi[np.isin(f,c0)]);seats=set()
   for face in loc:
    row=f[o[face]:o[face+1]].tolist()
    for a0,b0 in zip(row,row[1:]+row[:1]):
     for h,j0 in ((a0,b0),(b0,a0)):
      if h in c0 and j0 in pmap:seats.add(pmap[j0])
   need(seats,'actual source child aperture connections');groups.append((min(seats),max(seats)));apertures[ch['id']]=(min(seats),max(seats))
  # Merge overlapping real aperture ranges into actual rigid intervals.
  merged=[]
  for lo,hi in sorted(groups):
   if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
   else:merged.append((lo,hi))
  protected=np.zeros(len(seg),bool)
  # Subtle biological arch: lower older branches gently sag in midshaft
  # then active distal tips turn up toward sky. Upper young branches keep
  # their own native rise and use lesser additional curl. Values are
  # design parameters, not a universal botany measurement.
  agegain=np.clip((.516-q['start'])/.34,0,1);development=1. if aid<=19 else float(smooth((.516-q['start'])/(.46-q['start']+.12)));development=float(np.clip(development,0,1));branchRatio=1.-(1.-ratio)*development;amplitude=(9.+8.*agegain)*development;th=-4.*agegain*development*np.sin(np.pi*U)+amplitude*U**2;tw=3.*np.sin(q['angle'])*U**2*development
  th*=smooth((s-s[1])/max(2*rad,.012));tw*=smooth((s-s[1])/max(2*rad,.012))
  for lo,hi in merged:
   protected[lo:hi]=True
   if lo==0:th[lo:hi+1]=0.;tw[lo:hi+1]=0.
   else:th[lo:hi+1]=float(np.mean(th[lo:hi+1]));tw[lo:hi+1]=float(np.mean(tw[lo:hi+1]))
  def rot(h,a0):return Rotation.from_rotvec(zaxis*math.radians(a0)).as_matrix()@Rotation.from_rotvec(curlaxis*math.radians(h)).as_matrix()
  Rs=[rot(x,y)for x,y in zip(th,tw)];step=[]
  for k,u in enumerate(seg):
   scale=1. if protected[k]else 1.-(1.-branchRatio)*float(smooth((((s[k]+s[k+1])*.5)-s[1])/max(rad*2,.012)))
   rot0=Rs[k] if protected[k]else rot(float((th[k]+th[k+1])*.5),float((tw[k]+tw[k+1])*.5));step.append(rot0@u*scale)
  C1=np.vstack((C[0],C[0]+np.cumsum(step,axis=0)));need(np.max(np.abs(C1[:2]-C[:2]))<1e-12,'actual exact first two root sections')
  Tr=[C1[i]-Rs[i]@C[i]for i in range(len(R))]
  maxrad=0.
  for k,row in enumerate(R):
   ids=row[row>=0];X=V[ids].astype(float);Y=X@Rs[k].T+Tr[k];B[ids]=Y.astype('<f4');eligible[ids]=True
   maxrad=max(maxrad,float(np.max(np.abs(np.linalg.norm(Y-C1[k],axis=1)-np.linalg.norm(X-C[k],axis=1)))))
  need(maxrad<1e-12,'actual original ring radii exactly preserved')
  sub=np.full(len(ax),-1,np.int32)
  for x in ax:
   i=x['id'];j0=x['parent']
   if j0==aid:sub[i]=i
   elif j0>=0:sub[i]=sub[j0]
  childrows=[]
  for ch in child:
   i=ch['id'];lo,hi=apertures[i];need(all(np.max(np.abs(Rs[k]-Rs[lo]))<1e-12 and np.linalg.norm(Tr[k]-Tr[lo])<1e-11 for k in range(lo,hi+1)),'actual common rigid child aperture transform')
   ids=np.flatnonzero(sub[owner]==i);B[ids]=(V[ids].astype(float)@Rs[lo].T+Tr[lo]).astype('<f4');eligible[ids]=True;childrows.append({'source_child_axis':i,'actual_original_parent_aperture_ring_range':[lo,hi],'actual_rigid_rotation':Rs[lo].tolist(),'actual_rigid_translation_m':Tr[lo].tolist(),'actual_descendant_material_point_count':len(ids)})
  need(np.array_equal(B[R[0]],V[R[0]])and np.array_equal(B[R[1]],V[R[1]])and all(np.array_equal(B[x],V[x])for x in cols(aid)),'actual proximal root and collar exact')
  selected.append({'source_primary_axis':aid,'actual_original_birth':q['start'],'actual_source_arch_development':development,'actual_source_branch_free_growth_factor':branchRatio,'actual_original_full_clock':q['full'],'actual_original_arc_length_m':float(s[-1]),'actual_current_arc_length_m':float(np.linalg.norm(np.diff(C1,axis=0),axis=1).sum()),'actual_terminal_curl_degrees':float(th[-1]),'actual_terminal_lateral_sweep_degrees':float(tw[-1]),'actual_original_child_count':len(child),'actual_original_ring_max_radius_error_m':maxrad,'actual_child_aperture_rigid_transforms':childrows,'actual_primary_ring_transforms':[{'ring':k,'rotation':Rs[k].tolist(),'translation_m':Tr[k].tolist()}for k in range(len(R))]})
 changed=np.any(B!=V,axis=1);need(np.all(eligible[changed])and np.array_equal(B[~eligible],V[~eligible]),'actual unaffected root/trunk and unrelated source untouched')
 # Same prior source area and relative normal predicate on actual changed
 # faces both triangulations; local aperture strict crossing not yet tested.
 F0=np.unique(fi[changed[f]]);faces=[f[o[i]:o[i+1]]for i in F0];checks=[]
 for d in (0,1):
  T,F=triangulate(faces,F0,d);X=V[T].astype(float);Y=B[T].astype(float);n0=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);n1=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);oldarea=np.linalg.norm(n0,axis=1);bad=(oldarea>1e-11)&((np.linalg.norm(n1,axis=1)<=1e-11)|(np.sum(n0*n1,axis=1)<0));checks.append({'diag':d,'actual_changed_source_triangle_count':len(T),'actual_new_relative_normal_holds':np.unique(F[bad]).tolist()})
 B.tofile(a.out_key)
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_primary_material_arch','actual_source_root_shape_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Root-Flare-Recession-Source.json'),'actual_previous_geometry_sha256':sha(key),'actual_current_geometry_sha256':sha(a.out_key),'actual_same_age_material_growth_factor':ratio,'actual_changed_source_vertices':int(changed.sum()),'actual_primary_arch_rows':selected,'actual_unaltered_recent_born_source_rows':newborn,'actual_relative_geometry_checks':checks,'actual_held':any(q['actual_new_relative_normal_holds']for q in checks),'scope':'Actual established primary branches and all genuine source descendants later actual .516, real proximal sections/collars untouched, measured free material development intervals with source radius and true child aperture common rigid rotation/translation. Modest physically interpretable source arch design, original clocks fixed. Whole branch contact and source leaf/peer/optic/native after transport held.'}
 a.out.open('x').write(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.out_key),result['actual_held'],[(q['source_primary_axis'],round(q['actual_original_arc_length_m'],2),round(q['actual_current_arc_length_m'],2))for q in selected],flush=True)
if __name__=='__main__':main()
