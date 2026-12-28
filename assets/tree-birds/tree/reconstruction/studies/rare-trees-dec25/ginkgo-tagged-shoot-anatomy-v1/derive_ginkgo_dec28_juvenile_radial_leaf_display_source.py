#!/usr/bin/env python3
"""New reconstruction from exact surviving Ginkgo V3 source; not the lost V60 file.

Ginkgo first-year leader/primary long-shoot single leaves should grow away
from the actual woody material seat. Preserve every existing host, donor,
birth, wind phase, palette, roll and tilt; alter only static azimuth where
the exact old material seat faces inwards. No camera-directed alignment,
no extra leaves or retiming. Candidate source only; native leaf/wood and
full age/wind clearance still mandatory.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
AGES=(.18,.236,.29,.345)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def unit(a):
 a=np.asarray(a,float);n=float(np.linalg.norm(a));need(n>1e-10,'actual noncollapsed material direction');return a/n
def y_direction(tilt,roll,spin):
 # Blender XYZ Euler sends original donor petiole +Y through Rz Ry Rx.
 x=math.sin(roll)*math.sin(tilt);y=math.cos(tilt);z=math.cos(roll)*math.sin(tilt)
 return np.array((math.cos(spin)*x-math.sin(spin)*y,math.sin(spin)*x+math.cos(spin)*y,z))
def signed_delta(a,b):return (b-a+math.pi)%(2*math.pi)-math.pi
def ring_center(V,ids):
 pairs=[];n=len(ids)
 need(n%2==0,'exact first-order and stem material ring has even number of sides')
 for j in range(n//2):
  a,b=int(ids[j]),int(ids[j+n//2])
  if a>=0 and b>=0:pairs.append((V[a].astype(float)+V[b].astype(float))*.5)
 need(len(pairs)>=2,'actual opposing preserved material seats')
 return np.mean(pairs,axis=0)
def actual_radial(V,host,ring,k,rings):
 c=ring_center(V,ring[k]);before=ring_center(V,ring[max(0,k-1)]);after=ring_center(V,ring[min(rings-1,k+1)]);T=unit(after-before)
 d=V[host].astype(float)-c;d-=np.dot(d,T)*T
 return unit(d)
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh ordinary source receipt')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact prior complete Ginkgo V3 cache');doc=json.loads(cm.read_bytes())
 def infile(n):
  f=a.cache/n;rec=doc['members'][n];need(f.is_file() and not f.is_symlink() and f.stat().st_size==rec['bytes'] and sha(f)==rec['sha256'],'exact actual cache member '+n);return f
 meta=json.loads(infile('Source-Geometry-Metadata.json').read_bytes());org=json.loads(infile('Original-Organ-Rows.json').read_bytes());leaves,repro=org
 dense=np.memmap(infile('Dense-Vertex-Map.i32le'),dtype='<i4',mode='r')
 nv=doc['expected_source_counts'][0];axes=meta['axes'];offset=meta['offset'];original_count=len(leaves)
 prim={q['id'] for q in axes if q['order']==1 and q['start']<=.235}
 # Actual source selects first ten nursery leaves and five alternates on
 # each of the established four early primary branches, no spur clusters.
 eligible=[q for q in leaves if (q['branch']==0 and q['spur']==-1) or(q['branch'] in prim and q['spur']==0)]
 need(len(eligible)==30 and len(prim)==4,'exact original material juvenile leaf cohort')
 wood={age:np.memmap(infile('Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le'),dtype='<f4',mode='r',shape=(nv,3)) for age in AGES}
 rows=[];holds=[];old_in=new_in=0
 for q in eligible:
  axis=axes[q['branch']];nr,ns=axis['rings'],axis['sides'];rings=np.asarray(dense[offset[axis['id']]:offset[axis['id']]+nr*ns]).reshape(nr,ns)
  at=np.argwhere(rings==q['host']);need(at.shape==(1,2),'exact original woody material seat belongs to source ring')
  k,j=map(int,at[0]);rad=[]
  for age,V in wood.items():
   if age>=q['age']+.005:
    try:rad.append((age,actual_radial(V,q['host'],rings,k,nr)))
    except RuntimeError as exc:holds.append({'index':q['index'],'age':age,'reason':str(exc)})
  if not rad:continue
  old=np.mean([r for _,r in rad],axis=0);theta=float(q['spin']);old_scores=[float(np.dot(y_direction(q['tilt'],q['roll'],theta),r)) for _,r in rad]
  old_in+=sum(v<0 for v in old_scores)
  delta=0.0
  # Keep physically outward originals exact. For an inward original, use
  # minimal static azimuth shift satisfying every available material date,
  # not a per-frame billboard or a visual/camera direction.
  if min(old_scores)<0:
   candidates=[]
   for i in range(-72,73):
    d=i*math.pi/72;values=[float(np.dot(y_direction(q['tilt'],q['roll'],theta+d),r)) for _,r in rad]
    if all(x>=.35 and x>=y-.02 for x,y in zip(values,old_scores)):candidates.append((abs(d),-min(values),d))
   if candidates:delta=min(candidates)[2]
   else:holds.append({'index':q['index'],'reason':'no single static radial azimuth satisfies all date/preservation bounds','old_dot':old_scores})
  new_scores=[float(np.dot(y_direction(q['tilt'],q['roll'],theta+delta),r)) for _,r in rad];new_in+=sum(v<0 for v in new_scores)
  rows.append({'index':q['index'],'branch':q['branch'],'original_host':q['host'],'original_birth':q['age'],'original_phase':q['phase'],'original_scale':q['scale'],'original_variant':q['variant'],'original_spur':q['spur'],'original_tilt':q['tilt'],'original_roll':q['roll'],'original_spin':theta,'candidate_spin':theta+delta,'actual_material_station':[k,j],'dates':[a for a,_ in rad],'old_petiole_radial_dot':old_scores,'new_petiole_radial_dot':new_scores})
 j={'schema':'anuxeve.ginkgo.dec28-actual-juvenile-radial-leaf-display-source-candidate','exact_cache_manifest_sha256':CACHE,'all_original_leaf_count':original_count,'original_reproductive_count':len(repro),'actual_juvenile_cohort':len(eligible),'candidate_rows':rows,'held':holds,'original_inward_date_rows':old_in,'candidate_inward_date_rows':new_in,'source_only':True,'native_or_optical_acceptance':False,'scope':'Exact material seat based static azimuth candidate only. Existing donors/pivot/host/birth/phase/scale/roll/tilt unchanged. All changed proposals require local physical leaf/wood and full chronology/wind clearance before native integration.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(holds),old_in,new_in,flush=True)
if __name__=='__main__':main()
