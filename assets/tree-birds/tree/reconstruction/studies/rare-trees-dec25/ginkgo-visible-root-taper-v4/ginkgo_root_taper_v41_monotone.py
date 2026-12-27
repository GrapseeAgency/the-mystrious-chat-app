"""Exact original native-stocked root vertex postprocess; same welded faces
and axis/organ bindings. Flatter asymmetric root crests and earlier radial
shoulder taper without editing trunk, shoots, or distal burial.
"""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent/'paired-native-source-reconstruction-basal-roots-v1';sys.path.insert(0,str(P))
from audit_exact_local_root_lifecycle import intersections,grades
from audit_reconstructed_basal_roots import ground
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def setup(cache):
 cm=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact native stocked source cache')
 j=json.loads(cm.read_text());m=json.loads((cache/'Source-Geometry-Metadata.json').read_text());nv,nf,*_=j['expected_source_counts']
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Original-Organ-Rows.json'):need(sha(cache/n)==j['members'][n]['sha256'],'exact original source '+n)
 dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4')
 group=np.zeros(nv,np.int16);tr=m['axes'][0];ids=dense[:13*tr['sides']];group[ids[ids>=0]]=1
 roots=[]
 for a in m['axes'][1:8]:
  need(a['order']==-1 and a['parent']==0,'exact original root hierarchy')
  i=a['id'];s=a['sides'];o=m['offset'][i];ring=dense[o:o+a['rings']*s].reshape(a['rings'],s)
  collars=[dense[v:v+s]for v in m['collar_offsets'][i]]
  need(len(collars)==2 and np.all(ring>=0) and all(np.all(x>=0)for x in collars),'actual root ring and collars')
  group[ring.ravel()]=i+1
  for x in collars:group[x]=i+1
  roots.append({'id':i,'phase':a['phase'],'ring':ring.tolist(),'collars':[v.tolist()for v in collars]})
 ages=j['keyages'];keys=[]
 for a in ages:
  n='Wood-Age-'+format(a,'.3f').replace('.','p')+'.f32le';need(sha(cache/n)==j['members'][n]['sha256'],'exact source native key '+n);keys.append(np.memmap(cache/n,dtype='<f4',mode='r',shape=(nv,3)))
 # Actual original stable collar ring correspondence derived from two
 # actual loft arrays. No invented index or nearest station at juvenile collapse.
 for r in roots:
  ring=np.array(r['ring']);c1,c2=np.array(r['collars']);a=keys[-1]
  end=a[c2].astype(float)+(a[c2].astype(float)-a[c1].astype(float))*(.29/.41)
  ds=np.linalg.norm(end[:,None,:]-a[ring[0]][None,:,:],axis=2);mapping=np.argmin(ds,axis=1)
  need(len(set(mapping.tolist()))==len(mapping) and float(np.max(np.min(ds,axis=1)))<.000003,'actual exact original root collar endpoint permutation')
  r['collar_map']=mapping.tolist();r['actual_collar_mapping_max_error_m']=float(np.max(np.min(ds,axis=1)))
 used=np.flatnonzero(group);local=np.full(nv,-1,np.int32);local[used]=np.arange(len(used),dtype=np.int32)
 tris=[];roles=[];face_ids=[]
 for i in range(nf):
  f=flat[off[i]:off[i+1]]
  if np.all(group[f]>0):
   for k in range(1,len(f)-1):tris.append([local[f[0]],local[f[k]],local[f[k+1]]]);roles.append(int(group[f].max()));face_ids.append(i)
 rings={r['id']:local[np.array(r['ring'])]for r in roots}
 L,R=json.loads((cache/'Original-Organ-Rows.json').read_text());changed=set(np.concatenate([np.array(r['ring']).ravel()for r in roots]+[np.array(r['collars']).ravel()for r in roots]).tolist());need(not changed.intersection(x['host']for x in L+R),'all original leaf/repro host vertices untouched')
 return roots,ages,keys,used,np.asarray(tris,np.int32),np.asarray(roles,np.int32),np.asarray(face_ids,np.int32),rings
def transform(V,age,roots):
 out=V.copy();m=float(sm(.30,.88,age))
 for r in roots:
  ring=np.array(r['ring']);c1,c2=np.array(r['collars']);mapping=np.array(r['collar_map'])
  q=V[ring].astype(float);c=q.mean(1);rel=q-c[:,None,:];x=np.linspace(0,1,len(q));p=r['phase']
  # Existing root V3 was correctly buried at the distal cap, but the
  # visible grade-crossing happened while cross-section was still ~66%
  # of collar diameter. Strong proximal taper and a longer narrow
  # surface run prevent that visually blunt "finger".
  amp=.66+.065*math.sin(p+.8)
  bell=(.08+.92*sm(0.,.31,x))*(1.-sm(.47,.88,x))
  scale=1.-amp*bell
  new=q.copy();new[:,:,:2]=c[:,None,:2]+rel[:,:,:2]*(1.-m*(1.-scale[:,None,None]))
  # Root crest is a flatter exposed cambial mantle, not circular hose.
  vertical=1.-m*(1.-scale[:,None])*.72
  new[:,:,2]=c[:,None,2]+rel[:,:,2]*vertical-m*.105*bell[:,None]*np.maximum(rel[:,:,2],0.)
  # Prescribed physical crest declines gently into actual terrain.  Each
  # root has a different visible run and individual emergence height.
  oldgrade=q[:,:,2]-ground(q);oldcrest=oldgrade.max(1);crest0=float(oldcrest[0])
  end=.49+.055*math.sin(p*1.3+1.);pos=crest0*.86*np.maximum(0.,1.-x/end)**1.48
  # Surface grade reaches zero near tapered end; gradually return below
  # old buried root profile before exact untouched distal stations.
  deep=np.clip((x-end)/(.83-end),0.,1.);target=pos+(oldcrest-pos)*sm(0.,1.,deep)
  h=new[:,:,2]-ground(new);span=h.max(1)-h.min(1)
  target=np.minimum(target,span-.0035)
  desired=oldcrest*(1.-m)+target*m
  # At juvenile ages keep actual old embedded root geometry exactly;
  # at maturity move whole root ring only vertically, never XY center.
  new[:,:,2]+=(desired-h.max(1))[:,None]
  if m==0.:new=q.copy()
  else:
   for k in range(1,len(new)):
    if x[k]>=.83:continue
    prev=new[k-1];cur=new[k];pc=prev.mean(0);cc=cur.mean(0);previous=2*np.max(np.linalg.norm(prev-pc,axis=1));current=2*np.max(np.linalg.norm(cur-cc,axis=1))
    target=previous*.985
    if current>target and current>1e-9:new[k]=cc+(cur-cc)*(target/current)
  new[x>=.83]=q[x>=.83];out[ring]=new.astype(np.float32)
  delta=out[ring[0]][mapping]-V[ring[0]][mapping]
  out[c1]=V[c1]+np.float32(.30)*delta;out[c2]=V[c2]+np.float32(.71)*delta
 return out
def physical_visible_terminal(V,rings):
 out=[]
 for bid,idx in rings.items():
  q=V[idx].astype(float);c=q.mean(1);h=q[:,:,2]-ground(q);dia=2*np.max(np.linalg.norm(q-c[:,None,:],axis=2),axis=1);positive=[]
  for k,hh in enumerate(h):
   if hh.max()<=.002:continue
   # Actual visible cross-sectional outline from soil-edge interpolation.
   ps=[q[k,i]for i in range(len(hh))if hh[i]>=0]
   for i in range(len(hh)):
    j=(i+1)%len(hh)
    if hh[i]*hh[j]<0:
     t=hh[i]/(hh[i]-hh[j]);ps.append(q[k,i]*(1-t)+q[k,j]*t)
   if len(ps)>1:
    a=np.asarray(ps);rad=c[min(k+1,len(c)-1),:2]-c[max(0,k-1),:2];rad/=max(np.linalg.norm(rad),1e-9);side=np.array([-rad[1],rad[0]]);width=float(np.ptp(a[:,:2]@side))
   else:width=0.
   positive.append((k,width,float(hh.max()),float(dia[k])))
  if positive:
   last=positive[-1];out.append({'axis':bid,'visible_ring_count':len(positive),'last_visible_ring':last[0],'last_visible_cross_section_width_m':last[1],'last_visible_full_ring_diameter_m':last[3],'base_full_diameter_m':float(dia[0]),'last_visible_ring_diameter_ratio':last[3]/max(float(dia[0]),1e-9),'last_visible_crest_m':last[2],'diameter_increase_count':int(np.sum(np.diff(dia)>.0005))})
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh audit')
 roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);t0=time.monotonic();new=[];rows=[];held=[];unchanged=[]
 touched=np.unique(np.concatenate([np.array(r['ring']).ravel()for r in roots]+[np.array(r['collars']).ravel()for r in roots]));mask=np.ones(len(keys[0]),bool);mask[touched]=False
 for age,V in zip(ages,keys):
  q=transform(V,age,roots);need(np.array_equal(q[mask],V[mask]),'all outside original root rings and collars bit-identical')
  new.append(q[used]);unchanged.append({'age':age,'old_full_sha256':digest(V),'new_full_sha256':digest(q),'changed_vertices':int(np.sum(np.any(q!=V,axis=1)))})
 vals=[]
 for i,age in enumerate(ages):
  vals.append((age,keys[i][used],new[i]))
  if i+1<len(ages):vals.append(((age+ages[i+1])/2,.5*(keys[i][used]+keys[i+1][used]),.5*(new[i]+new[i+1])))
 for age,v,q in vals:
  old=intersections(v,tri,role,fids);cur=intersections(q,tri,role,fids);og=grades(v,rings);ng=grades(q,rings)
  fail=cur['transverse_triangle_pairs']>old['transverse_triangle_pairs']or ng['floating']>og['floating']
  if fail:held.append({'age':age,'old_crossings':old['transverse_triangle_pairs'],'new_crossings':cur['transverse_triangle_pairs'],'old_floating':og['floating'],'new_floating':ng['floating'],'witnesses':cur['witnesses']})
  rows.append({'age':age,'old_crossing':old['transverse_triangle_pairs'],'new_crossing':cur['transverse_triangle_pairs'],'old_grade':og,'new_grade':ng})
  print(age,old['transverse_triangle_pairs'],cur['transverse_triangle_pairs'],og['floating'],ng['floating'],flush=True)
 doc={'schema':'anuxeve.ginkgo.physical-root-taper-v41-source','source_native_key_cache_sha256':CACHE,'root_plan':roots,'unchanged_outside_vertices':int(mask.sum()),'changed_rows':unchanged,'samples':rows,'adult_old_visible_terminal_geometry':physical_visible_terminal(keys[-1][used],rings),'adult_new_visible_terminal_geometry':physical_visible_terminal(new[-1],rings),'held_samples':held,'root_and_trunk_local_actual_triangles':len(tri),'scope':'Actual twenty native-stocked raw source shape keys and nineteen exact midpoint meshes. Strict transverse source crossing screen; tangency or arbitrary continuous intra-interval geometry not certified; no native optics.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(held),flush=True)
 if held or any(x['diameter_increase_count'] for x in doc['adult_new_visible_terminal_geometry']):sys.exit(3)
if __name__=='__main__':main()
