"""Actual V7 juvenile branch extension candidate. The V7 leader elongated
less than the original source, while first four early primary subtrees still
retain former disproportionately long shafts. Transfer actual material
leader development factor to axial growth only, preserve ring radii, first
root attachment, all source clocks and rigid descendants; no global claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from derive_ginkgo_dec28_actual_young236_primary_subordinate_taper import paired_center
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual stage geometry')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v7=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d')
 def read(n,t=None):q=g/n;need(sha(q)==j['members'][n]['sha256'],'actual topology');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 m=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));ax=m['axes']
 def rings(i):q=ax[i];k=m['offset'][i];return dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def cols(i):q=ax[i];return [dense[k:k+q['sides']]for k in m['collar_offsets'][i]]
 owner=np.full(dense.max()+1,-1,np.int32)
 for q in ax:
  i=q['id'];rr=np.r_[rings(i).ravel(),*(cols(i)or [])];owner[rr[rr>=0]]=i
 need(np.all(owner>=0),'actual unique primary material ownership')
 a.out.mkdir();reports=[]
 for age in (.345,.404):
  stage=next(q for q in v7['actual_source_mother_rows']if q['age']==age);need(stage['actual_relative_reversed_triangle_count']==0,'selected V7 stage without new relative holds')
  key=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d'/('Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');need(sha(key)==stage['actual_candidate_geometry_sha256'],'actual exact V7 source key');V=np.fromfile(key,'<f4').reshape(-1,3);B=V.copy();selected=[];ratio=stage['actual_new_main_top_m']/stage['actual_source_old_main_top_m'];eligible=np.zeros(len(V),bool)
  for aid in (8,9,10,11):
   q=ax[aid];R=rings(aid);C=np.asarray([paired_center(V,row)for row in R]);seg=np.diff(C,axis=0);s=np.r_[0.,np.cumsum(np.linalg.norm(seg,axis=1))];need(s[-1]>0,'actual living branch extension');r0=float(np.median(np.linalg.norm(V[R[0]]-C[0],axis=1)))
   # Preserve first source-developed proximal ring pair and true collar.
   # Transfer same leader-growth ratio to later extant axial segments,
   # smoothly over one actual root diameter, no fabricated new curvature.
   onset=s[1];w=smooth(((s[:-1]+s[1:])*.5-onset)/(2*r0))
   # Compress only the genuine free material intervals between actual
   # collar apertures. A continuous parent displacement plateau on each
   # aperture preserves every original child and collar's exact geometry.
   pr0={int(p):k for k,row in enumerate(R)for p in row if p>=0};protected=np.zeros(len(seg),bool);protected[0]=True
   for ch in [x for x in ax if x['parent']==aid]:
    c0=cols(ch['id'])[0];loc=np.unique(fi[np.isin(f,c0)]);seats=set()
    for face in loc:
     row=f[o[face]:o[face+1]].tolist()
     for a0,b0 in zip(row,row[1:]+row[:1]):
      for h,j0 in ((a0,b0),(b0,a0)):
       if h in c0 and j0 in pr0:seats.add(pr0[j0])
    need(seats,'true existing child material aperture');protected[min(seats):max(seats)]=True
   w[protected]=0.;delta=np.vstack((np.zeros(3),np.cumsum(seg*((ratio-1)*w)[:,None],axis=0)));need(np.max(np.abs(delta[:2]))<1e-14,'exact first two source sections')
   for k,row in enumerate(R):
    ix=row[row>=0];B[ix]=(V[ix].astype(float)+delta[k]).astype('<f4');eligible[ix]=True
   children=[x for x in ax if x['parent']==aid];subgroup=np.full(len(ax),-1,np.int32)
   for x in ax:
    i=x['id'];j0=x['parent']
    if j0==aid:subgroup[i]=i
    elif j0>=0:subgroup[i]=subgroup[j0]
   # Each real original child and its entire descendant subtree translates
   # with actual parent material aperture mean; collar interpolation follows
   # the actual parent mesh edges, not an arbitrary nearest root.
   prmap={int(p):k for k,row in enumerate(R)for p in row if p>=0}
   for ch in children:
    i=ch['id'];x=ch['t']*(len(R)-1);lo=int(np.floor(x));hi=min(len(R)-1,lo+1);t=x-lo;tr=delta[lo]*(1-t)+delta[hi]*t
    ids=np.flatnonzero(subgroup[owner]==i);B[ids]=(V[ids].astype(float)+tr).astype('<f4');eligible[ids]=True
    c0,c1=cols(i);need(np.all(c0>=0) and np.all(c1>=0),'actual child collar section')
    c0set=set(c0);c1set=set(c1);rel0={int(x):set()for x in c0};rel1={int(x):set()for x in c1}
    loc=np.unique(fi[np.isin(f,np.r_[c0,c1])])
    for k in loc:
     F=f[o[k]:o[k+1]].tolist()
     for aa,bb in zip(F,F[1:]+F[:1]):
      for h,k0 in ((aa,bb),(bb,aa)):
       if h in c0set and k0 in prmap:rel0[h].add(k0)
       if h in c1set and k0 in c0set:rel1[h].add(k0)
    need(all(rel0[x]for x in rel0)and all(rel1[x]for x in rel1),'actual child collar correspondence to parent')
    new0={x:np.mean([delta[prmap[y]] for y in rel0[x]],axis=0)for x in rel0}
    # Rebind rigid subtree to actual original aperture displacement rather than nominal q.t.
    tr=np.mean(list(new0.values()),axis=0);need(max(float(np.linalg.norm(v-tr))for v in new0.values())<1e-11,'actual material aperture constant translation');B[ids]=(V[ids].astype(float)+tr).astype('<f4')
   Cn=C+delta;length=float(np.linalg.norm(np.diff(Cn,axis=0),axis=1).sum())
   need(np.array_equal(B[R[0]],V[R[0]]) and all(np.array_equal(B[x],V[x])for x in cols(aid)),'actual root attachment and collar exact')
   selected.append({'source_primary_axis':aid,'actual_source_branch_birth':q['start'],'actual_source_branch_full_clock':q['full'],'actual_original_length_m':float(s[-1]),'actual_new_length_m':length,'actual_source_local_radius_preserved_m':r0,'actual_original_children':len(children),'actual_protected_material_aperture_segment_count':int(protected.sum()),'actual_free_developing_segment_count':int(np.count_nonzero(w>0))})
  changed=np.any(B!=V,axis=1);need(np.all(eligible[changed])and np.array_equal(B[~eligible],V[~eligible]),'root/trunk and unrelated source exact')
  # Relative orientation of actual changed source faces, both real diagonals.
  # Preserve actual hold, no global self intersection claim.
  aff=np.unique(fi[changed[f]]);checks=[]
  for dia in (0,1):
   tri=[];ids=[]
   for k in aff:
    row=f[o[k]:o[k+1]]
    if dia and len(row)==4:row=np.roll(row,-1)
    for i in range(1,len(row)-1):tri.append((row[0],row[i],row[i+1]));ids.append(k)
   T=np.asarray(tri,np.int32);F=np.asarray(ids);X=V[T].astype(float);Y=B[T].astype(float);n0=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);n1=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);a0=np.linalg.norm(n0,axis=1);a1=np.linalg.norm(n1,axis=1);bad=(a0>1e-11)&((a1<=1e-11)|(np.sum(n0*n1,axis=1)<0))
   checks.append({'diag':dia,'actual_changed_source_triangle_count':len(T),'actual_new_relative_degenerate_or_reversed_faces':np.unique(F[bad]).tolist()})
  out=a.out/f'Ginkgo-Dec29-Actual-V7-Primary-Branch-Balance-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));B.tofile(out)
  reports.append({'actual_age':age,'actual_v7_source_geometry_sha256':sha(key),'actual_new_candidate_geometry_sha256':sha(out),'actual_material_development_factor':ratio,'actual_changed_vertex_count':int(changed.sum()),'actual_primary_branch_rows':selected,'actual_relative_geometry_checks':checks})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_primary_branch_growth_balance_v3','actual_v7_source_sha256':sha(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json'),'actual_stage_rows':reports,'actual_held_stage_ages':[r['actual_age']for r in reports if any(x['actual_new_relative_degenerate_or_reversed_faces']for x in r['actual_relative_geometry_checks'])],'scope':'Source-specific juvenile growth correction, actual original primary centers/radii and true collars, source clocks and existing descendants preserved by rigid local attachment translation. Leader factor is geometry-development design, not universal biological ratio. Relative normal/area check only, no whole branch contact, leaf/host/peer, continuous, native or visual acceptance.'};(a.out/'manifest.json').open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),result['actual_held_stage_ages'],flush=True)
if __name__=='__main__':main()
