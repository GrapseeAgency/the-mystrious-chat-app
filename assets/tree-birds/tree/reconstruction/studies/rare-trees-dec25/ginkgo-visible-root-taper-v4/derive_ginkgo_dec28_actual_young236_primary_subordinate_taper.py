#!/usr/bin/env python3
"""Fresh, distinct post-reset Ginkgo juvenile cambial taper proposal.

Use the exact retained young .236 rounded-root coordinate key, real original welded
aperture/ring topology and unchanged stable organ hosts. Four first primary
laterals may be disproportionately thick during establishment (the saved
original generator caps early parent radius at .69). Measure actual
child/parent radii, reduce only free proximal ring sections with a smooth
age/spatial envelope. Child axis centres, length, old mature coordinates,
parent material, child apertures and old leaf/bud/repro hosts are untouched.
Retain original two collar lofts and transport only corresponding actual
ring0 delta through their original blend weights. No native/art claim; local
wood, organ and continuous/wind verification remain separate.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
ROOTED='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0';ROOT_CLEAR='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'
AXES=(8,9,10,11)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v,dtype='<f4').tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sm(a,b,x):
 t=float(np.clip((x-a)/(b-a),0,1));return t*t*(3-2*t)
def paired_center(V,ids):
 n=len(ids);need(n%2==0,'actual original physical parent/child ring has paired sides')
 p=[(V[int(ids[j])].astype(float)+V[int(ids[j+n//2])].astype(float))*.5 for j in range(n//2) if ids[j]>=0 and ids[j+n//2]>=0]
 need(len(p)>=2,'true surviving paired material ring')
 return np.mean(p,axis=0)
def measured_radius(V,row):
 c=paired_center(V,row);return float(np.median(np.linalg.norm(V[row[row>=0]].astype(float)-c,axis=1)))
def prepare(cache):
 cm=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source cache')
 j=json.loads(cm.read_bytes())
 def member(n):
  p=cache/n;r=j['members'][n];need(p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'exact cache member '+n);return p
 meta=json.loads(member('Source-Geometry-Metadata.json').read_bytes());org=json.loads(member('Original-Organ-Rows.json').read_bytes());hosts=set(x['host'] for cohort in org for x in cohort)
 dense=np.fromfile(member('Dense-Vertex-Map.i32le'),dtype='<i4');off=np.fromfile(member('Face-Offsets.i32le'),dtype='<i4');flat=np.fromfile(member('Face-Indices.i32le'),dtype='<i4');fid=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off))
 def rings(id):
  q=meta['axes'][id];start=meta['offset'][id];return dense[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 parent=rings(0);parentids={int(x) for x in parent.ravel() if x>=0};parent_ring={int(x):i for i,row in enumerate(parent) for x in row if x>=0};plans=[]
 for aid in AXES:
  q=meta['axes'][aid];need(q['id']==aid and q['order']==1 and q['parent']==0,'exact first four real primary lateral source axes')
  child=rings(aid);s=q['sides'];loops=meta['collar_offsets'][aid];need(len(loops)==2,'actual two original collar lofts')
  c0,c1=[dense[o:o+s] for o in loops];need(np.all(c0>=0) and np.all(c1>=0) and np.all(child[0]>=0),'actual retained collar and leading ring')
  original_set=set(int(v) for v in np.r_[c0,c1,child.ravel()] if v>=0);need(not hosts.intersection(c0) and not hosts.intersection(c1),'no old organ hosts on actual two lofts')
  # Actual first-ring correspondence read from original ordered welded faces.
  c1map={int(v):i for i,v in enumerate(c1)};r0map={int(v):i for i,v in enumerate(child[0])};seats=set();map0={};protected=set(hosts.intersection(original_set))
  faces=np.unique(fid[np.isin(flat,np.asarray(sorted(original_set),np.int32))])
  for f in faces:
   row=[int(v) for v in flat[off[f]:off[f+1]]];inside=set(row)&original_set;outside=set(row)-original_set
   if outside:
    if inside.intersection(c0):
     need(outside<=parentids,'actual first-order collar attached to original parent material only');seats|=outside
    else:
     protected|=inside
   for v,w in zip(row,row[1:]+row[:1]):
    if v in c1map and w in r0map:map0.setdefault(c1map[v],set()).add(r0map[w])
    if w in c1map and v in r0map:map0.setdefault(c1map[w],set()).add(r0map[v])
  need(len(map0)==s and all(len(v)==1 for v in map0.values()),'unique true first ring socket phase mapping')
  mapping=np.array([next(iter(map0[k])) for k in range(s)],np.int32);need(sorted(mapping.tolist())==list(range(s)),'actual collar phase bijective')
  pr=sorted({parent_ring[v] for v in seats});need(len(pr)>=2,'actual source aperture spans original parent ring material')
  protected_rings=[i for i,row in enumerate(child) if np.any(row<0) or any(int(v) in protected for v in row)]
  first=min(protected_rings,default=len(child));end=min(first-1,12)
  if end<3:plans.append({'axis':aid,'held':'first real descendant/organ protected ring too proximal','protected_ring':first});continue
  ids=np.r_[c0,c1,child[:end+1].ravel()];need(not hosts.intersection(ids) and not protected.intersection(ids) and len(set(map(int,ids)))==len(ids),'actual host-free proximal domain')
  plans.append({'axis':aid,'start':q['start'],'collar0':c0,'collar1':c1,'ring0_mapping':mapping,'child':child,'parent_ring_ids':pr,'protected_ring':first,'end':end,'ids':ids})
 return j,parent,plans,hosts
def apply(V,age,parent,plans,hosts):
 W=V.copy();rows=[];held=[];eligible=[]
 for p in plans:
  if 'held' in p:held.append(p);continue
  ids=p['ids'];eligible.extend(map(int,ids))
  env=sm(p['start'],p['start']+.035,age)*(1.-sm(.30,.43,age))
  if env<=0:
   rows.append({'axis':p['axis'],'age':age,'unchanged_clock':True});continue
  cr=[measured_radius(V,r) for r in p['child'][:3]];pr=[measured_radius(V,parent[i]) for i in p['parent_ring_ids']]
  parentrad=float(np.median(pr));childrad=float(np.median(cr))
  if parentrad<1.e-5 or childrad<1.e-5:
   held.append({'axis':p['axis'],'age':age,'held':'original parent or child is not yet a finite visible cross-section'});continue
  original=childrad/parentrad
  # Artist target subordinate diameter ratio .60, not a universal botanical
  # threshold. Preserve relative irregular ring ridges and old adult result;
  # at most 18% local radial reduction, smoothly released before mature.
  base=float(np.clip(.60/max(original,1.e-12),.82,1.));max_reduction=env*(1.-base)
  for k,row in enumerate(p['child'][:p['end']]):
   c=paired_center(V,row);weight=1.-sm(0.,float(p['end']),float(k));f=1.-max_reduction*weight
   W[row]=(c+(V[row].astype(float)-c)*f).astype(np.float32)
   need(float(np.linalg.norm(paired_center(W,row)-c))<2.e-6,'actual original material centreline preserved')
  delta=W[p['child'][0,p['ring0_mapping']]].astype(float)-V[p['child'][0,p['ring0_mapping']]].astype(float)
  W[p['collar0']]=(V[p['collar0']].astype(float)+.16*delta).astype(np.float32)
  W[p['collar1']]=(V[p['collar1']].astype(float)+.64*delta).astype(np.float32)
  changed=int(np.count_nonzero(np.any(W[ids]!=V[ids],axis=1)));new=float(np.median([measured_radius(W,r) for r in p['child'][:3]]))/parentrad
  need(np.array_equal(W[p['child'][p['end']]],V[p['child'][p['end']]]) and new<=original+1.e-6,'old terminal exact fade and actual noninflating taper')
  rows.append({'axis':p['axis'],'age':age,'actual_parent_aperture_rings':p['parent_ring_ids'],'actual_first_protected_child_ring':p['protected_ring'],'actual_terminal_unchanged_ring':p['end'],'original_proximal_child_parent_radius_ratio':original,'new_proximal_child_parent_radius_ratio':new,'actual_changed_coordinates':changed,'actual_host_free_domain_vertices':len(ids),'actual_max_radius_reduction':max_reduction})
 eligible=np.asarray(sorted(set(eligible)),np.int32);mask=np.ones(len(V),bool);mask[eligible]=False;host=np.asarray(sorted(hosts),np.int32)
 need(np.array_equal(V[mask],W[mask]) and np.array_equal(V[host],W[host]),'all original outside and existing organ material seats exact')
 if age>=.43:need(np.array_equal(V,W),'all original adult keys are byte exact')
 return W,rows,held,int(mask.sum())
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','root-clear','mother-key','out-proof','out-key'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--age',type=float,required=True);a=p.parse_args()
 need(not a.out_proof.exists() and not a.out_key.exists() and sha(a.root_clear)==ROOT_CLEAR,'fresh exact already qualified young rounded root source')
 V=np.fromfile(a.mother_key,dtype='<f4').reshape(-1,3);need(a.age==.236 and digest(V)==ROOTED,'exact prior qualified young Ginkgo root key')
 j,parent,plans,hosts=prepare(a.cache);need(len(V)==j['expected_source_counts'][0],'actual exact source vertex count')
 W,rows,held,unchanged=apply(V,a.age,parent,plans,hosts)
 proof={'schema':'anuxeve.ginkgo.dec28.actual_young236_primary_subordinate_taper_source_candidate','exact_source_cache_sha256':CACHE,'actual_qualified_root_clearance_sha256':ROOT_CLEAR,'actual_previous_rounded_root_key_sha256':digest(V),'actual_candidate_key_sha256':digest(W),'age':a.age,'actual_other_original_coordinates_exact':unchanged,'actual_all_stable_organ_hosts_exact':True,'rows':rows,'held':held,'scope':'Actual local radius and material aperture source candidate. Source topology/clock/centreline preserved. No full local wood or leaf contact, native, wind, continuous age or optical acceptance.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 if held:raise SystemExit('HELD: actual branch taper domain/radius check, no candidate output')
 with a.out_key.open('xb') as f:f.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 print(sha(a.out_proof),digest(W),flush=True)
if __name__=='__main__':main()
