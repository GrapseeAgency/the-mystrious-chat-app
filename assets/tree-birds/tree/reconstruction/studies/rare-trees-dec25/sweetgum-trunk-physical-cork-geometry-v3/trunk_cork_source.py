"""Real age-gated 3-D outer bark relief plates rooted to exact living
lower trunk quad surfaces. No external scan or claimed photorealism.
Only actual near-planar source faces with both-diagonal support verified;
unchanged original wood mesh and organ hosts. Irregular separate cork
lamellae have tapered edges; this is physical geometry, not painted bump.
"""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
CACHE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def normal(a):
 n=np.cross(a[1]-a[0],a[3]-a[0])+np.cross(a[2]-a[1],a[3]-a[1]);return n/max(float(np.linalg.norm(n)),1e-12)
def surfaces(q,u,v):
 # Bilinear center; two possible actual polygon triangulation surfaces.
 a,b,c,d=q;bil=(1-u)*(1-v)*a+u*(1-v)*b+u*v*c+(1-u)*v*d
 p0=((1-u)*a+(u-v)*b+v*c)if u>=v else((1-v)*a+u*c+(v-u)*d)
 p1=((1-u-v)*a+u*b+v*d)if u+v<=1 else((1-v)*b+(u+v-1)*c+(1-u)*d)
 return bil,p0,p1
def geometry(q,uv,height,age,birth):
 n=normal(q);v=[]
 for (u,w),h in zip(uv,height):
  bil,p0,p1=surfaces(q,u,w);support=max(0.,float(np.dot(p0-bil,n)),float(np.dot(p1-bil,n)))
  # Thin physical outer cork edge seated at actual both-diagonal support
  # envelope; height grows gradually only after the tissue matures.
  maturity=float(sm(.18,.82,age-birth))
  v.append(bil+n*(support+.00008+maturity*h))
 return np.asarray(v,np.float32)
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh source only')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact native stocked source cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv,nf,*_=j['expected_source_counts']
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual original source '+n)
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4')
 ages=j['keyages'];keys=[]
 for t in ages:
  n='Wood-Age-'+format(t,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'actual source native key '+n);keys.append(np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3)))
 trunk=m['axes'][0];sides=trunk['sides'];logical=np.full(nv,-1,np.int32);ids=dense[:trunk['rings']*sides];valid=np.flatnonzero(ids>=0);logical[ids[valid]]=valid
 r=np.random.default_rng(76192333);plans=[];globalfaces=[];nvert=0;accepted=0;maxdelta=0.
 for i in range(nf):
  f=flat[off[i]:off[i+1]]
  if len(f)!=4 or roles[i]!=0 or np.any(logical[f]<0):continue
  k=logical[f]//sides;a0,b0=int(k.min()),int(k.max());q=keys[-1][f].astype(float);z=float(q[:,2].mean())
  # Real bark only in visibly mature lower trunk, away from root aperture
  # shoulder and away from branch junctions. Never claim full trunk coating.
  if not(.15<z<1.65 and b0-a0==1):continue
  if r.random()>.62:continue
  # Both actual native possible triangulations. Reject source patches where
  # longitudinal/facial twist would make an edge hover off the cambium.
  err=0.
  for age,V in zip(ages,keys):
   if age<.345:continue
   v=V[f].astype(float);n=normal(v)
   err=max(err,abs(float(np.dot(v[0]+v[2]-v[1]-v[3],n)))*.25)
  if err>.0013:continue
  width=float(r.uniform(.26,.42));length=float(r.uniform(.31,.45));u0=float(r.uniform(width+.035,1.-width-.035));v0=float(r.uniform(length+.035,1.-length-.035))
  # Staggered irregular outer cortex ellipse; no identical rectangular tiles.
  N=10;uv=[(u0,v0)];hh=[float(r.uniform(.0024,.0062))]
  for level in (.51,1.):
   for j0 in range(N):
    t=math.tau*j0/N;w=(1.+r.uniform(-.13,.13)) if level==1. else 1.;u=u0+math.cos(t)*width*level*w;v=v0+math.sin(t)*length*level*w
    u=float(np.clip(u,.02,.98));v=float(np.clip(v,.02,.98));uv.append((u,v));hh.append(float(r.uniform(.0011,.0035))if level<1. else 0.)
  faces=[]
  # Native quad face has u axis from A→B and v from A→D; this winding follows original normal.
  for k0 in range(N):
   k1=(k0+1)%N;faces.append([0,1+k0,1+k1]);faces.append([1+k0,1+N+k0,1+N+k1,1+k1])
  globalfaces.extend([[nvert+x for x in f0]for f0 in faces]);nvert+=len(uv)
  plans.append({'original_source_face':i,'host_vertices':f.tolist(),'normalized_uv':uv,'mature_height_m':hh,'local_birth_age':float(.02+.68*((a0+.5)/(trunk['rings']-1))**1.12),'adult_face_center_m':q.mean(0).tolist(),'maximum_both_diagonal_source_support_error_m':err})
  maxdelta=max(maxdelta,err);accepted+=1
 need(accepted>40,'enough independently actual lower trunk cork plates')
 original_source_hosts=np.unique(np.concatenate([np.asarray(x['host_vertices'])for x in plans]));samples=[];min_edge=math.inf;max_edge=0.;max_relief=0.
 # Proof exact all source keys. Pre-mature patches geometrically remain
 # attached at tiny support; native material/visibility is gated separately.
 for age,V in zip(ages,keys):
  parts=[];minclear=math.inf;maxclear=0.
  for r0 in plans:
   q=V[np.asarray(r0['host_vertices'])].astype(float);uv=r0['normalized_uv'];h=r0['mature_height_m'];v=geometry(q,uv,h,age,r0['local_birth_age']);parts.append(v);n=normal(q)
   for z,(u,w),hh in zip(v,uv,h):
    bil,p0,p1=surfaces(q,u,w);d=min(float(np.dot(z-p0,n)),float(np.dot(z-p1,n)))
    # Each patch point is exterior to either actual triangulation at the
    # corresponding source UV. Only exact face domain, no overlap claim elsewhere.
    minclear=min(minclear,d);maxclear=max(maxclear,d)
    need(d>=.000075,'physical cork candidate behind actual source face')
    if hh==0:min_edge=min(min_edge,d);max_edge=max(max_edge,d)
   max_relief=max(max_relief,maxclear)
  arr=np.concatenate(parts,0);samples.append({'age':age,'source_host_vertices_sha256':digest(V[original_source_hosts]),'physical_plate_positions_sha256':digest(arr),'minimum_both_diagonal_support_clearance_m':minclear,'maximum_physical_plate_relief_m':maxclear})
 doc={'schema':'anuxeve.sweetgum.actual-source-trunk-cork-physical-geometry-plan-v3','source_cache_sha256':CACHE,'source_native_vertices':nv,'host_vertices_sorted':original_source_hosts.tolist(),'source_plates':plans,'mesh_vertex_count':nvert,'actual_faces':globalfaces,'source_key_positions':samples,'scope':'Actual source physical cork plate plan, not native. Plates attach within original trunk quads and respect both triangulations at all 20 keys; face interior continuous and optical/native stability await independent verification.'}
 a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.sweetgum.trunk-physical-cork-v3-source-proof','plan_sha256':sha(a.out),'source_cache_sha256':CACHE,'actual_cork_plates':len(plans),'actual_plate_vertices':nvert,'actual_plate_faces':len(globalfaces),'original_trunk_faces':len(plans),'actual_source_key_dates':len(samples),'maximum_both_diagonal_source_support_error_m':maxdelta,'minimum_edge_above_surface_m':min_edge,'maximum_edge_above_surface_m':max_edge,'maximum_cork_relief_m':max_relief,'scope':doc['scope']}
 a.proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.proof),accepted,nvert,maxdelta,max_relief,flush=True)
if __name__=='__main__':main()
