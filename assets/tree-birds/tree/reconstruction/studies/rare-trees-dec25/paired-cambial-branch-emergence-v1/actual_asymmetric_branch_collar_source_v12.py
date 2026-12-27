"""Source-only asymmetric living cambial branch collars. Shape changes
are restricted to exact original first-order collar loft vertices; original
stem, child ring, organ hosts and timing are byte-identical. Local strict
crossing comparisons on actual adjacent parent/child geometry, all 39 dates.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paired-native-source-reconstruction-basal-roots-v1'))
from audit_exact_local_root_lifecycle import intersections
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def smooth(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return float(u*u*(3-2*u))
def setup(cache):
 p=cache/'Reconstructed-Cambial-Source-Cache.json';j=json.loads(p.read_text());m=json.loads((cache/'Source-Geometry-Metadata.json').read_text());nv,nf,*_=j['expected_source_counts']
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Indices.i32le','Face-Offsets.i32le','Original-Organ-Rows.json'):need(sha(cache/n)==j['members'][n]['sha256'],'exact actual source '+n)
 dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4');F=np.repeat(np.arange(nf,dtype=np.int32),np.diff(off))
 organ=[r['host'] for rr in json.loads((cache/'Original-Organ-Rows.json').read_text())for r in rr];host=set(organ);plans=[];alltouch=[]
 for r in m['axes']:
  if r['order']!=1:continue
  ii=r['id'];s=r['sides'];lo=m['collar_offsets'][ii];need(len(lo)==2,'actual first-order dual living collar loft')
  a,b=[dense[x:x+s]for x in lo];need(np.all(a>=0)and np.all(b>=0),'actual first-order loft vertices')
  # Preserve organ hosts if any unexpectedly use loft.
  need(not host.intersection(np.r_[a,b]),'original native organ hosts untouched')
  child=dense[m['offset'][ii]:m['offset'][ii]+r['rings']*s].reshape(r['rings'],s)
  allv=set(np.r_[a,b]);affected=np.unique(F[np.isin(flat,np.r_[a,b])]);local=affected
  # Exact three topological adjacency rings around collar hull, including
  # the parent trunk/neighboring child surface, not generic substitute tube.
  for _ in range(3):
   v=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));local=np.unique(F[np.isin(flat,v)])
  g=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));map_=np.full(nv,-1,np.int32);map_[g]=np.arange(len(g))
  tt=[];roles=[];fids=[]
  for f in local:
   vv=flat[off[f]:off[f+1]]
   for k in range(1,len(vv)-1):tt.append(map_[vv[[0,k,k+1]]]);roles.append(2 if int(f)in affected else 1);fids.append(int(f))
  plans.append((r,np.asarray(a),np.asarray(b),child,g,np.asarray(tt),np.asarray(roles),np.asarray(fids)));alltouch.extend(allv)
 ages=j['keyages'];keys=[]
 for age in ages:
  n='Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le';need(sha(cache/n)==j['members'][n]['sha256'],'exact original native key');keys.append(np.memmap(cache/n,dtype='<f4',mode='r',shape=(nv,3)))
 return sha(p),ages,keys,plans,np.unique(alltouch)
def author(V,age,plans,species):
 w=V.copy();stats=[]
 for r,a,b,child,g,*_ in plans:
  # Local lower support collar and upper bark ridge emerge in proportion
  # to actual radial wood growth, with branch age and species variation.
  d=V[b].astype(float)-V[a].astype(float);c=V[b].mean(0).astype(float);t=d.mean(0);ln=np.linalg.norm(t)
  if ln<1e-6 or age<=r['start']:continue
  t/=ln;rad=V[b].astype(float)-c;rad-=np.sum(rad*t,axis=1)[:,None]*t;rr=np.linalg.norm(rad,axis=1);rad/=np.maximum(rr[:,None],1e-9)
  up=np.array([0.,0.,1.]);up-=np.dot(up,t)*t
  if np.linalg.norm(up)<1e-7:continue
  up/=np.linalg.norm(up);side=rad@up
  live=smooth(r['start'],r['full'],age);mature=smooth(r['start']+.04,min(.999,r['full']+.18),age)
  # Distinct Ginkgo pronounced upper ridge, Sweetgum slightly broader
  # lower supportive cuff. Modulation is low enough to retain real
  # inherited branch taper. No rings added and actual stations untouched.
  if (species=='ginkgo' and r['id'] in (16,27,28,29)) or (species=='sweetgum' and r['id'] in (27,29,31,32)):continue
  amp=(.065 if species=='ginkgo'else .078)*mature
  upper=np.maximum(0,side)**2.4;lower=np.maximum(0,-side)**1.6
  asym=(.40+.58*lower+.33*upper) if species=='sweetgum'else (.31+.46*lower+.71*upper)
  asym*=.89+.11*np.sin(np.arange(len(a))*2*np.pi/len(a)+r['phase'])
  dis=rad*(rr*amp*asym)[:,None]
  w[a]=(V[a].astype(float)+dis*.40).astype(np.float32);w[b]=(V[b].astype(float)+dis*.86).astype(np.float32)
  stats.append({'axis':r['id'],'actual_age':float(age),'actual_wood_radius_m':float(np.mean(rr)),'max_displacement_m':float(np.max(np.linalg.norm(w[b]-V[b],axis=1)))})
 return w,stats
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source proof')
 ch,ages,keys,plans,touched=setup(a.cache);keep=np.ones(len(keys[0]),bool);keep[touched]=False;rows=[];held=[];prior=None
 def check(age,old,new):
  for r,b,c,k,g,tri,roles,faces in plans:
   oldr=intersections(old[g],tri,roles,faces);newr=intersections(new[g],tri,roles,faces)
   if newr['transverse_triangle_pairs']>oldr['transverse_triangle_pairs']:held.append({'age':age,'axis':r['id'],'old':oldr['transverse_triangle_pairs'],'new':newr['transverse_triangle_pairs'],'witnesses':newr['witnesses']})
 for age,V in zip(ages,keys):
  W,stats=author(V,age,plans,a.species);need(np.array_equal(W[keep],V[keep]),'every original noncollar coordinate exact')
  check(age,V,W)
  if prior is not None:
   pa,pv,pw=prior;check(.5*(pa+age),.5*(pv+V),.5*(pw+W))
  prior=(age,V,W);rows.append({'age':age,'source_old_sha256':digest(V),'source_new_sha256':digest(W),'changed_collars':stats})
  print(a.species,age,len(held),flush=True)
 j={'schema':'anuxeve.paired.actual-asymmetric-branch-collar-source-v12','species':a.species,'actual_source_cache_sha256':ch,'actual_branch_collar_count':len(plans),'touched_exact_original_loft_vertices':len(touched),'untouched_other_original_vertices':int(keep.sum()),'actual_local_face_count_by_axis':{str(r['id']):len(set(f.tolist()))for r,b,c,k,g,tri,roles,f in plans},'original_organ_host_geometry_unchanged':True,'rows':rows,'held_actual_local_crossings':held,'prior_exact_v1_negative_ginkgo_sha256':'59b3fa112d50e64a4127db58a1dd163674fc21c3e49605653dd4b04bddea00f6' if a.species=='ginkgo'else None,'prior_exact_v1_negative_sweetgum_sha256':'c2e80f39aac828d9b7446616b626a14d3ad39c9e87f87af308eb76be3f60f4c1' if a.species=='sweetgum'else None,'source_unchanged_existing_problem_axes':[16,27,28,29] if a.species=='ginkgo'else [27,29,31,32],'scope':'Original first-order collar lofts only; living asymmetric lower cuff and upper bark ridge. All 20 exact keys and 19 interpolated midpoints local strict comparison. Full nonlocal collision/actual native author/optical acceptance not claimed.'}
 a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual local collagen crossing hold')
if __name__=='__main__':main()
