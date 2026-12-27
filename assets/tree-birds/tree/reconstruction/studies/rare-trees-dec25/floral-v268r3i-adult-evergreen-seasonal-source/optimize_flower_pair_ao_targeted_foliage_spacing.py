"""Bounded one-date actual source juvenile leaf shell arrangement probe.
Source world rest positions + original wind quaternion interpolation model.
No native, no full date scan. Strict triangle crossing pairs, no coplanar test."""
import argparse,sys,pathlib,json,types,importlib.util,re,math
import numpy as np,copy

from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
s=importlib.util.spec_from_file_location('stub',a.stub);stu=importlib.util.module_from_spec(s);s.loader.exec_module(stu);m=types.ModuleType('mathutils');m.Vector=stu.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.engine))
from plant_graph import graph,source_mounted_tracks,add
from vascular_skin_final import Skin
from animation_plan import scale_rows,visibility_rows,pioneer_rows,upper_individual_leaf_rows,foliage_rows,evaluated_scalar_rows,wind_bin,wind_samples
from juvenile_arrangement import flex_upper_blade,JUVENILE_ARRANGEMENT
from juvenile_foliage_spacing import foliage_members,flex_foliage_member
from camellia_crown_orientation import cluster_signature,camellia_crown_roll
from rhododendron_crown_orientation import rho_cluster_signature,rho_crown_roll
from organs import pioneer_geo,juvenile_upper_leaf_geo,adult_annual_foliage_geo
F=115;M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
def rot(s,k,g,rho):
 t=np.array(s['tangent']);t=t/np.linalg.norm(t);cross=np.cross([0,0,1],t);dot=t[2];q=np.r_[cross,1+dot];q=q/np.linalg.norm(q);base=Rotation.from_quat(q)
 rows=wind_samples(wind_bin(s['phase']));lo=max((x for x in rows if x[0]<=F),key=lambda x:x[0]);hi=min((x for x in rows if x[0]>=F),key=lambda x:x[0]);x=Rotation.from_euler('xyz',lo[1]).as_quat();y=Rotation.from_euler('xyz',hi[1]).as_quat();u=(F-lo[0])/max(1,hi[0]-lo[0]);z=x*(1-u)+y*u;wind=Rotation.from_quat(z/np.linalg.norm(z))
 az=s['real_leaf_azimuth'] if k=='upper' else (rho_crown_roll(s,rho_cluster_signature(g)) if rho else camellia_crown_roll(s,cluster_signature(g))) if k=='foliage' else 0.
 return base*wind*Rotation.from_rotvec([0,0,az])
def cross(p,q,T):
 d=q-p;v0=T[:,0];e1=T[:,1]-v0;e2=T[:,2]-v0;h=np.cross(d,e2);den=np.einsum('ij,ij->i',e1,h);ok=np.abs(den)>1e-13;safe=np.where(ok,den,1.);s=p-v0;u=np.einsum('ij,ij->i',s,h)/safe;qq=np.cross(s,e1);v=np.einsum('ij,ij->i',d,qq)/safe;t=np.einsum('ij,ij->i',e2,qq)/safe
 return ok&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)&(t>1e-5)&(t<1-1e-5)
def tri_block(g,xyz,rho):
 # Only actual blade shell faces, not petiole center/vein overlap.
 isleaf=set()
 for lo in set([q[0]for q in g.leaf_pivots]+list(g.rho_mature_leaf_frames)):isleaf.update(range(lo+18,lo+18+(35 if rho else 49)*14))
 tri=[(f[0],f[k],f[k+1])for f in g.f if all(i in isleaf for i in f)for k in range(1,len(f)-1)]
 if not tri:return None
 T=xyz[np.asarray(tri)];c=T.mean(1);r=np.linalg.norm(T-c[:,None,:],axis=2).max(1)
 return T,c,r,cKDTree(c),T.min(1),T.max(1)
def contact(A,B):
 if A is None or B is None:return 0
 A,ca,ra,ka,la,ha=A;B,cb,rb,kb,lb,hb=B
 if np.any(ha.max(0)<lb.min(0))or np.any(hb.max(0)<la.min(0)):return 0
 p=ka.sparse_distance_matrix(kb,float(ra.max()+rb.max()),output_type='coo_matrix');x,y=p.row,p.col
 keep=(p.data<=ra[x]+rb[y])&np.all(ha[x]>=lb[y],axis=1)&np.all(hb[y]>=la[x],axis=1);U=A[x[keep]];V=B[y[keep]]
 yes=np.zeros(len(U),dtype=bool)
 for k in range(3):yes|=cross(U[:,k],U[:,(k+1)%3],V)|cross(V[:,k],V[:,(k+1)%3],U)
 return int(yes.sum())
def arrange(slug):
 rho=slug.startswith('rhodo');cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);tracks=source_mounted_tracks(skin,axes,sites,slug,[F]);donors={};active=[]
 for i,s in enumerate(sites):
  k='upper' if s.get('individual_upper') else 'pioneer' if s.get('interim') else 'foliage'
  rows=scale_rows(upper_individual_leaf_rows(s) if k=='upper' else pioneer_rows(s) if k=='pioneer' else foliage_rows(s))
  w=evaluated_scalar_rows(rows,F);vis=next(v for f,v in reversed(visibility_rows(rows))if f<=F)
  if vis:continue
  key=k,s['variant']
  if key not in donors:donors[key]=(juvenile_upper_leaf_geo if k=='upper' else pioneer_geo)(rho,cfg,key[1],M) if k!='foliage' else adult_annual_foliage_geo(rho,cfg,key[1],M)[0]
  g=donors[key]
  if k=='upper' and i in JUVENILE_ARRANGEMENT.get(slug,{}):
   vv,pitch,roll=JUVENILE_ARRANGEMENT[slug][i];assert vv==key[1];g=flex_upper_blade(copy.deepcopy(g),pitch,roll)
  loc=np.array(add(s['point'],dict(tracks[i])[F]if i in tracks else (0.,0.,0.)));rotation=rot(s,k,g,rho)
  xyz=rotation.apply(np.asarray(g.v)*w)+loc
  active.append(dict(site=i,kind=k,variant=key[1],block=tri_block(g,xyz,rho),g=g,rotation=rotation,location=loc,scale=w))
 def pair_rows():
  pairs=[]
  for i,A in enumerate(active):
   for B in active[i+1:]:
    n=contact(A['block'],B['block'])
    if n:pairs.append([A['site'],A['kind'],B['site'],B['kind'],n])
  return pairs
 baseline=pair_rows();selected={}
 # Stage AN actual observed remaining source contact pairs. Only implicated
 # juvenile foliage sites are inspected, not a global variant search.
 targets=sorted({v for q in baseline for v,k in ((q[0],q[1]),(q[2],q[3]))if k=='foliage'})
 candidates=[(-.18,0.),(.18,0.),(-.34,0.),(.34,0.),(-.50,0.),(.50,0.),(-.62,0.),(.62,0.),(0.,-.40),(0.,.40),(-.40,-.32),(-.40,.32),(.40,-.32),(.40,.32)]
 def member_block(g,xyz,lo,hi):
  isleaf=set(range(lo+18,lo+18+(35 if rho else 49)*14))
  tri=[(f[0],f[k],f[k+1])for f in g.f if all(i in isleaf for i in f)for k in range(1,len(f)-1)]
  T=xyz[np.asarray(tri)];c=T.mean(1);r=np.linalg.norm(T-c[:,None,:],axis=2).max(1)
  return T,c,r,cKDTree(c),T.min(1),T.max(1)
 for sid in targets:
  row=next(q for q in active if q['site']==sid);assert row['kind']=='foliage' and sites[sid].get('juvenile') and not sites[sid]['flower']
  g=copy.deepcopy(row['g']);members=foliage_members(g,rho)
  xyz=row['rotation'].apply(np.asarray(g.v)*row['scale'])+row['location']
  blocks=[member_block(g,xyz,lo,hi)for lo,hi,_ in members]
  others=[q for q in active if q is not row]
  initial=[sum(contact(b,q['block'])for q in others)for b in blocks]
  selected[sid]=[]
  for j in sorted((i for i,x in enumerate(initial)if x),key=lambda i:-initial[i]):
   lo,hi,_=members[j];oldblock=blocks[j]
   ext=[contact(oldblock,q['block'])for q in others];intra=[contact(oldblock,b)if k!=j else 0 for k,b in enumerate(blocks)]
   oldscore=sum(ext);best=None;bestscore=oldscore
   if not oldscore:continue
   for pitch,roll in candidates:
    cand=flex_foliage_member(copy.deepcopy(g),rho,j,pitch,roll);assert cand.v[lo:lo+18]==g.v[lo:lo+18]
    assert cand.v[:lo]==g.v[:lo] and cand.v[hi:]==g.v[hi:]
    n=35 if rho else 49;th=min(math.dist(cand.v[i],cand.v[i+1])for i in range(lo+18,lo+18+n*14,2))
    oldth=min(math.dist(g.v[i],g.v[i+1])for i in range(lo+18,lo+18+n*14,2))
    if th<.90*oldth:continue
    xy=row['rotation'].apply(np.asarray(cand.v)*row['scale'])+row['location'];b=member_block(cand,xy,lo,hi)
    ex=[contact(b,q['block'])for q in others]
    if any(x>y for x,y in zip(ex,ext)):continue
    if sum(ex)>=bestscore:continue
    it=[contact(b,q)if k!=j else 0 for k,q in enumerate(blocks)]
    if any(x>y for x,y in zip(it,intra)):continue
    bestscore=sum(ex);best=(cand,b,pitch,roll,sum(it),sum(intra),th)
   if best:
    g,blocks[j],pitch,roll,it,oldit,th=best;selected[sid].append([j,pitch,roll,oldscore,bestscore,oldit,it,th])
    print(slug,sid,'member',j,oldscore,'->',bestscore,flush=True)
  if selected[sid]:
   row['g']=g;xyz=row['rotation'].apply(np.asarray(g.v)*row['scale'])+row['location'];row['block']=tri_block(g,xyz,rho)
  else:del selected[sid]
 pairs=pair_rows()
 print(slug,len(active),'pairs',len(pairs),'crossings',sum(q[-1]for q in pairs),flush=True)
 return {'species':slug,'actual_active_sites':len(active),'active_kind_counts':{k:sum(q['kind']==k for q in active)for k in ('upper','pioneer','foliage')},'baseline_contact_pairs':baseline,'contact_pairs':pairs,'selected_juvenile_foliage_members':selected}
r={'source_only':True,'frame':F,'strict_noncoplanar_crossings':True,'native_or_full_lifecycle_acceptance':False,'rows':[arrange(slug)for slug in ('camellia-japonica','rhododendron-arboreum')]}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
