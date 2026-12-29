"""Actual provisional Jac settled habitat litter source using original mature paired
leaflet lamina and rachis donor geometry, no invented paper flakes. Older
previous-season proposed settled identities separate from current original
source abscission events; actual flight/settlement timing held. Exact old
root, grass and terrain sources preserved; ground contact both fans."""
import json,sys,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd

def terrain(V,F):
 alltri=[];buckets=[]
 for fan in (0,1):
  tri=[]
  for f in F:
   f=f[fan:]+f[:fan];tri.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
  T=V[np.asarray(tri,dtype='i4')];alltri.append(T);b=collections.defaultdict(list)
  for i,t in enumerate(T):
   lo=np.floor(t[:,:2].min(0)*2).astype(int);hi=np.floor(t[:,:2].max(0)*2).astype(int)
   for x in range(lo[0],hi[0]+1):
    for y in range(lo[1],hi[1]+1):b[x,y].append(i)
  buckets.append(b)
 def heights(q):
  q=np.asarray(q,dtype='f8');result=np.full((len(q),2),np.nan);groups=collections.defaultdict(list)
  for i,key in enumerate(np.floor(q*2).astype(int)):groups[tuple(key)].append(i)
  for fan,(T,b)in enumerate(zip(alltri,buckets)):
   for key,ix in groups.items():
    X=T[b[key]];e=X[:,1,:2]-X[:,0,:2];f=X[:,2,:2]-X[:,0,:2];p=q[ix,None,:]-X[None,:,0,:2];det=e[:,0]*f[:,1]-e[:,1]*f[:,0];good=abs(det)>1e-12;det=np.where(good,det,1.)
    u=(p[:,:,0]*f[None,:,1]-p[:,:,1]*f[None,:,0])/det[None,:];t=(e[None,:,0]*p[:,:,1]-e[None,:,1]*p[:,:,0])/det[None,:];m=good[None,:]&(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9)
    zz=X[None,:,0,2]+u*(X[:,1,2]-X[:,0,2])[None,:]+t*(X[:,2,2]-X[:,0,2])[None,:];assert np.all(m.any(1));result[ix,fan]=np.where(m,zz,-np.inf).max(1)
  assert np.isfinite(result).all();return result
 return heights

def main(out):
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');G=need(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f');H=need(D/'dec29-jac-moving-ray-root-four-qualified-collars-v1/jac-moving-ray-root-four-qualified-collars.npz','f1df90752c4971c4eb636d39dd53c3f814d14dfb16c24a38cf60a83b32ecbc55');HC=need(D/'dec29-jac-moving-ray-root-four-qualified-collars-contacts-v1/jac-moving-ray-root-four-qualified-collars-contact-receipt.json','4047751d02276896472cd641fcde8ed7d87b2176cb7aa3b3915956b0cefa087c');B=need(D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1/fresh-jac-mature-graded-patchy-habitat.npz','fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db');BC=need(D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1/fresh-jac-mature-graded-patchy-habitat-receipt.json','d0a30eeaa7ac81dd46a8b681902535daf58aabdb45d3f08a32656b1423ce154a');P=need(D/'dec28-jac-fresh-mature-sessile-winged-bipinnate-donors-v3/fresh-jac-mature-sessile-winged-bipinnate-donors.npz','cb5ddb030302984ad5bae06034839703f42d4ab8ecb433dd040e694cdd969cbc');Z=np.load(C);A=np.load(G);Q=np.load(H);Y=np.load(B);K=np.load(P);assert json.loads(HC.read_bytes())['actual_combined_local_contacts_pass']and json.loads(BC.read_bytes())['actual_source_pass']
 V=np.repeat(A['actual_ground_f451'][None,:,:],6,axis=0).astype('f8');co=A['actual_ground_corners'];off=A['actual_ground_offsets'];F=[co[off[i]:off[i+1]].tolist()for i in range(len(off)-1)];frames=Z['source_frames'];assert np.array_equal(frames,Y['source_frames']);positions=Z['source_actor_world_locations'];vari=Z['source_actor_donor_variants'];ids=Z['source_actor_ids'];events=Z['source_actor_events'];assert len(ids)==5304
 # True source fragments; immutable topology of selected original closed
 # leaflet lamina and the actual rachis. Rigid settle orientation only.
 cache={}
 for k in range(2,7):
  tag=f'donor_{k}';v=K[tag+'_vertices'];f=K[tag+'_triangles'];gr=K[tag+'_group_ranges'];roles=K[tag+'_group_roles'];cache[k]=[]
  wanted=np.flatnonzero(roles==2);wanted=np.r_[np.flatnonzero(roles==0),wanted[np.linspace(0,len(wanted)-1,12).astype(int)]]
  for j in wanted:
   a,b,c,d=gr[j];vv=v[a:b].astype('f8');ff=f[c:d]-a;cen=vv.mean(0);u,ss,vt=np.linalg.svd(vv-cen,full_matrices=False);axes=vt.T
   if np.linalg.det(axes)<0:axes[:,2]*=-1
   q=(vv-cen)@axes;E=np.sort(np.concatenate((ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]])),axis=1);_,n=np.unique(E,axis=0,return_counts=True);assert np.all(n==2)
   q-=np.array([0.,0.,q[:,2].min()]);cache[k].append((int(j),q,ff,int(roles[j])))
 # Full physical old grass enclosure all five stages; root and entire
 # old low wood broad exclusion across all original stage source dates.
 grass=Y['actual_grass_vertices'].reshape(len(frames),-1,28,3);gb=np.stack((grass[:,:,:,:2].min((0,2)),grass[:,:,:,:2].max((0,2))),axis=1);root=Q['vertices'];wood=Z['actual_wood_ring_world'].reshape(-1,3);low=np.concatenate((root[root[:,2]<.10],wood[wood[:,2]<.10]));wl=low[:,:2].min(0)-.06;wh=low[:,:2].max(0)+.06
 grid=collections.defaultdict(list);peer=[];pg=collections.defaultdict(list);step=.25
 def keys(a,b):
  l=np.floor(a/step).astype(int);h=np.floor(b/step).astype(int);return[(x,y)for x in range(l[0],h[0]+1)for y in range(l[1],h[1]+1)]
 for i,(a,b) in enumerate(gb):
  for key in keys(a,b):grid[key].append(i)
 def overlaps(a,b,other):return np.all((other[0]<=b+.0003)&(other[1]>=a-.0003))
 rng=np.random.default_rng(291752);ordered=rng.permutation(len(ids));verts=[];faces=[];offsets=[0];rows=[];col=[];holds=collections.Counter();maxN=2800
 # Two independent settled cohorts. Older previous-season identity is
 # prospective habitat, never falsely labelled historical recovered;
 # new actual source donor shedding is gated by original event.
 for phase,limit in ((0,700),(1,1050),(2,1050)):
  count=0
  for i in ordered:
   if count>=limit:break
   if phase>0 and events[i,(phase-1)*3]<0:continue
   k=int(vari[i]);mode=0 if rng.random()<.20 else int(rng.integers(1,len(cache[k])));gid,v,f,role=cache[k][mode];angle=rng.uniform(0,2*np.pi);rot=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]]);point=positions[i,:2]+rng.normal(0,.90,2);q=v.copy();q[:,:2]=v[:,:2]@rot.T+point;a=q[:,:2].min(0);b=q[:,:2].max(0)
   if np.all((wl<=b)&(wh>=a)):holds['old low wood/root broad enclosure']+=1;continue
   ky=keys(a,b);cand=set(j for key in ky for j in grid[key]);
   if any(overlaps(a,b,gb[j])for j in cand):holds['actual stable grass broad separation']+=1;continue
   cand=set(j for key in ky for j in pg[key]);
   if any(overlaps(a,b,peer[j])for j in cand):holds['actual settled peer broad separation']+=1;continue
   index=len(peer);peer.append((a,b));
   for key in ky:pg[key].append(index)
   start=offsets[-1];verts.append(q);faces.append(f+start);offsets.append(start+len(q));birth=-1. if phase==0 else float(events[i,(phase-1)*3]+2.0);assert phase==0 or birth>451;rows.append((int(ids[i]),k,gid,role,phase,birth));pig=rng.uniform(.65,1.10);col.append([.16*pig,.082*pig,.028*pig] if role==0 else [.21*pig,.094*pig,.029*pig]);count+=1
 assert len(verts)==maxN,(len(verts),holds)
 q=np.concatenate(verts);f=np.concatenate(faces).astype('i4');O=np.asarray(offsets,'i4');PV=[];stats=[];gates=[]
 for fi,t in enumerate(frames):
  height=terrain(V[fi],F)(q[:,:2]);outv=q.copy();mins=[]
  for start,end in zip(O[:-1],O[1:]):
   d=height[start:end].max(1)-q[start:end,2];outv[start:end,2]+=d.max()+.00015;mins.append(float(np.min(outv[start:end,2]-height[start:end].max(1))))
  assert min(mins)>.00014999;PV.append(outv.astype('f4'));gate=np.array([r[-1]<0 or t>=r[-1]for r in rows],dtype=bool);gates.append(gate);stats.append(dict(actual_source_frame=float(t),actual_older_settled_fragments=700,actual_new_abscission_settled_candidates=int(sum(gate)-700),actual_min_all_fragment_corner_clearance_m=min(mins)))
 arr=dict(source_frames=frames,actual_litter_vertices=np.asarray(PV),actual_litter_triangles=f,actual_litter_fragment_vertex_offsets=O,actual_litter_actor_rows=np.asarray(rows,'f8'),actual_litter_fragment_linear_color=np.asarray(col,'f4'),actual_litter_settled_gate=np.asarray(gates))
 assert not out.exists();out.mkdir();p=out/'jac-actual-settled-leaf-rachis-habitat-litter.npz';np.savez_compressed(p,**arr);rec=out/'jac-actual-settled-leaf-rachis-habitat-litter-receipt.json';rec.write_text(json.dumps(dict(scope='Actual provisional J. cuspidifolia mature original donor closed paired leaflet lamina and rachis fragments; exact geometry rigid placement and both actual terrain fans 0.15mm corner clearance. Three separate prospective older prior-season settled habitat and two current original donor dry-cycle release+2 source-phase candidates; full detached flight and precise settlement response explicitly held. Real grass and actual low tree broad separation, stable peer separation, no source geometry altered. Native/art held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(C,G,H,HC,B,BC,P)},actual_source_pass=True,actual_old_previous_season_prospective_fragment_count=700,actual_new_original_abscission_candidate_count=2100,actual_litter_fragment_count=len(rows),actual_rachis_count=int(sum(r[3]==0 for r in rows)),actual_rejected_location_candidates=dict(holds),actual_selected_rows=stats,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(rec),sha(p),len(rows),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
