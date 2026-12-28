"""Actual juvenile silhouette repair after V3 optical rejection.
Length expansion of existing primary shoots 8–11, physically measured
source leaf-node arc gaps vs exact established main-shoot reference age .180.
No new branches, leaves, seed rows, or moved parent root/leader. Preserve
all original clocks/IDs/radii, true parent collar, translate actual
existing descendant subtree by measured parent aperture displacement.
Static source candidate only, not continuous/natively accepted."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE,smooth
KEY='b73f9eb09d3421bd87ed56ba8b375ce5a9cd1bcac8e9b6f77d9accebaba3ffe7'
V3_MASTER='a8f11002bb9153684fe28527f6d9cee75e6c9f79acf6adf534eb12ae21f02e86'
REF='38c3db3ec24f6a8551186ee119a55c85a738c8fce259d4dd3d61a8d222610688'
TARGET=(8,9,10,11)
def center(V,row):
 n=len(row);p=[(V[int(row[i])].astype(float)+V[int(row[i+n//2])].astype(float))*.5 for i in range(n//2) if row[i]>=0 and row[i+n//2]>=0];need(len(p)>=2,'actual retained opposed material ring pairs');return np.mean(p,axis=0)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','reference','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';D=Path(__file__).resolve().parent
 need(not a.out.exists() and not a.out_key.exists() and sha(mf)==BASE and sha(a.key)==KEY and sha(a.reference)==REF and sha(D/'Sweetgum-Dec28-Actual-Basal-Cambial-Flare-Local-Source-Clearance.json')=='8137054f3b0fdb819dd9faaba3871862f1472206b6f1f1f6fb0238ac9a3b3ea7','exact actual source and established reference')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact original source '+n);return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);W=V.copy();R=np.fromfile(a.reference,dtype='<f4').reshape(-1,3);m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,repro=read('Original-Organ-Rows.json');F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));axes=m['axes']
 mainleaves=[q for q in L if q['branch']==0 and q['spur']==-1];need(len(mainleaves)==10 and all(q['age']<.18 for q in mainleaves),'actual earlier established main node cohort')
 refids=[q['host']for q in mainleaves];main_gap=float(np.median(np.linalg.norm(np.diff(R[refids].astype(float),axis=0),axis=1)));target_gap=.85*main_gap
 def rings(i):
  q=axes[i];start=m['offset'][i];return d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collar(i):
  q=axes[i];return [d[x:x+q['sides']] for x in m['collar_offsets'][i]]
 records=[];allowed=set();parentrings={}
 for aid in TARGET:
  q=axes[aid];r=rings(aid);parentrings[aid]=r;c=np.array([center(V,x)for x in r]);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  leaves=sorted([x for x in L if x['branch']==aid],key=lambda x:x['age']);need(len(leaves)==5 and sum(x['age']<=.236 for x in leaves)>=3,'actual physically established first-order node sequence')
  node=[int(np.argwhere(r==x['host'])[0,0])for x in leaves];gaps=np.diff(arc[node]);scale=float(np.clip(target_gap/np.median(gaps),1.,1.8));need(scale>1.1,'actual over-short first lateral source internodes')
  delta=(c-c[0])*(scale-1.)*smooth(np.arange(len(c))/max(1,node[0]))[:,None]
  need(np.array_equal(delta[0],np.zeros(3)),'actual primary ring0 physical collar seat remains fixed')
  for k,row in enumerate(r):
   ii=row[row>=0];W[ii]=(V[ii].astype(float)+delta[k]).astype(np.float32);allowed.update(map(int,ii))
  for x in collar(aid):need(np.array_equal(V[x],W[x]),'actual primary original collar remains fixed')
  newc=np.array([center(W,x)for x in r]);newarc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(newc,axis=0),axis=1))]
  records.append({'axis':aid,'actual_source_leaf_ids':[x['index']for x in leaves],'actual_source_leaf_rings':node,'actual_primary_birth':q['start'],'actual_primary_full':q['full'],'old_source_axial_node_gaps_m':gaps.tolist(),'new_source_axial_node_gaps_m':np.diff(newarc[node]).tolist(),'extension_factor':scale,'actual_old_shaft_reach_m':float(arc[-1]),'actual_new_shaft_reach_m':float(newarc[-1]),'actual_original_primary_collar_exact':True})
 # Actual direct descendant parent apertures. All lower subtree components
 # translate as a unit; only its actual first collar loft follows local
 # parent spatial displacement, preserving exact welded edge topology.
 shifts={};direct=[]
 for q in axes[1:]:
  i=q['id'];pa=q['parent']
  if pa not in TARGET and pa not in shifts:continue
  r=rings(i);cs=collar(i)
  if pa in TARGET:
   need(len(cs)==2 and all(np.all(x>=0)for x in cs),'actual two original descendant collar rings')
   c0,c1=cs;pids={int(v)for v in parentrings[pa].ravel()if v>=0};A=set(map(int,c0));B=set(map(int,c1));links={v:set()for v in A};between={v:set()for v in B}
   faces=np.unique(F[np.isin(f,np.r_[c0,c1])])
   for z in faces:
    vs=list(map(int,f[o[z]:o[z+1]]))
    for x,y in zip(vs,vs[1:]+vs[:1]):
     if x in A and y in pids:links[x].add(y)
     if y in A and x in pids:links[y].add(x)
     if x in B and y in A:between[x].add(y)
     if y in B and x in A:between[y].add(x)
   need(all(links[x]for x in A) and all(between[x]for x in B),'actual parent socket edge mapping')
   ids=sorted(set().union(*links.values()));shift=np.mean(W[ids].astype(float)-V[ids].astype(float),axis=0);shifts[i]=shift
   for row in r:
    ii=row[row>=0];W[ii]=(V[ii].astype(float)+shift).astype(np.float32);allowed.update(map(int,ii))
   actual={}
   for x in c0:
    ii=sorted(links[int(x)]);site=np.mean(W[ii].astype(float)-V[ii].astype(float),axis=0);actual[int(x)]=site;W[x]=(V[x].astype(float)+.84*site+.16*shift).astype(np.float32);allowed.add(int(x))
   for x in c1:
    site=np.mean([actual[y]for y in between[int(x)]],axis=0);W[x]=(V[x].astype(float)+.36*site+.64*shift).astype(np.float32);allowed.add(int(x))
   direct.append({'axis':i,'actual_parent':pa,'actual_attachment_source_ids':ids,'actual_subtree_shift_m':shift.tolist(),'actual_birth':q['start']})
  else:
   shift=shifts[pa];shifts[i]=shift
   for x in [r.ravel(),*cs]:
    ii=x[x>=0];W[ii]=(V[ii].astype(float)+shift).astype(np.float32);allowed.update(map(int,ii))
 delta=np.flatnonzero(np.any(V!=W,axis=1));need(set(map(int,delta))<=allowed,'all actual source changes within four real primary subtrees')
 # Actual all source stable leaves recorded, no new geometry or phase.
 leaves=[]
 for r in L:
  if r['host']not in allowed or r['age']>.236:continue
  shift=W[r['host']].astype(float)-V[r['host']].astype(float)
  leaves.append({'actor':r['index'],'host':r['host'],'birth':r['age'],'phase':r['phase'],'scale':r['scale'],'actual_source_host_displacement_m':shift.tolist()})
 need(all(np.array_equal(V[r['host']],W[r['host']])for r in mainleaves),'actual leader source seats unchanged')
 proof={'schema':'anuxeve.sweetgum.dec28.actual_juvenile_primary_shoot_extension_source_candidate','actual_previous_source_key_sha256':KEY,'actual_new_source_key_sha256':hashlib.sha256(np.ascontiguousarray(W,dtype='<f4').tobytes()).hexdigest(),'actual_earlier_established_main_node_reference_sha256':REF,'actual_established_main_median_node_spacing_m':main_gap,'actual_target_lateral_node_spacing_m':target_gap,'actual_previous_v3_rejected_native_sha256':V3_MASTER,'actual_four_primary_rows':records,'actual_direct_descendant_aperture_rows':direct,'actual_translated_descendant_axis_count':len(shifts),'actual_born_source_leaf_host_displacements':leaves,'actual_changed_source_vertices':len(delta),'actual_all_other_source_coordinates_exact':len(V)-len(delta),'scope':'Actual static .236 source four primary juvenile shoot extension with original branches/leaf seats/clocks, root/leader unchanged. Physical source parent/wood/leaf contact and native optics still required; no arbitrary new anatomy.'}
 with a.out.open('x')as f0:json.dump(proof,f0,indent=2,sort_keys=True);f0.write('\n')
 with a.out_key.open('xb')as f0:f0.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 print(sha(a.out),proof['actual_new_source_key_sha256'],len(delta),flush=True)
if __name__=='__main__':main()
