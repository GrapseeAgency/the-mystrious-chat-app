"""Practical source-only actual leaf placement and literal original organ
generator comparison. Double precision pure Vector implementation is
explicitly not native Blender float32 or native visual validation."""
import argparse,dataclasses,hashlib,importlib.util,json,math,sys,types,bisect,re
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r3a-exact-bark-owner-fix-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Vector:
 def __init__(self,q):self.q=[float(x) for x in q]
 def __iter__(self):return iter(self.q)
 def __len__(self):return 3
 def __getitem__(self,i):return self.q[i]
 def __setitem__(self,i,v):self.q[i]=float(v)
 @property
 def x(self):return self.q[0]
 @property
 def y(self):return self.q[1]
 @property
 def z(self):return self.q[2]
 @x.setter
 def x(self,v):self.q[0]=v
 @y.setter
 def y(self,v):self.q[1]=v
 @z.setter
 def z(self,v):self.q[2]=v
 def __add__(self,v):return Vector(a+b for a,b in zip(self,v))
 def __sub__(self,v):return Vector(a-b for a,b in zip(self,v))
 def __mul__(self,x):return Vector(a*x for a in self)
 __rmul__=__mul__
 def __truediv__(self,x):return Vector(a/x for a in self)
 def __neg__(self):return self*-1
 @property
 def length(self):return math.sqrt(self.dot(self))
 def normalized(self):return self/self.length
 def dot(self,v):return sum(a*b for a,b in zip(self,v))
 def cross(self,v):return Vector((self.y*v.z-self.z*v.y,self.z*v.x-self.x*v.z,self.x*v.y-self.y*v.x))
 def copy(self):return Vector(self)
 def lerp(self,v,t):return self*(1-t)+v*t

def same(a,b):return a.v==b.v and a.f==b.f and a.mi==b.mi and a.folded_v==b.folded_v and a.leaf_count==b.leaf_count
def avg(ps):return tuple(sum(p[k] for p in ps)/len(ps) for k in range(3))
def norm(x):return math.sqrt(sum(v*v for v in x))
def organ_audit(E,P,c,rho):
 # Exact same deterministic double precision arithmetic for prior and new
 # literal source generator. No fake Blender process or native proof.
 mod=types.ModuleType('mathutils');mod.Vector=Vector;sys.modules['mathutils']=mod
 def load(n,path):
  spec=importlib.util.spec_from_file_location(n,path);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);return g
 a=load('prior_organs',P/'organs.py');b=load('fresh_organs',E/'organs.py')
 src=(E/'author.py').read_text();M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',src))}
 rows=[]
 for j in range(8):
  old,L=a.foliage_geo(rho,c,j,M,False);new,L2=b.foliage_geo(rho,c,j,M,False);assert L==L2 and same(old,new)
  r0,_=a.foliage_geo(rho,c,j,M,True);r1,_=b.foliage_geo(rho,c,j,M,True);assert same(r0,r1) and r1.fixed_renewal and len(r1.leaf_pivots)==3
  allids=set();prior_gap=[]
  for l,h,base in r1.leaf_pivots:
   assert math.dist(avg(r1.v[l:l+6]),base)<1e-10 and 0<base[2]<L
   idx=set(range(l,h));assert not idx&allids;allids.update(idx)
   prior_gap.append(math.dist(base,tuple(.20*x for x in base)))
  assert allids==set(range(len(r1.v)))
  f0=a.rho_truss(c,j,M) if rho else a.cam_flower(c,j,M);f1=b.local_anthesis_donor(c,j,rho,M);assert same(f0,f1)
  members={f1.anthesis_fields[i] for i in f1.folded_v}
  assert len(members)==(19 if rho else 6+j%2)
  assert all(f1.anthesis_fields[i]==(0.,1.) for i in range(len(f1.v)) if i not in f1.folded_v)
  leaf=b.upper_individual_leaf_geo(rho,c,j,M);assert leaf.leaf_count==1 and len(leaf.leaf_pivots)==1 and math.dist(avg(leaf.v[:6]),(0.,0.,0.))<1e-10
  petiole_tip=avg(leaf.v[12:18]);lp=norm(petiole_tip)
  rows.append(dict(variant=j,original_full_mature_wood_and_foliage_source_exact=True,original_renewal_vertices_exact=True,real_three_fixed_petiole_bases=[q[2] for q in r1.leaf_pivots],old_whole_donor_at_twenty_percent_renewal_seat_max_drift_m=max(prior_gap),new_fixed_owner_drift_m=0.,original_full_open_corolla_and_fold_and_calyx_source_exact=True,local_real_anthesis_members=len(members),upper_true_single_leaf_vertices=len(leaf.v),upper_native_input_petiole_length_m=lp,upper_true_single_leaf_length_extent_m=max(norm(v) for v in leaf.v),upper_true_single_leaf_faces=len(leaf.f)))
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--previous-engine',type=Path,required=True);p.add_argument('--species',choices=['rhododendron-arboreum','camellia-japonica'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 E=a.engine.resolve();P=a.previous_engine.resolve();ref=json.loads((D/'prepared-source-hashes.json').read_text());prev=json.loads((PRE/'prepared-source-hashes.json').read_text())
 assert not a.output.exists() and all(sha(E/n)==h for n,h in ref['prepared_source_sha256'].items()) and all(sha(P/n)==h for n,h in prev['prepared_source_sha256'].items());sys.path.insert(0,str(E))
 import plant_graph as pg
 import numpy as np
 from native_anatomy import shape_frames
 from vascular_skin_final import Skin
 from animation_plan import upper_individual_leaf_rows,foliage_rows,pioneer_rows,scale_rows,flower_rows
 spec=importlib.util.spec_from_file_location('old_graph_r3a',P/'plant_graph.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 c,axes,sites=pg.graph(a.species);oc,oa,os=old.graph(a.species)
 assert c==oc and [dataclasses.asdict(x)for x in axes]==[dataclasses.asdict(x)for x in oa] and sites[:len(os)]==os and len(sites)==len(os)+26
 skin=Skin(c,axes,a.species);oldskin=Skin(oc,oa,a.species);assert skin.proof==oldskin.proof and skin.descriptors==oldskin.descriptors and skin.faces==oldskin.faces
 frames=shape_frames();tracks={i:dict(rows) for i,rows in pg.source_mounted_tracks(skin,axes,sites,a.species,frames).items()}
 prior_tracks={i:dict(rows) for i,rows in old.source_mounted_tracks(oldskin,oa,os,a.species,frames).items()}
 assert set(prior_tracks)<set(tracks) and all(tracks[i]==r for i,r in prior_tracks.items())
 def weight(s,f,new):
  r=upper_individual_leaf_rows(s) if new and s.get('individual_upper') else pioneer_rows(s) if s.get('interim') else foliage_rows(s)
  return float(np.interp(f,*zip(*scale_rows(r))))
 pts=[]
 for f in (85,115,140,180):
  H=pg.ArcPath(axes[0].points).at(pg.length_fraction(axes[0],f))[0][2]
  def census(sites,tr,new):
   q=[]
   for i,s in enumerate(sites):
    if weight(s,f,new)<.08:continue
    p=s['point'];off=tr.get(i,{}).get(f,(0,0,0));q.append((p[2]+off[2],i,s.get('individual_upper',False),weight(s,f,new)))
   return dict(regular_visible_sites=len(q),highest_visible_regular_seat_m=max(x[0] for x in q),top_quarter_visible_sites=sum(x[0]>H*.75 for x in q),top_third_visible_sites=sum(x[0]>H*.67 for x in q),new_individual_visible_sites=sum(x[2] for x in q))
  o=census(os,prior_tracks,False);n=census(sites,tracks,True);pts.append(dict(frame=f,leader_center_height_m=H,old=o,new=n))
  print(a.species,f,H,o,n,flush=True)
 f115=next(q for q in pts if q['frame']==115)
 assert f115['old']['top_quarter_visible_sites']==0 and f115['new']['top_quarter_visible_sites']>=3 and f115['leader_center_height_m']-f115['new']['highest_visible_regular_seat_m']<.145
 # Real raw source ring chord at actual mounted stations. Independently
 # compute ray/polygon section intersection in axis-normal plane, not just
 # the largest directional projection used by author offset.
 desc=skin.descriptors;hosts={s['axis']for s in sites[len(os):]};rootids={x.id for x in axes if x.kind=='root'}
 skin.plans={i:p for i,p in skin.plans.items() if i in hosts|rootids|{0}}
 skin.descriptors=[t for t in desc if t[0] in hosts]
 ring={}
 for j,(i,k,az) in enumerate(skin.descriptors):ring.setdefault((i,k),[]).append((az,j))
 complete={key:[j for az,j in sorted(val)] for key,val in ring.items() if len(val)==skin.plans[key[0]]['n']}
 holds=[];witnesses=0;lo=1e3;hi=0.;petiole_exits=0
 for f in frames:
  coords=skin.positions(f)
  for i,s in enumerate(sites[len(os):],start=len(os)):
   wt=weight(s,f,True)
   if wt<.08:continue
   axis=s['axis'];u=s['station'];us=skin.plans[axis]['us'];lr=[k for aa,k in complete if aa==axis and us[k]<=u];ur=[k for aa,k in complete if aa==axis and us[k]>=u]
   assert lr and ur
   l=max(lr);h=min(ur);t=(u-us[l])/(us[h]-us[l]) if h!=l else 0.
   poly=[pg.lerp(coords[j],coords[k],t) for j,k in zip(complete[(axis,l)],complete[(axis,h)])];cc=avg(poly)
   r=pg.individual_leaf_radial(s);y=pg.unit(pg.cross(pg.unit(s['tangent']),r))
   section=[(pg.dot(pg.sub(v,cc),r),pg.dot(pg.sub(v,cc),y))for v in poly]
   hits=[]
   for x,z in zip(section,section[1:]+section[:1]):
    if (x[1]<=0<=z[1] or z[1]<=0<=x[1]) and abs(z[1]-x[1])>1e-12:
     w=-x[1]/(z[1]-x[1]);l0=x[0]+(z[0]-x[0])*w
     if l0>0:hits.append(l0)
   if not hits:holds.append(dict(site=i,frame=f,kind='missing section ray'));continue
   boundary=min(hits);mounted=pg.add(s['point'],tracks[i][f]);depth=boundary-pg.dot(pg.sub(mounted,cc),r);witnesses+=1;lo=min(lo,depth);hi=max(hi,depth)
   if not (-.0002<=depth<=.003):holds.append(dict(site=i,frame=f,actual_source_petiole_inset_m=depth,source_ray_boundary_m=boundary))
 assert witnesses>200
 organs=organ_audit(E,P,c,a.species.startswith('rho'))
 # Staggered gradual floral source emergence actual first size anchor.
 flower=next(x for x in sites if x['flower']);_,r0,_,_=flower_rows(flower,a.species.startswith('rho'))
 assert r0[2][1]<.07
 result=dict(scope='Actual graph/source ring/native-input literal organ comparison, no native author or visual approval.',species=a.species,source_manifest_sha256=sha(D/'prepared-source-hashes.json'),
  original_old_root_branch_geometry_and_old_site_source_exact=True,old_owner_tracks_exact=True,real_individual_upper_leaf_sites=26,
  original_new_source_silhouette_witness=pts,actual_new_individual_leaf_source_ring_ray_samples=witnesses,actual_minimum_petiole_inset_m=lo,actual_maximum_petiole_inset_m=hi,actual_source_radial_leaf_holds=holds,
  actual_original_full_donor_geometry_and_anthesis_source_witnesses=organs,native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED BIOLOGICAL SOURCE',sha(a.output),a.output.stat().st_size,'holds',len(holds),flush=True)
if __name__=='__main__':main()
