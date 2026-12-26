"""Species-specific new seed donors and local corridor source forecast
from exact old fruit-recipe candidate valves/census. No native decode.
Jac 12 x 10mm broadly elliptic thin winged seed from provisional Flora
treatment; Albizia 7.5 x 4.35 x 1.5mm flattened unwinged seed from actual
species treatment. Demonstration sample, NOT true full seed count.
AABB clipping conservatively checks every projected inner triangle
intersecting seed footprint for both fan triangulations. No global fall/
wind, no original seed actors to replace, no visible native claim.
"""
from pathlib import Path
import hashlib,json,sys,collections,numpy as np
KPIN='181c8ae0beb2336f598b35bfdb1641084b584a9430b0b22062d9c26ce1815874'
PINS={'jac':'231ee25d2f589f1df8f6d825022b57cc6b7bf03eaac388ea1f2b1a89870a7a36','silk':'a53ba651701efe55bd72500eeaea3916e99ca6d0f5b7c3b97153f4b605022050'}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def seed_mesh(sp):
 h=np.array([.005,.006,.00050]if sp=='jac'else[.002175,.00375,.00075]);N=24
 rad=np.array([.35,.66,1.]);z=h[2]*np.array([.94,.12,.06]if sp=='jac'else[.94,.72,.08])
 p=[(0.,0.,h[2])];f=[];m=[]
 for side in (1,-1):
  for rr,zz in zip(rad,z):
   for j in range(N):
    a=2*np.pi*j/N;p.append((h[0]*rr*np.cos(a),h[1]*rr*np.sin(a),side*zz))
 p.append((0.,0.,-h[2]));last=len(p)-1
 def add(face,material):f.append(tuple(face));m.append(material)
 for side,offset in ((1,1),(-1,1+3*N)):
  for j in range(N):
   a=offset+j;b=offset+(j+1)%N;faces=[(0 if side==1 else last,a,b)]
   for k in range(2):faces.append((a+k*N,a+(k+1)*N,b+(k+1)*N,b+k*N))
   for k,x in enumerate(faces):add(x if side==1 else x[::-1],int(sp=='jac'and k>0))
 for j in range(N):
  a=1+2*N+j;b=1+2*N+(j+1)%N
  add((a,a+3*N,b+3*N,b),int(sp=='jac'))
 E=collections.defaultdict(list)
 for face in f:
  for a,b in zip(face,face[1:]+face[:1]):E[tuple(sorted([a,b]))].append((a,b))
 assert all(len(x)==2 and x[0]==x[1][::-1]for x in E.values())and len(p)-len(E)+len(f)==2
 P=np.array(p,dtype='f4');ts=[]
 for face in f:
  ts.extend((face[0],face[j],face[j+1])for j in range(1,len(face)-1))
 t=P[np.asarray(ts,dtype='i4')].astype('f8')
 ar=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);vol=float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6.)
 assert vol>0. and np.linalg.norm(ar,axis=1).min()>1.e-11 and np.max(abs(np.max(abs(P),axis=0)-h))<1.e-8
 return h,dict(candidate_seed_xyz_float32_m=P.tolist(),candidate_seed_faces=f,candidate_seed_material_class=m,candidate_seed_half_bounds_xyz_m=h.tolist(),actual_candidate_seed_positive_volume_m3=vol,actual_candidate_seed_closed_manifold=True,actual_seed_species_size_is_approximate_illustrative_body_and_wing=(sp=='jac'))
def clip(poly,axis,cut,keep):
 if len(poly)==0:return poly
 out=[];a=poly[-1];active=(a[axis]-cut)*keep>=-1.e-14
 for b in poly:
  bactive=(b[axis]-cut)*keep>=-1.e-14
  if bactive!=active:
   den=b[axis]-a[axis];assert abs(den)>1.e-18
   t=(cut-a[axis])/den;x=a+(b-a)*t;x[axis]=cut;out.append(x)
  if bactive:out.append(b)
  a=b;active=bactive
 return np.array(out,dtype='f8').reshape(-1,3)
def bounds(T,rect):
 # For each piecewise-linear actual local candidate surface, affine z
 # extrema over a clipped projected triangle occur at polygon vertices.
 l,r,b,t=rect;mins=T[:,:,:2].min(1);maxs=T[:,:,:2].max(1)
 valid=np.flatnonzero((mins[:,0]<=r)&(maxs[:,0]>=l)&(mins[:,1]<=t)&(maxs[:,1]>=b))
 lo=1.;hi=-1.;area=0.
 for k in valid:
  x=T[k]
  for ax,c,s in [(0,l,1),(0,r,-1),(1,b,1),(1,t,-1)]:x=clip(x,ax,c,s)
  if len(x)<3:continue
  a=abs(float(np.sum(x[:,0]*np.roll(x[:,1],-1)-x[:,1]*np.roll(x[:,0],-1))))*.5
  if a<1.e-16:continue
  area+=a;lo=min(lo,float(x[:,2].min()));hi=max(hi,float(x[:,2].max()))
 expected=(r-l)*(t-b)
 return lo,hi,float(abs(area-expected)/expected),len(valid)
def inner_triangles(p):
 # local candidate ordering: 112 outer and 112 inner points; 14 source
 # stations by 8 angular samples. Independent two diagonal fans.
 inn=p[112:].reshape(14,8,3);q=[]
 for a in range(13):
  for b in range(7):q.append([inn[a,b],inn[a,b+1],inn[a+1,b+1],inn[a+1,b]])
 f=np.array(q)
 return [np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]),np.concatenate([f[:,[1,2,3]],f[:,[1,3,0]]])]
def plane_gap(u,l,lo,hi):
 uu=uu0=np.array([lo,hi]+u[(u[:,1]>lo)&(u[:,1]<hi),1].tolist())
 assert np.array_equal(u[:,1],l[:,1])and lo>=u[0,1]and hi<=u[-1,1]
 upper=float(np.interp(uu,u[:,1],u[:,2]).min());lower=float(np.interp(uu,l[:,1],l[:,2]).max())
 return lower,upper
def main(folder,sp):
 f=folder/'exact_original_fruit_recipe_valves_source_v2.py';p=folder/'actual-fruit-recipe-source-valve-forecast-v2-attempt1'/(sp+'.json');assert sha(f)==KPIN and sha(p)==PINS[sp]
 K={'__name__':'source_forecast_local_seed'};exec(compile(f.read_bytes(),f.name,'exec'),K);R=read(p);h,mesh=seed_mesh(sp);rows=[]
 # Each example seed is a new local mesh only, not created in old file.
 phases=np.linspace(0.,1.,41)
 for r in R['actual_native_old_two_variants_body_recipe_valve_rows']:
  v=np.asarray(r['exact_pinned_original_recipe_body_xyz_m'],dtype='f4');assert hd(v)==r['exact_pinned_original_recipe_body_xyz_float32_sha256'];L=r['source_recipe_native_fruit_length_m']
  uv=K['local_mesh'](v,sp,1);lv=K['local_mesh'](v,sp,-1);c=uv[-1];d=lv[-1];assert np.array_equal(c,d)
  frames=[]
  for ph in phases:
   x,u,_=K['opened'](uv[0],c,float(ph),1,sp);y,l,_=K['opened'](lv[0],d,float(ph),-1,sp)
   frames.append((x,u,y,l,inner_triangles(x),inner_triangles(y)))
  # Deterministic small visible sample, no inferred full seed count.
  candidate=[(t,s*.0066,s)for t in (.28,.51,.74)for s in (-1,1)]if sp=='jac'else[(t,0.,(-1 if i%2==0 else 1))for i,t in enumerate(np.arange(.15,.86,.0098/L))]
  have=[];held=[]
  for i,(t,offset,side)in enumerate(candidate):
   y0=t*L;x0=float(np.interp(y0,c[:,1],c[:,0]))+offset
   stored=[];fail=False;corr=[]
   for k,(x,u,y,l,U,V)in enumerate(frames):
    sy=float(np.interp(y0,c[:,1],u[:,1]));sx=x0
    rect=[sx-h[0],sx+h[0],sy-h[1],sy+h[1]]
    if rect[2]<u[0,1]or rect[3]>u[-1,1]:fail=True;break
    ub=[bounds(q,rect)for q in U];lb=[bounds(q,rect)for q in V]
    if max(q[2]for q in ub+lb)>2.e-6:fail=True;break
    low=max(q[1]for q in lb);high=min(q[0]for q in ub);clear=.5*(high-low)-h[2]
    if clear<=.00008:fail=True;break
    stored.append((sx,sy,.5*(high+low),clear))
    ll,uu=plane_gap(u,l,rect[2],rect[3]);gap=.5*(uu-ll)-h[2]
    corr.append((ll,uu,gap))
   if fail:held.append(dict(candidate_seed=i,reason='full conservative inner source cavity rectangle or clearance held'));continue
   # Seed exits only AFTER the opening seam planes provide a
   # source-wide gap beyond the seed thickness and additional 1.15mm
   # per-side budget. Old seam tube positions and real remaining
   # pedicel/septum contact still need independent ACTUAL native check.
   eligible=[j for j in range(12,33)if all(q[2]>.00115 for q in corr[j:])]
   if not eligible:held.append(dict(candidate_seed=i,reason='seed local source opening corridor never reaches conservative margin'));continue
   first=eligible[0];start=min(32,first+2+(i%4));end=min(40,start+8+(i%3));assert end>start
   path=[]
   escape_x=side*(max(max(float(np.max(abs(z[0][:,0]))),float(np.max(abs(z[2][:,0]))))for z in frames)+h[0]+.003)
   # Blend inside the still-open cavity into conservative seam corridor
   # while x is fixed, then move outward. Never disappear at edge.
   for k,(sx,sy,sz,cl)in enumerate(stored):
    ll,uu,gap=corr[k]
    if k<start:
     zz=sz;xx=sx
     if k>=first:
      w=float(K['sm']((k-first)/max(1,start-first)));zz=sz*(1-w)+.5*(uu+ll)*w
     clearance=cl
    else:
     w=float(K['sm']((k-start)/(end-start)));xx=sx+(escape_x-sx)*w;zz=.5*(ll+uu);clearance=gap
    if k>=start:assert clearance>.00115
    if first<=k<start:
     # Convex blend of two fitted z centers needs both in the actual
     # complete inside cavity (the plane corridor is a subset).
     assert min(sz-h[2]-(sz-cl-h[2]), gap)>.00008
    path.append([float(phases[k]),xx,sy,zz,float(clearance)])
   assert abs(path[-1][1])>max(float(np.max(abs(frames[-1][0][:,0]))),float(np.max(abs(frames[-1][2][:,0]))))+h[0]+.002
   have.append(dict(candidate_seed=i,illustrative_seed_id=f'{sp}-{r["variant"]}-source-seed-{i}',source_storage_station=t,source_storage_x_offset_m=offset,source_escape_side=side,source_min_all_phase_conservative_inner_cavity_clearance_m=float(min(x[3]for x in stored)),source_first_possible_clear_corridor_phase=float(phases[first]),source_true_escape_start_phase=float(phases[start]),source_true_escape_exit_phase=float(phases[end]),source_local_seed_path_phase_xyz_and_margin=path,source_no_seed_disappearance_or_world_flight_claim=True))
  # Conservative candidate AABBs may overlap at some phases; reject
  # overlapping seeds instead of claiming a false packed sample.
  accepted=[];rejected=[]
  for x in have:
   a=np.asarray(x['source_local_seed_path_phase_xyz_and_margin'])[:,1:4];bady=[]
   for q in accepted:
    b=np.asarray(q['source_local_seed_path_phase_xyz_and_margin'])[:,1:4]
    if np.any(np.all(np.abs(a-b)<=2*h[None,:]+.00005,axis=1)):bady.append(q['candidate_seed'])
   if bady:rejected.append(dict(candidate_seed=x['candidate_seed'],source_conflicting_accepted_seed_candidates=bady))
   else:accepted.append(x)
  assert len(accepted)>0,(sp,r['variant'],held,rejected)
  rows.append(dict(variant=r['variant'],actual_native_old_full_source_donor_sha256=r['actual_native_old_full_donor_position_sha256'],candidate_local_source_seed_station_count=len(accepted),candidate_local_source_seed_paths=accepted,held_source_seed_candidate_rows=held,held_source_seed_overlap_rows=rejected,actual_candidate_seed_aabb_nonoverlap_all_41_source_sampled_phases=True))
 return dict(scope='Species-based new local seed mesh and small illustrative seed packet; source recipe valve local cavity AABB clipping proof from exact original source topology census and pinned candidate geometry. Conservative two inner fan footprint bounds and shared-station gap through 41 sampled phases; local exit only, actual old seam tube native bytes, existing native fruit actor transform/attachment, septum/pedicel, full-world released-seed/wind paths and actual native appearance remain unverified. No exact full botanical seed count or dispersal claim.',species_slug=sp,exact_source_valve_forecast_sha256=sha(p),exact_source_valve_kernel_sha256=sha(f),seed_donor=mesh,source_candidate_variant_rows=rows,actual_source_no_full_native_decode_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
