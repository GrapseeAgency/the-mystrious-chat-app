"""Exact Sweetgum seven old intersecting first-order junctions, separate from the
20 sculpted lower collars. Physically smaller tapered lofts and limited
outward proximal wood, no organ host movement; all39 dates local comparisons.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need,smooth
PARAM={27:(.17,0,0),29:(.60,0,0),31:(.60,0,1.4),32:(.60,0,.30),33:(.60,0,.30),34:(.17,0,0),35:(0,0,1.0)}
DIAG='e26b52d48c59ce496875d4a184d49f05b93aeda3d9116bb64035054c3eb0916f'
def plans_for(cache,plans,N):
 meta=json.loads((cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');tr=meta['axes'][0];trunk=dense[:tr['rings']*tr['sides']].reshape(tr['rings'],tr['sides']);off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4');F=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));hosts={r['host']for rr in json.loads((cache/'Original-Organ-Rows.json').read_text())for r in rr};out=[]
 for r,c0,c1,child,*_ in plans:
  if r['id'] not in PARAM:continue
  target=np.r_[c0,c1,child[:3].ravel()];need(not hosts.intersection(target)and np.all(target>=0),'actual proximal source wood host free');affected=np.unique(F[np.isin(flat,target)]);local=affected
  for _ in range(3):
   v=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));local=np.unique(F[np.isin(flat,v)])
  g=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));m=np.full(N,-1,np.int32);m[g]=np.arange(len(g));tt=[];roles=[];fids=[]
  for f in local:
   vv=flat[off[f]:off[f+1]]
   for k in range(1,len(vv)-1):tt.append(m[vv[[0,k,k+1]]]);roles.append(2 if int(f)in affected else 1);fids.append(int(f))
  out.append((r,c0,c1,child[:3],g,np.asarray(tt),np.asarray(roles),np.asarray(fids)))
 return trunk,out
def transform(V,age,trunk,plans):
 w=V.copy();center=np.array([V[k[k>=0]].mean(0)for k in trunk])
 for r,a,b,k,*_ in plans:
  q0=V[a].astype(float);q1=V[b].astype(float);X=q0.mean(0);Y=q1.mean(0);N=X-center[np.argmin(np.linalg.norm(center-X,axis=1))];N[2]*=.25;N/=max(np.linalg.norm(N),1e-8);R=float(np.linalg.norm(q1-Y,axis=1).mean());Q=V[k].astype(float);C=Q.mean(1)
  start,end=(.86,.98) if r['id']==35 else (.807,.98) if r['id'] in (31,33) else (.70,.94)
  shrink,sweep,child_sweep=np.asarray(PARAM[r['id']])*smooth(start,end,age)
  w[a]=(q0+N*R*sweep-(q0-X)*shrink*.6).astype(np.float32);w[b]=(q1+N*R*sweep*.75-(q1-Y)*shrink).astype(np.float32);w[k]=(Q+N[None,None,:]*R*child_sweep*np.array([1.,.58,.23])[:,None,None]-(Q-C[:,None,:])*shrink*np.array([.70,.38,.15])[:,None,None]).astype(np.float32)
 return w
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','diagnostic','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.diagnostic)==DIAG,'exact actual prior adult diagnostic')
 ch,ages,keys,p0,_=setup(a.cache);trunk,plans=plans_for(a.cache,p0,len(keys[0]));mask=np.ones(len(keys[0]),bool)
 for r,x,y,k,*_ in plans:mask[np.r_[x,y,k.ravel()]]=False
 held=[];rows=[];samples=[];previous=None
 def check(age,V,W):
  row={'age':age,'axes':[]}
  for r,x,y,k,g,tri,rl,faces in plans:
   old=intersections(V[g],tri,rl,faces);new=intersections(W[g],tri,rl,faces);item={'axis':r['id'],'old_strict_crossings':old['transverse_triangle_pairs'],'new_strict_crossings':new['transverse_triangle_pairs']}
   if item['new_strict_crossings']>item['old_strict_crossings']:held.append({'age':age,**item,'witnesses':new['witnesses']})
   row['axes'].append(item)
  samples.append(row)
 for age,V in zip(ages,keys):
  W=transform(V,age,trunk,plans);need(np.array_equal(V[mask],W[mask]),'all original other vertices exact');check(age,V,W)
  if previous is not None:
   pa,pv,pw=previous;check((pa+age)*.5,(pv+V)*.5,(pw+W)*.5)
  previous=(age,V,W);rows.append({'age':age,'original_sha256':digest(V),'candidate_sha256':digest(W),'actual_changed_vertices':int(np.count_nonzero(np.any(V!=W,axis=1)))})
  print(age,len(held),flush=True)
 j={'schema':'anuxeve.sweetgum.actual-seven-old-branch-collar-intersection-repair-source-v24','actual_source_cache_sha256':ch,'prior_exact_adult_diagnostic_sha256':DIAG,'prior_v23_developmental_negative_sha256':'dbe4852b2e99a3e8523ba227d70266c3c39eab967f73760b90491e592655973b','prior_v22_developmental_negative_sha256':'300cefb99ac0e34878d8c694c746f0c2e04c1196d791dbf2f36a574b3e223997','prior_v21_developmental_negative_sha256':'3eed9386e17a07f85001a6ae4aa11a932acd729141ab9c822e94a1f05ada8673','prior_v2_developmental_negative_sha256':'f515ec34cea523c0058863c9cdb88d7fd50d03367e1b8db199a7bc098e541863','prior_v1_collar_negative_sha256':'c2e80f39aac828d9b7446616b626a14d3ad39c9e87f87af308eb76be3f60f4c1','parameters':PARAM,'original_organ_hosts_unchanged':True,'untouched_other_vertices':int(mask.sum()),'source_key_rows':rows,'actual_local_crossings_all_39':samples,'held_new_crossing_increases':held,'scope':'Exact 20 original keys and 19 midpoint local strict comparison. Seven known old intersecting upper junctions; reductions, not complete clearance; native/optic/nonlocal pending.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual young/mid mature source hold')
if __name__=='__main__':main()
