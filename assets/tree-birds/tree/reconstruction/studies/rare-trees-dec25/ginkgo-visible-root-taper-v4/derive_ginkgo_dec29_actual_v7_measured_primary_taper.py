"""Physically source-bound proximal primary taper: monotone cubic actual
cambial-radius profile between real protected material stations, no arbitrary
branch shortening, original eccentric cross-sections/clock/leaf seats exact.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from derive_ginkgo_dec28_actual_young236_primary_subordinate_taper import prepare,paired_center,measured_radius
from screen_sweetgum_dec28_actual_age0236_taper_and_root_grade import pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh source material taper')
 g=W/'ginkgo-dec28-v3-cache-cold';j,p0,plans,hosts=prepare(g);v7=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d')
 def read(n,t):q=g/n;need(sha(q)==j['members'][n]['sha256'],'actual topology source');return np.fromfile(q,t)
 off=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));a.out.mkdir();stage=[]
 for age in (.345,.404):
  old=next(q for q in v7['actual_source_mother_rows']if q['age']==age);need(old['actual_relative_reversed_triangle_count']==0,'only distinct no-geometry-relative-hold V7 source ages')
  key=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d'/('Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');need(sha(key)==old['actual_candidate_geometry_sha256'],'actual source key');V=np.fromfile(key,'<f4').reshape(-1,3);B=V.copy();local=np.zeros(len(V),bool);eligible=np.zeros(len(V),bool);rows=[]
  for q in plans:
   need('held'not in q,'actual free source proximal domain');r=q['child'];end=q['end'];C=np.asarray([paired_center(V,x)for x in r[:end+2]]);s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];radius=np.asarray([measured_radius(V,x)for x in r[:end+2]]);need(np.all(np.diff(radius)<=0),'actual original source monotonic proximal radius')
   # Endpoint slopes from actual radius/arc intervals. Fritsch-Carlson
   # clamp preserves monotonicity, ring0 and end, original eccentricity.
   L=s[end];t=s[:end+1]/L;m0=(radius[1]-radius[0])/(s[1]-s[0]);m1=(radius[end+1]-radius[end])/(s[end+1]-s[end]);sec=(radius[end]-radius[0])/L;alpha=m0/sec;beta=m1/sec;need(alpha>=0 and beta>=0,'monotonic measured endpoint direction')
   if alpha*alpha+beta*beta>9:factor=3/np.sqrt(alpha*alpha+beta*beta);m0*=factor;m1*=factor
   new=(2*t**3-3*t**2+1)*radius[0]+(t**3-2*t**2+t)*L*m0+(-2*t**3+3*t**2)*radius[end]+(t**3-t**2)*L*m1
   need(np.all(np.diff(new)<0),'actual continuous monotone branch taper')
   for k in range(1,end):
    x=r[k];need(np.all(x>=0) and not set(x)&hosts,'actual unoccupied original material ring');B[x]=(C[k]+(V[x].astype(float)-C[k])*(new[k]/radius[k])).astype('<f4');eligible[x]=True
   loc=np.r_[q['collar0'],q['collar1'],r[:end+2].ravel()];local[loc[loc>=0]]=True
   need(np.array_equal(B[r[0]],V[r[0]])and np.array_equal(B[r[end]],V[r[end]])and np.array_equal(B[q['collar0']],V[q['collar0']])and np.array_equal(B[q['collar1']],V[q['collar1']]),'true collar, root and protected endpoints intact')
   med=[measured_radius(B,row)for row in r[:end+1]];need(np.max(np.abs(np.asarray(med)-new))<2e-6,'actual physical radius achieved')
   rows.append({'source_axis':q['axis'],'actual_free_internal_material_ring_count':end-1,'actual_original_radius_m':radius[:end+1].tolist(),'actual_new_measured_radius_m':med,'actual_arc_stations_m':s[:end+1].tolist(),'actual_first_derivative_radius_per_m':m0,'actual_last_derivative_radius_per_m':m1,'actual_original_centerline_max_residual_m':float(max(np.linalg.norm(paired_center(B,x)-paired_center(V,x))for x in r[:end+1]))})
  ch=np.any(B!=V,axis=1);need(np.all(eligible[ch])and np.array_equal(B[~eligible],V[~eligible])and np.array_equal(B[list(hosts)],V[list(hosts)]),'actual all original organ nodes, nonfree material exact')
  affected=np.unique(fi[ch[f]]);faces=np.unique(fi[local[f]]);faces=np.asarray([i for i in faces if np.all(local[f[off[i]:off[i+1]]])]);need(set(affected)<=set(faces),'actual local source affected domain')
  checks=[]
  for diag in (0,1):
   tri=[];role=[];ids=[]
   for i in faces:
    row=f[off[i]:off[i+1]]
    if diag and len(row)==4:row=np.roll(row,-1)
    for k in range(1,len(row)-1):tri.append((row[0],row[k],row[k+1]));role.append(2 if i in affected else 1);ids.append(i)
   T=np.asarray(tri);role=np.asarray(role);F=np.asarray(ids);h0=pairs(V,T,role,F);h1=pairs(B,T,role,F);checks.append({'diag':diag,'actual_local_triangles':len(T),'actual_prior_strict_pairs':len(h0),'actual_new_strict_pairs':len(h1),'actual_added_pair_ids':sorted(h1-h0)})
  out=a.out/f'Ginkgo-Dec29-Actual-V7-Measured-Primary-Taper-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));B.tofile(out)
  stage.append({'actual_age':age,'actual_v7_geometry_sha256':sha(key),'actual_candidate_geometry_sha256':sha(out),'actual_changed_material_vertex_count':int(ch.sum()),'actual_primary_source_rows':rows,'actual_local_contact_checks':checks})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_measured_primary_taper','actual_stage_rows':stage,'actual_held_source_stages':[q['actual_age']for q in stage if any(x['actual_added_pair_ids']for x in q['actual_local_contact_checks'])],'scope':'Distinct measured local proximal monotone taper on exact V7 .345/.404 base source, preserving original true collar/first/protected ring, all living leaf/reproductive seats, centerline and irregular cross-section profile. No branch-length candidate integration, whole branch, native or artistry claim.'};(a.out/'manifest.json').open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),result['actual_held_source_stages'],flush=True)
if __name__=='__main__':main()
