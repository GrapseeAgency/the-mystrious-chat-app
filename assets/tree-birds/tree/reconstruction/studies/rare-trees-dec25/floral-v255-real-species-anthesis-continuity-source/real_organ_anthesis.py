"""V255 true same-site gradual floral emergence and intra-flower anthesis.
Exact accepted V245 chronological protective bud, original floral event
calendar, adult full corolla dimensions, fruit source and original leaf/
wood identities unchanged. Remove 42/43%-adult-size instantaneous
corolla birth and differentiate actual same-geometry native petal/bell
opening. Species-aware authored illustrative offsets, not measured field
phenology. No new organ, no native execution or app claim.
"""
import math,random,hashlib,json
from animation_plan import flower_schedule,flower_open_rows,scale_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve

def gradual_corolla_rows(site,rho):
 bud,old,fruit,end=corrected_flower_rows(site,rho);a,p,e,b,q,_=flower_schedule(site,rho)
 assert old[2]==(a,.42) and old[3]==(a+10,.80) and (b,.43) in old and (b+11,.79) in old
 new=[]
 for f,v in old:
  if f==a and v==.42:new.extend(((a,.055 if rho else .065),(a+2,.19),(a+4,.36),(a+7,.62)))
  elif f==b and v==.43:new.extend(((b,.055 if rho else .065),(b+2,.19),(b+4,.36),(b+7,.61)))
  else:new.append((f,v))
 assert end==e and all(x in new for x in old if x not in ((a,.42),(b,.43))) and new==sorted(new)and len({f for f,v in new})==len(new)
 return bud,new,fruit,end

def local_fraction(global_open,onset,finish):
 if global_open<=0:return 0.
 if global_open>=1:return 1.
 assert 0<=onset<finish<=1.
 return max(0.,min(1.,(global_open-onset)/(finish-onset)))

def anthesis_partition(org,cfg,variant,rho,M):
 """Instrument exact original visible floral donor function calls without
 changing any original geometry/RNG. Record true original petal ranges or
 each of the existing nineteen whole bell corolla shell position ranges.
 Noncorolla tissue always retains exact original identity and positions.
 """
 members=[];func='rose_bell'if rho else'petal';old=getattr(org,func)
 def capture(g,*args,**kw):
  lo=len(g.v);old(g,*args,**kw);hi=len(g.v);p=[i for i in range(lo,hi)if i in g.folded_v];assert p and len(set(p))==len(p)
  if rho:
   origin=tuple(args[0]);direction=tuple(args[1]);assert len(origin)==len(direction)==3
   angle=math.atan2(direction[1],direction[0]);polar=math.acos(max(-1.,min(1.,direction[2])))
  else:
   origin=tuple(args[0]);angle=float(args[1]);polar=None
  members.append(dict(member=len(members),original_vertex_start=lo,original_vertex_end=hi,original_petals=p,source_actual_local_origin_m=origin,source_original_angle_rad=angle,source_original_polar_angle_rad=polar))
 setattr(org,func,capture)
 try:g=org.rho_truss(cfg,variant,M)if rho else org.cam_flower(cfg,variant,M)
 finally:setattr(org,func,old)
 assert len(members)==(19 if rho else 6+variant%2)
 seen=set();attrs=[(-1,0.,1.)for _ in g.v];rng=random.Random(cfg['seed']+variant*931+2127)
 for i,m in enumerate(members):
  if rho:
   # Original physical terminal truss has one center, six inner and twelve
   # outer bells. Use modest local opening offsets; actual group-level
   # growth and site-season peak remain. This does not assert a universal
   # species flowering order across every inflorescence.
   polar=m['source_original_polar_angle_rad'];d=(.0 if i==0 else .03 if i<=6 else .085)+rng.uniform(0.,.048 if i<=6 else .105)
   finish=min(1.,.91+.38*d+rng.uniform(.015,.05));finish=max(d+.65,finish)
  else:
   # Some outer/inner overlapping petals release slightly later. Camellia
   # is one large corolla, never represented as independent mini flowers.
   d=rng.uniform(0.,.035)+(.023 if i%2 else 0.);finish=min(1.,.982+.30*d+rng.uniform(0.,.012))
  assert 0<=d<finish<=1.;m['source_illustrative_member_onset']=d;m['source_illustrative_member_finish']=finish
  for j in m['original_petals']:
   assert j not in seen;seen.add(j);attrs[j]=(i,d,finish)
 assert seen==set(g.folded_v) and len(attrs)==len(g.v)
 return g,members,attrs

def donor_source_digest(g):
 # Pure source metrical double-precision donor hash. Actual native float32
 # must separately compare vertices and stored closed attributes; this is
 # not a hash of the binary Blender mesh itself.
 return hashlib.sha256(json.dumps([g.v,g.f,g.mi,sorted(g.folded_v.items())],separators=(',',':')).encode()).hexdigest()

def member_plan(g,members,attrs):
 # Member ranges are enough for future native float32 attributes: every
 # true corolla point belongs to exactly one actual original member.
 return dict(source_exact_original_donor_geometry_digest=donor_source_digest(g),source_original_total_vertices=len(g.v),source_original_total_faces=len(g.f),source_original_folded_petal_points=len(g.folded_v),source_original_actual_differing_folded_points=sum(math.dist(g.v[i],q)>1e-6 for i,q in g.folded_v.items()),source_original_member_count=len(members),source_original_member_ranges=[{k:x for k,x in m.items()if k!='original_petals'}|dict(source_petal_vertex_ranges=_ranges(m['original_petals']))for m in members],source_noncorolla_points_exact_count=len(g.v)-len(g.folded_v),source_original_per_vertex_anthesis_sha256=hashlib.sha256(json.dumps(attrs,separators=(',',':')).encode()).hexdigest())
def _ranges(ids):
 rows=[]
 for i in sorted(ids):
  if rows and rows[-1][1]==i:rows[-1][1]=i+1
  else:rows.append([i,i+1])
 return rows
