"""Biologically irregular raised mature Sweetgum cork on actual rounded
V22 trunk and upper root shoulders. All actual old host surfaces retained;
physical source supports both quad diagonals with strict interior separate."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from trunk_cork_source import sha,digest,need,geometry,normal,surfaces
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'sweetgum-visible-root-taper-v2'))
from root_taper_source import setup,transform,ground
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
ROOT='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
V21='21576fa2a5ff5d6cbef6de9aac5ca1a05ecb44fe533a064a631908e6e12c6091'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','prior-root','rounded-root','old-plan','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists() and not a.out_proof.exists() and sha(a.rounded_root)==ROOT and sha(a.prior_root)==V21,'exact source and fresh outputs')
 rp=json.loads(a.rounded_root.read_text());prior=json.loads(a.prior_root.read_text());need(not rp['held_new_root_crossings_or_floating'],'exact rounded root proof')
 roots,ages,keys,used,*_=setup(a.cache);need(roots==prior['root_plan'],'exact prior root plan')
 tr,trids,rootids=domains(a.cache,roots,used);actual=[]
 for i,(age,V) in enumerate(zip(ages,keys)):
  q=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(q)==rp['source_key_rows'][i]['source_v22_full_sha256'],'exact new rounded root shape key');actual.append(q)
 j=json.loads(a.old_plan.read_text());need(len(j['source_plates'])==140 and j['schema'].endswith('v31'),'actual filtered previous trunk plan')
 rng=np.random.default_rng(77416);plates=j['source_plates'];old_count=len(plates)
 for r in plates:
  uv=np.asarray(r['normalized_uv']);h=np.asarray(r['mature_height_m']);center=uv[0].copy()
  # Chipped, longitudinally broken cork; raised centers vary per plate.
  fac=np.clip(.90+.12*np.sin(np.arange(10)*2.2+rng.uniform(0,6.28))+rng.uniform(-.09,.09,10),.65,1.07)
  uv[11:21]=center+(uv[11:21]-center)*fac[:,None];uv=np.clip(uv,.02,.98)
  h[0]=rng.uniform(.0069,.0112);h[1:11]*=rng.uniform(1.5,2.12,10);h[11:21]=rng.uniform(.00003,.00047,10)*(rng.random(10)<.56)
  r['normalized_uv']=uv.tolist();r['mature_height_m']=h.tolist();r['source_axis_class']='lower_trunk'
 # Root-specific small outer cork fragments only on actual grade-exposed
 # face with upward normal and support-error across all visible source keys.
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4')
 rootset=set(int(x)for r in roots for ring in r['ring'] for x in ring)
 seen=set(r['original_source_face']for r in plates)
 sel=np.zeros(len(actual[-1]),bool);sel[list(rootset)]=True
 candidate=[]
 for i in range(len(roles)):
  f=flat[off[i]:off[i+1]]
  if len(f)!=4 or roles[i]!=0 or i in seen or not np.all(sel[f]):continue
  q=actual[-1][f].astype(float);n=normal(q);grade=float(np.min(q[:,2]-ground(q)))
  if grade<.006 or n[2]<.22 or rng.random()>.73:continue
  err=max(float(abs(np.dot(V[f][0]+V[f][2]-V[f][1]-V[f][3],normal(V[f]))))*.25 for age,V in zip(ages,actual)if age>.30)
  if err>.00105:continue
  candidate.append((i,f.tolist(),q,n,err,grade))
 for i,f,q,n,err,grade in candidate:
  center=np.array([rng.uniform(.42,.58),rng.uniform(.42,.58)]);a0=float(np.linalg.norm(q[1]-q[0]));a1=float(np.linalg.norm(q[3]-q[0]));long=0 if a0>a1 else 1
  rad=np.array([rng.uniform(.16,.24),rng.uniform(.16,.24)]);rad[long]=rng.uniform(.29,.38);uv=[center.tolist()];h=[float(rng.uniform(.0026,.0054))]
  for lev in (.52,1.):
   for k in range(10):
    theta=math.tau*k/10;ir=rng.uniform(.79,1.08)if lev==1 else 1.;uv.append(np.clip(center+np.array([math.cos(theta),math.sin(theta)])*rad*lev*ir,.025,.975).tolist());h.append(float(rng.uniform(.0012,.0028))if lev<1 else float(rng.uniform(.00002,.00016)))
  plates.append({'original_source_face':i,'host_vertices':f,'adult_face_center_m':q.mean(0).tolist(),'maximum_both_diagonal_source_support_error_m':err,'actual_adult_minimum_grade_m':grade,'local_birth_age':.17,'normalized_uv':uv,'mature_height_m':h,'source_axis_class':'exposed_rounded_root'})
 faces=[]
 for j0,r in enumerate(plates):
  o=j0*21
  for k in range(10):
   k1=(k+1)%10;faces.extend([[o,o+1+k,o+1+k1],[o+1+k,o+11+k,o+11+k1,o+1+k1]])
 hosts=np.unique(np.concatenate([np.asarray(r['host_vertices'])for r in plates]));rows=[]
 for age,V in zip(ages,actual):
  parts=[];clear=math.inf;hi=0.
  for r in plates:
   q=V[np.asarray(r['host_vertices'])].astype(float);n=normal(q);pos=geometry(q,r['normalized_uv'],r['mature_height_m'],age,r['local_birth_age']);parts.append(pos)
   for z,(u,w) in zip(pos,r['normalized_uv']):
    bil,p0,p1=surfaces(q,u,w);d=min(float(np.dot(z-p0,n)),float(np.dot(z-p1,n)));clear=min(clear,d);hi=max(hi,d)
   if age==1.:r['adult_face_center_m']=q.mean(0).tolist()
  if age>.30:need(clear>=.000074,'actual exposed bark cork point support')
  rows.append({'age':age,'source_host_vertices_sha256':digest(V[hosts]),'physical_plate_positions_sha256':digest(np.concatenate(parts,0)),'minimum_both_diagonal_support_clearance_m':clear,'maximum_actual_relief_m':hi,'source_alpha_zero_prebirth':age<=.30})
  print(age,clear,flush=True)
 j.update(schema='anuxeve.sweetgum.v33-actual-rounded-root-cork-ridge-physical-plan',source_plates=plates,actual_faces=faces,mesh_vertex_count=len(plates)*21,host_vertices_sorted=hosts.tolist(),source_key_positions=rows,source_v22_rounded_root_sha256=ROOT,source_parent_v31_plan_sha256=sha(a.old_plan),scope='Actual modified longitudinal cortical relief and newly exposed actual root cork sites. Strict both-diagonal interiors separate; native and artist review pending.')
 a.out_plan.write_text(json.dumps(j,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.sweetgum.v33-actual-rounded-root-physical-cork-point-support','source_v22_rounded_root_sha256':ROOT,'actual_plan_sha256':sha(a.out_plan),'actual_lower_trunk_plates':old_count,'actual_new_exposed_root_plates':len(plates)-old_count,'actual_mature_relief_m':rows[-1]['maximum_actual_relief_m'],'actual_minimum_visible_support_m':min(r['minimum_both_diagonal_support_clearance_m']for r in rows if not r['source_alpha_zero_prebirth']),'scope':'Actual physical relief source point-support only; exact interior and native visual separate.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),proof)
if __name__=='__main__':main()
