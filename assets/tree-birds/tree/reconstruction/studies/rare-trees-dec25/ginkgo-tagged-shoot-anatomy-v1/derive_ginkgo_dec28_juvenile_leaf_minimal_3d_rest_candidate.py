#!/usr/bin/env python3
"""Resolve only exact held spin-only juvenile leaf seats with minimal physical
3D rest rotation. A real petiole +Y emerges outward from actual persistent
wood seat, preserving original leaf donor, pivot, host, age, phase, scale.
Rotate whole donor rigidly without scaling or camera-facing. Keep exact
previous 11 spin-only positive candidates. Native geometry and contact still
held; this is an anatomical source candidate, not full art acceptance.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_juvenile_radial_leaf_display_source import CACHE,AGES,sha,need,unit,actual_radial
PARENT='a19d5a81b2f3e7ddb8a9746eef7cea99d2f512ebb8d400e1f0d7044edcfd0123'
def matrix(x,y,z):
 c,s=math.cos,math.sin
 return np.array([[c(z)*c(y),c(z)*s(y)*s(x)-s(z)*c(x),c(z)*s(y)*c(x)+s(z)*s(x)],[s(z)*c(y),s(z)*s(y)*s(x)+c(z)*c(x),s(z)*s(y)*c(x)-c(z)*s(x)],[-s(y),c(y)*s(x),c(y)*c(x)]])
def euler(R):
 y=math.asin(float(np.clip(-R[2,0],-1.,1.)));need(abs(math.cos(y))>1e-7,'non singular exact Euler XYZ')
 return [math.atan2(R[2,1],R[2,2]),y,math.atan2(R[1,0],R[0,0])]
def rigid_axis_angle(axis,t):
 x,y,z=axis;K=np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
 return np.eye(3)+math.sin(t)*K+(1.-math.cos(t))*(K@K)
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--parent',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists() and sha(a.parent)==PARENT,'exact prior spin-only source result')
 prior=json.loads(a.parent.read_bytes());need(prior['exact_cache_manifest_sha256']==CACHE and prior['candidate_inward_date_rows']==16 and len(prior['held'])==5,'actual prior held source roster')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original Ginkgo V3 cache');doc=json.loads(cm.read_bytes())
 def member(name):
  f=a.cache/name;rec=doc['members'][name];need(f.is_file() and not f.is_symlink() and f.stat().st_size==rec['bytes'] and sha(f)==rec['sha256'],'actual source cache '+name);return f
 meta=json.loads(member('Source-Geometry-Metadata.json').read_bytes());dense=np.memmap(member('Dense-Vertex-Map.i32le'),dtype='<i4',mode='r');axes=meta['axes'];offset=meta['offset']
 nv=doc['expected_source_counts'][0];wood={age:np.memmap(member('Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le'),dtype='<f4',mode='r',shape=(nv,3)) for age in AGES}
 held={q['index'] for q in prior['held']};rows=[];newheld=[];oldin=newin=0
 for base in prior['candidate_rows']:
  if base['index'] not in held:continue
  q=axes[base['branch']];nr,ns=q['rings'],q['sides'];i,j=base['actual_material_station'];ring=dense[offset[q['id']]:offset[q['id']]+nr*ns].reshape(nr,ns);need(int(ring[i,j])==base['original_host'],'old material seat')
  radial=[actual_radial(wood[age],base['original_host'],ring,i,nr) for age in base['dates']]
  R=matrix(base['original_tilt'],base['original_roll'],base['original_spin']);old=R[:,1];scores=[float(np.dot(old,r)) for r in radial];need(np.allclose(scores,base['old_petiole_radial_dot'],rtol=0,atol=1e-12),'exact old donor orientation reproduced')
  oldin+=sum(x<0 for x in scores);mean=unit(np.mean(radial,axis=0));delta=math.acos(float(np.clip(old@mean,-1.,1.)));N=unit(np.cross(old,mean))
  # Rotate existing donor along shortest great-circle arc toward the actual
  # average material normal. First feasible .35 dot with *all* source dates
  # preserves as much original blade roll as is geometrically possible.
  def qualifies(t):return min(float((rigid_axis_angle(N,t)@old)@r) for r in radial)>=.35
  if not qualifies(delta):
   newheld.append(base['index']);newin+=sum(x<0 for x in scores);continue
  lo,hi=0.,delta
  for q0 in range(56):
   mid=.5*(lo+hi)
   if qualifies(mid):hi=mid
   else:lo=mid
  T=rigid_axis_angle(N,hi)@R;angles=euler(T);replay=matrix(*angles);need(np.max(np.abs(replay-T))<1e-10 and abs(np.linalg.det(T)-1.)<1e-11,'rigid donor transform exact Euler replay')
  result=[float(T[:,1]@r) for r in radial];need(min(result)>=.35-1e-12,'all actual early material dates outward')
  newin+=sum(x<0 for x in result)
  rows.append({'index':base['index'],'branch':base['branch'],'original_host':base['original_host'],'original_birth':base['original_birth'],'original_phase':base['original_phase'],'original_scale':base['original_scale'],'original_variant':base['original_variant'],'original_spur':base['original_spur'],'original_angles':[base['original_tilt'],base['original_roll'],base['original_spin']],'candidate_angles':angles,'actual_rigid_angle_degrees':math.degrees(hi),'actual_material_station':base['actual_material_station'],'dates':base['dates'],'old_petiole_radial_dot':scores,'new_petiole_radial_dot':result})
 need(len(rows)+len(newheld)==5,'exact held roster complete')
 out={'schema':'anuxeve.ginkgo.dec28-actual-juvenile-minimal-3d-rest-candidate','prior_spin_only_source_sha256':PARENT,'exact_cache_manifest_sha256':CACHE,'new_3d_candidates':rows,'remaining_held':newheld,'prior_held_inward_date_rows':oldin,'new_held_inward_date_rows':newin,'prior_11_spin_only_candidates_preserved':True,'source_only':True,'native_or_visual_accepted':False,'scope':'Actual shortest rigid donor arc to satisfy all original source material dates; no camera, no new leaf or timing change. All physical leaf/wood/leaf and continuous wind collision checks remain separate.'}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(newheld),oldin,newin,flush=True)
if __name__=='__main__':main()
