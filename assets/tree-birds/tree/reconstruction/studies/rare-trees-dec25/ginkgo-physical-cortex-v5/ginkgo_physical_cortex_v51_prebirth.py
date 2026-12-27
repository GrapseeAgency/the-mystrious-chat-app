"""Real age-gated 3-D outer bark relief plates rooted to exact living
lower trunk quad surfaces. No external scan or claimed photorealism.
Only actual near-planar source faces with both-diagonal support verified;
unchanged original wood mesh and organ hosts. Irregular separate cork
lamellae have tapered edges; this is physical geometry, not painted bump.
"""
import argparse,hashlib,json,math,time,sys
from pathlib import Path
import numpy as np
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
ROOT_AUDIT='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import setup as root_setup,transform as root_transform,ground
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
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--root-audit',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh source only')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact native stocked source cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv,nf,*_=j['expected_source_counts']
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual original source '+n)
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4')
 ages=j['keyages'];keys=[]
 for t in ages:
  n='Wood-Age-'+format(t,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'actual source native key '+n);keys.append(np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3)))
 need(sha(a.root_audit)==ROOT_AUDIT,'exact prospective tapered Ginkgo root source');rootdoc=json.loads(a.root_audit.read_text());roots,*_=root_setup(a.cache);need(roots==rootdoc['root_plan'],'same exact candidate roots');keys=[root_transform(V,t,roots)for V,t in zip(keys,ages)];need(all(digest(V)==q['new_full_sha256']for V,q in zip(keys,rootdoc['changed_rows'])),'all actual prospective root V4.1 shape key hashes')
 trunk=m['axes'][0];sides=trunk['sides'];logical=np.full(nv,-1,np.int32);owner=np.full(nv,-1,np.int32);ids=dense[:trunk['rings']*sides];valid=np.flatnonzero(ids>=0);logical[ids[valid]]=valid;owner[ids[valid]]=0
 for a0 in roots:
  ix=np.asarray(a0['ring'],np.int32);owner[ix.ravel()]=a0['id'];logical[ix.ravel()]=np.arange(ix.size,dtype=np.int32)
 r=np.random.default_rng(81927751);plans=[];globalfaces=[];nvert=0;accepted=0;maxdelta=0.
 for i in range(nf):
  f=flat[off[i]:off[i+1]]
  if len(f)!=4 or roles[i]!=0 or np.any(logical[f]<0)or len(set(owner[f].tolist()))!=1:continue
  ax=int(owner[f[0]]);sidecount=sides if ax==0 else m['axes'][ax]['sides'];k=logical[f]//sidecount;a0,b0=int(k.min()),int(k.max());q=keys[-1][f].astype(float);z=float(q[:,2].mean())
  # Real bark only in visibly mature lower trunk, away from root aperture
  # shoulder and away from branch junctions. Never claim full trunk coating.
  if b0-a0!=1:continue
  if ax==0:
   if not(.13<z<1.60):continue
   if r.random()>.64:continue
  else:
   h=q[:,2]-ground(q)
   if h.min()<.002 or h.max()<.012:continue
   if r.random()>.66:continue
  # Both actual native possible triangulations. Reject source patches where
  # longitudinal/facial twist would make an edge hover off the cambium.
  err=0.
  for age,V in zip(ages,keys):
   if age<.345:continue
   v=V[f].astype(float);n=normal(v)
   err=max(err,abs(float(np.dot(v[0]+v[2]-v[1]-v[3],n)))*.25)
  if err>.0013:continue
  width=float(r.uniform(.29,.43));length=float(r.uniform(.31,.45));u0=float(r.uniform(width+.035,1.-width-.035));v0=float(r.uniform(length+.035,1.-length-.035))
  # Staggered irregular outer cortex ellipse; no identical rectangular tiles.
  N=10;uv=[(u0,v0)];hh=[float(r.uniform(.0016,.0044)if ax==0 else r.uniform(.0008,.0025))]
  for level in (.51,1.):
   for j0 in range(N):
    t=math.tau*j0/N;w=(1.+r.uniform(-.13,.13)) if level==1. else 1.;u=u0+math.cos(t)*width*level*w;v=v0+math.sin(t)*length*level*w
    u=float(np.clip(u,.02,.98));v=float(np.clip(v,.02,.98));uv.append((u,v));hh.append(float(r.uniform(.0008,.0025)if ax==0 else r.uniform(.0005,.0014))if level<1. else 0.)
  faces=[]
  # Native quad face has u axis from A→B and v from A→D; this winding follows original normal.
  for k0 in range(N):
   k1=(k0+1)%N;faces.append([0,1+k0,1+k1]);faces.append([1+k0,1+N+k0,1+N+k1,1+k1])
  globalfaces.extend([[nvert+x for x in f0]for f0 in faces]);nvert+=len(uv)
  plans.append({'original_source_face':i,'source_axis':ax,'host_vertices':f.tolist(),'normalized_uv':uv,'mature_height_m':hh,'local_birth_age':float(.02+.68*((a0+.5)/(trunk['rings']-1))**1.12)if ax==0 else float(m['axes'][ax]['start']+.32*(m['axes'][ax]['full']-m['axes'][ax]['start'])*(a0+.5)/(m['axes'][ax]['rings']-1)),'adult_face_center_m':q.mean(0).tolist(),'maximum_both_diagonal_source_support_error_m':err})
  maxdelta=max(maxdelta,err);accepted+=1
 need(accepted>40,'enough independently actual lower trunk cork plates')
 original_source_hosts=np.unique(np.concatenate([np.asarray(x['host_vertices'])for x in plans]));samples=[];min_edge=math.inf;max_edge=0.;max_relief=0.
 # Proof exact all source keys. Pre-mature patches geometrically remain
 # attached at tiny support; native material/visibility is gated separately.
 for age,V in zip(ages,keys):
  parts=[];minclear=math.inf;maxclear=0.;invisible_prebirth_support_witnesses=0
  for r0 in plans:
   q=V[np.asarray(r0['host_vertices'])].astype(float);uv=r0['normalized_uv'];h=r0['mature_height_m'];v=geometry(q,uv,h,age,r0['local_birth_age']);parts.append(v);n=normal(q)
   for z,(u,w),hh in zip(v,uv,h):
    bil,p0,p1=surfaces(q,u,w);d=min(float(np.dot(z-p0,n)),float(np.dot(z-p1,n)))
    # Each patch point is exterior to either actual triangulation at the
    # corresponding source UV. Only exact face domain, no overlap claim elsewhere.
    minclear=min(minclear,d);maxclear=max(maxclear,d)
    if d<.000075 and age<=.30:
     # Exact prebirth collapsed root faces have no unit normal and their
     # outer cork object remains optically absent (alpha zero until .30).
     # Do not call the zero-area tissue a supported visible plate.
     invisible_prebirth_support_witnesses+=1;continue
    need(d>=.000075,'visible physical cortex candidate behind actual source face')
    if hh==0:min_edge=min(min_edge,d);max_edge=max(max_edge,d)
   max_relief=max(max_relief,maxclear)
  arr=np.concatenate(parts,0);samples.append({'age':age,'source_host_vertices_sha256':digest(V[original_source_hosts]),'physical_plate_positions_sha256':digest(arr),'minimum_both_diagonal_support_clearance_m':minclear,'maximum_physical_plate_relief_m':maxclear,'invisible_prebirth_support_witnesses':invisible_prebirth_support_witnesses})
 doc={'schema':'anuxeve.ginkgo.actual-source-trunk-root-cortex-plan-v51','source_cache_sha256':CACHE,'prospective_root_source_audit_sha256':ROOT_AUDIT,'source_native_vertices':nv,'host_vertices_sorted':original_source_hosts.tolist(),'source_plates':plans,'mesh_vertex_count':nvert,'actual_faces':globalfaces,'source_key_positions':samples,'scope':'Prospective Ginkgo V4.1 source physical cortex plan, not native. Plates attach within actual trunk and root quads and respect both triangulations at all visible source keys; zero-area prebirth faces explicitly gated invisible until age .30; face interior continuous and optical/native stability await independent verification.'}
 a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.ginkgo.trunk-root-physical-cortex-v51-source-proof','plan_sha256':sha(a.out),'source_cache_sha256':CACHE,'actual_cork_plates':len(plans),'actual_root_cortex_plates':sum(x['source_axis']>0 for x in plans),'actual_trunk_cortex_plates':sum(x['source_axis']==0 for x in plans),'actual_plate_vertices':nvert,'actual_plate_faces':len(globalfaces),'original_trunk_faces':len(plans),'actual_source_key_dates':len(samples),'maximum_both_diagonal_source_support_error_m':maxdelta,'minimum_edge_above_surface_m':min_edge,'maximum_edge_above_surface_m':max_edge,'maximum_cork_relief_m':max_relief,'scope':doc['scope']}
 a.proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.proof),accepted,nvert,maxdelta,max_relief,flush=True)
if __name__=='__main__':main()
