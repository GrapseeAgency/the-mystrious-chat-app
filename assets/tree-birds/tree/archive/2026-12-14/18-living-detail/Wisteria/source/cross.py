"""Triangle checks in the sepal teeth and the adjacent petal cage.
Only proper interior crossings are counted. A fully coincident or
tangential edge need not register. Not an all-mesh collision solver."""
import numpy as np
def tooth_faces():
 i=np.arange(5)
 return np.stack([22+i,22+(i+1)%5,152+i],axis=1)
def sheet_faces():
 k,u,v=np.indices((5,4,4))
 a=27+k*25+u*5+v
 return (a.reshape(-1,1,1)+np.array([[[0,1,6],[6,5,0]]])).reshape(-1,3)
def hits(A,B):
 # Batch A and B are candidate triangle pairs in the same floret.
 def dot(a,b):return np.einsum('ij,ij->i',a,b)
 def pierce(a,b,t):
  p,q,r=t[:,0],t[:,1],t[:,2]
  d=b-a;e=q-p;f=r-p;v=a-p
  h=np.cross(d,f);j=np.cross(v,e);w=dot(e,h)
  inv=1/np.where(abs(w)<1e-18,1.,w)
  s=inv*dot(v,h);u=inv*dot(d,j);mix=inv*dot(f,j)
  return (s>1e-7)&(u>1e-7)&(s+u<1-1e-7)&(mix>1.e-7)&(mix<1.-1e-7)&(abs(w)>1e-18)
 z=np.zeros(len(A),dtype=bool)
 for i in range(3):
  z|=pierce(A[:,i],A[:,(i+1)%3],B)
  z|=pierce(B[:,i],B[:,(i+1)%3],A)
 return z
def crossings(samples,fa=None,fb=None):
 if fa is None:fa=tooth_faces()
 if fb is None:fb=sheet_faces()
 rows=[]
 for start in range(0,len(samples),72):
  q=samples[start:start+72]
  a=q[:,fa];b=q[:,fb]
  top=a.max(axis=2);bottom=a.min(axis=2);hi=b.max(axis=2);lo=b.min(axis=2)
  idx,j,k=np.where(((top[:,:,None]>lo[:,None])&(bottom[:,:,None]<hi[:,None])).all(-1))
  keep=hits(a[idx,j],b[idx,k])
  rows.append(np.stack([start+idx[keep],j[keep],k[keep]],axis=1))
 return np.concatenate(rows)

if __name__=='__main__':
 from pathlib import Path
 import sys,hashlib,json
 import itertools
 folder=Path(sys.argv[1]);report={}
 label_ref=None
 def sign(p):return hashlib.sha256(p.read_bytes()).hexdigest()
 for tag in ['kasaneiro','aoba']:
  archive=np.load(folder/(tag+'.npz'),allow_pickle=False)
  samples=archive['surface'];labels=archive['labels']
  if label_ref is None:label_ref=labels
  else:assert np.array_equal(labels,label_ref)
  verify=json.loads(Path(tag+'-petals.json').read_text())
  assert archive['master'].item()==verify['master']
  faces=sheet_faces()
  bands=[faces[j:j+32] for j in range(0,160,32)]
  idx=np.arange(len(samples))
  retained=np.array([int(a[2])<13 for a in labels])
  assert int(retained.sum())==7904
  center=samples[:,22:27].mean(1)
  radius=np.mean(np.linalg.norm(samples[:,22:27]-center[:,None],axis=-1),axis=-1)
  net=samples[:,27:152].reshape(-1,5,5,5,3)
  feet=net[:,:,0,2,:]
  err=np.linalg.norm(feet-center[:,None,:],axis=-1)
  per=err/radius[:,None]
  c1=crossings(samples)
  names=('banner','left wing','right wing','left keel','right keel')
  parts={};tally=[]
  for i,j in itertools.combinations(range(5),2):
   pair=crossings(samples,bands[i],bands[j])
   parts[names[i]+' vs '+names[j]]=len(pair);tally.append(pair)
  allhits=np.concatenate(tally,axis=0)
  def stats(hits):
   return dict(intersecting_triangle_pairs=len(hits),affected_floret_poses=len(np.unique(hits[:,0])),in_opening=int(retained[hits[:,0]].sum()),in_ageing=int((~retained[hits[:,0]]).sum()),principal_flower_pairs=int(sum(labels[i,0]=='K • 000.06' for i in hits[:,0])))
  distances=np.linalg.norm(samples[:,102:127:5]-samples[:,127:152:5],axis=-1)
  report[tag]=dict(master=verify['master'],opening_samples=int(retained.sum()),additional_samples=int((~retained).sum()),floret_poses=len(samples),tested_centres=per.size,behind_radius=int((per>1).sum()),peak_normalized_heel_distance=float(per.max()),heel_median_local_mm=float(1000*np.median(err)),heel_max_local_mm=float(1000*np.max(err)),maximum_lower_seam_gap_local_mm=float(1000*distances.max()),sepals_vs_petals=stats(c1),petals_vs_petals=stats(allhits),petal_pair_breakdown=parts)
  print('Control geometry',tag,report[tag],flush=True)
 old=report['kasaneiro'];new=report['aoba']
 for key in ['sepals_vs_petals','petals_vs_petals']:
  assert new[key]['intersecting_triangle_pairs']==old[key]['intersecting_triangle_pairs']==0
 assert new['behind_radius']==0 and new['peak_normalized_heel_distance']<.85
 report['sample_hash']=hashlib.sha256(json.dumps(labels.tolist()).encode()).hexdigest()
 report['scope']='The same eight sprays. Thirteen evaluations across each opening, plus the final two In bud key times and their midpoint up to the scene end when not hidden or released in the previous master (matched by original object and index after the handoff). The insertion metric divides the 3D distance to the mean calyx lip centre by the mean of its five radii. Lower seam: five corresponding edge points. Crossings count strictly interior pierced triangle pairs within each flower before render subdivision, using a fixed first diagonal in each petal grid cell. Tangent touches, coplanar overlap, other blooms and the cap itself are outside this test; this is not a physical solver or a proof of no collisions.'
 Path('throat-check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))

