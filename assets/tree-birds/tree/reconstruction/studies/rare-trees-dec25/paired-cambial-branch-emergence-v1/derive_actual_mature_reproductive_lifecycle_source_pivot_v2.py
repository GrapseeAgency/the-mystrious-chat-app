"""Actual mature reproductive organ source binding, original source geometry (pure source methods only). Same Sweetgum female→45-follicle mature fruit lineage with continuous donor geometry, no two same-seat current bodies. Autumn Gold male Ginkgo only actual original pollen strobili. Original prior-year persistence overlap explicitly held rather than duplicate. No native or physical contact."""
import argparse,ast,copy,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact original source '+p.name);return json.loads(p.read_bytes())
def dig(v,t):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def smooth(x):t=float(np.clip(x,0,1));return t*t*(3-2*t)
def srgb(v):a=np.asarray(v,float)/255.;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def pure_geom(source,sp):
 # Exact pinned original source only. Select geometry methods and exact
 # geometry branch, dropping explicit material/native operations from AST.
 # No native library, mesh creation or unverified code executed.
 t=ast.parse(source.read_text());klass=next(n for n in t.body if isinstance(n,ast.ClassDef)and n.name=='Geom');klass=copy.deepcopy(klass);klass.body=[n for n in klass.body if isinstance(n,ast.FunctionDef)and n.name in ('__init__','tube','oval')];need(len(klass.body)==3,'actual original pure geometry methods')
 fun=next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='donor_repro');geo=next(n for n in fun.body if isinstance(n,ast.If)and ast.unparse(n.test)=="k == 'capsule'" and any(isinstance(x,ast.Assign)and any(isinstance(z,ast.Name)and z.id=='anchor'for z in x.targets)for x in n.body));geo=copy.deepcopy(geo)
 if sp=='sweetgum':
  anchoridx=next(i for i,n in enumerate(geo.body)if isinstance(n,ast.Assign)and any(isinstance(z,ast.Name)and z.id=='anchor'for z in n.targets));need(anchoridx==2,'actual original material-only statements before capsule geometry');geo.body=geo.body[anchoridx:]
 # End AST calls only actual source geometry helpers and math. Whitelist
 # exact function/class names; no files, imports, native, exec or network.
 for n in ast.walk(geo):
  if isinstance(n,ast.Call):
   name=n.func.id if isinstance(n.func,ast.Name)else (n.func.attr if isinstance(n.func,ast.Attribute) else None);need(name in ('range','sqrt','sin','cos','add','mul','norm','cross','abs','RuntimeError','tube','oval'),'actual original pure source geometry call '+str(name))
 f=ast.FunctionDef(name='donor',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg='k'),ast.arg(arg='kind')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[ast.Assign(targets=[ast.Name(id='d',ctx=ast.Store())],value=ast.Call(func=ast.Name(id='Geom',ctx=ast.Load()),args=[],keywords=[])),geo,ast.Return(value=ast.Name(id='d',ctx=ast.Load()))],decorator_list=[]);tree=ast.fix_missing_locations(ast.Module(body=[klass,f],type_ignores=[]));from botanical_geometry import add,mul,norm,cross
 env={'__builtins__':{'range':range,'zip':zip,'len':len,'abs':abs,'tuple':tuple,'RuntimeError':RuntimeError,'__build_class__':__build_class__},'__name__':'pure_original_source_geometry','sin':math.sin,'cos':math.cos,'sqrt':math.sqrt,'pi':math.pi,'tau':math.tau,'add':add,'mul':mul,'norm':norm,'cross':cross};exec(compile(tree,'<exact-original-geometry-only>','exec'),env,env)
 # Record original authored component boundaries, keeping original methods exact.
 cls=env['Geom'];tube=cls.tube;oval=cls.oval
 def t0(self,*args):
  a=len(self.v);tube(self,*args);self.record=getattr(self,'record',[])+[('tube',a,len(self.v))]
 def o0(self,*args):
  a=len(self.v);oval(self,*args);self.record=getattr(self,'record',[])+[('oval',a,len(self.v))]
 cls.tube=t0;cls.oval=o0
 return env['donor']

def female_shape(adult,records,p):
 # Source original mature 45 follicle structures and actual female head
 # original 11.2mm diameter / 39mm center, mature radius13.5mm/58mm center.
 # New biologically motivated lineage candidate uses one topology, same
 # follicle directions, stable attachment, no donor crossfade/duplicate.
 need(len(records)==228 and records[0][0]==records[1][0]=='tube'and records[2][0]=='oval','actual source mature capsule component count and stalk')
 g=smooth((p-.296)/(.61-.296));center=np.array((0.,0.,-(.039+.019*g)));adult_center=np.array((0.,0.,-.058));rb=.0056+(.0135-.0056)*g;out=adult.copy();
 # Maintain actual stalk seat at zero, scale its existing longitudinal
 # positions with observed source female→mature stalk center dimensions.
 end=records[1][2];out[:end,2]*=abs(center[2])/.058;out[:end,:2]*=.72+.28*g
 s,e=records[2][1:];out[s:e]=center+(adult[s:e]-adult_center)*(rb/.0135)
 for idx in range(45):
  group=records[3+idx*5:3+idx*5+5];need([x[0]for x in group]==['tube','tube','tube','tube','oval'],'actual source pair of horns and one capsule body');lo=group[0][1];hi=group[-1][2];v=adult[lo:hi]-adult_center;z=1-2*(idx+.5)/45;x=math.sqrt(1-z*z);ang=idx*2.399963;axis=np.array((x*math.cos(ang),x*math.sin(ang),z));vax=v@axis;tan=v-vax[:,None]*axis;early_axis=(vax-.0123)*(.0031/(.0185-.0123))+.005;current_axis=(1-g)*early_axis+g*vax;current_tan=tan*(.32+.68*g);out[lo:hi]=center+current_axis[:,None]*axis+current_tan
 if g==1.:out=adult.copy() # exact original authored mature geometry
 return out,g,rb

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('ginkgo','sweetgum'));p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual reproductive source');sp=a.species;W=a.workspace
 if sp=='ginkgo':base='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';g=W/'ginkgo-dec28-v3-cache-cold';S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';tr=pin(G/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907');key=W/'ginkgo-dec28-mature-material-candidate'/'Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-1p000.f32le';prior=pin(G/'Ginkgo-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json','7300509843da28a7e6463768fb27a37f7c7d72c29c270417c3305f016e9ff575')
 else:base='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';g=W/'sweetgum-dec28-cold-source'/'geometry';S=D.parent/'american-sweetgum-v4-cambial-crown';tr=pin(D/'Sweetgum-Dec28-Actual-Mature-Source-Transport-Candidate.json','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c');key=W/'sweetgum-dec28-mature-material-candidate'/'Sweetgum-Dec28-Actual-Adult-Source-Transport-Age-1p000.f32le';prior=pin(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json','c9ed1fda16aace70015aecfa6fdf23f6a81df85c5d96132d6cb547b45c613b1c')
 j=pin(g/'Reconstructed-Cambial-Source-Cache.json',base);need(sha(key)==tr['actual_older_mother_rows'][-1]['actual_corrected_candidate_key_sha256'],'actual corrected mature geometry')
 for n in ('botanical_geometry.py','botanical_presets.py','author_rare_tree.py'):need(sha(S/n)==j['original_stock_source_sha256'][n],'actual original source dependency')
 p0=g/'Original-Organ-Rows.json';need(sha(p0)==j['members'][p0.name]['sha256'],'actual original organ source IDs');_,R=json.loads(p0.read_bytes());V=np.fromfile(key,'<f4').reshape(-1,3);sys.path.insert(0,str(S));fn=pure_geom(S/'author_rare_tree.py',sp);ks=('pollen',)if sp=='ginkgo'else('raceme','capsule','pistil');banks={};source_bodies={}
 for k in ks:
  q=fn(k,sp);v=np.asarray(q.v,float);f=q.f;roles=q.m;need(len(f)==len(roles)and len(v)>0,'actual pure original donor source geometry');banks[k]=(v,f,roles,q.record);source_bodies[k]={'actual_original_vertices':len(v),'actual_original_faces':len(f),'actual_original_body_sha256':dig(v,'<f8'),'actual_original_face_sha256':dig(np.asarray([i for t in f for i in t]),'<i4'),'actual_original_role_sha256':dig(roles,'<i4'),'actual_original_component_count':len(q.record),'actual_original_bounds_m':[v.min(0).tolist(),v.max(0).tolist()]}
 ids=np.asarray([r['index']for r in R],np.int32);host=np.asarray([r['host']for r in R],np.int32);birth=np.asarray([r['age']for r in R]);scale=np.asarray([r['scale']for r in R]);phase=np.asarray([r['phase']for r in R]);kind=np.asarray([r['kind']for r in R]);weight=scale*np.asarray([smooth((1-b)/.071)*smooth((float(V[h,2])-.055)/.12)for b,h in zip(birth,host)]);need(len(np.unique(ids))==len(ids),'actual original distinct reproductive source IDs')
 if sp=='ginkgo':need(len(ids)==754 and np.all(kind=='pollen'),'actual Autumn Gold male cultivar only original male pollen organs')
 else:need(len(ids)==396 and np.count_nonzero(kind=='capsule')==np.count_nonzero(kind=='raceme')==198,'actual original Sweetgum male/female site roster')
 stages=[];geometry=[]
 if sp=='sweetgum':adult,f,roles,rec=banks['capsule'];oldv=None
 for t in (0.,.135,.147,.18,.213,.25,.296,.322,.362,.42,.50,.61,.685,.75,.804,.87,.94,1.):
  flower=smooth((t-.147)/(.213-.147))*(1-smooth((t-.296)/(.362-.296)));en=weight*flower
  if sp=='ginkgo':stages.append({'season':t,'actual_male_pollen_organs_visible':int((en>.018).sum()),'actual_male_pollen_source_size_sha256':dig(en,'<f8'),'female_or_fruit_organs':0});continue
  # Current female reproductive unit grows once from early pistillate
  # head into woody capsule. Preserve one actor and current site at all
  # phases. Old prior-season fruits require distinct material history.
  fetus=weight*smooth((t-.147)/(.213-.147));fetus=np.where(kind=='capsule',fetus,0.);male=np.where(kind=='raceme',en,0.);prior_shell=weight*(1-smooth((t-.135)/(.223-.135)));prior_shell=np.where(kind=='capsule',prior_shell,0.);same=(prior_shell>.018)&(fetus>.018)
  vv,progress,rad=female_shape(adult,rec,t);need(np.isfinite(vv).all() and len(vv)==len(adult)and np.max(np.abs(vv[:6].mean(0)))<1e-12 and np.max(np.abs(adult[:6].mean(0)))<1e-12,'actual unchanged proximal ring centroid seat, growing true stalk thickness and explicit mature topology')
  if t>=.61:need(np.array_equal(vv,adult),'actual exact original authored mature fruit body bytes')
  if oldv is not None:need(np.max(np.abs(vv-oldv))<.06,'bounded source continuous geometry sampled')
  oldv=vv
  crops=[[(116,103,63),(102,130,65),(144,154,81)],[(123,87,56),(87,113,49),(139,145,72)],[(172,130,79),(114,138,61),(155,154,78)],[(67,50,35),(72,92,42),(107,108,57)]];col=[]
  for brown,green,yellow in crops:
   # Current-year female/young fruit remains green from source emergence,
   # then exact original authored green/yellow/brown season pigments.
   g=smooth((t-.54)/(.685-.54));dry=smooth((t-.685)/(.804-.685));c0=srgb(green)*(1-g)+srgb(yellow)*g;col.append((c0*(1-dry)+srgb(brown)*dry).tolist())
  geometry.append({'season':t,'actual_same_capsule_source_body_sha256':dig(vv,'<f8'),'actual_source_fruit_head_radius_m':rad,'actual_female_to_mature_growth_fraction':progress,'actual_source_fruit_body_bounds_m':[vv.min(0).tolist(),vv.max(0).tolist()],'actual_source_pigment_linear_by_role':col,'actual_source_topology_same_all_stages':True})
  stages.append({'season':t,'actual_male_raceme_visible_source_rows':int((male>.018).sum()),'actual_current_single_female_or_fruit_rows':int((fetus>.018).sum()),'actual_source_male_size_sha256':dig(male,'<f8'),'actual_current_female_fruit_source_size_sha256':dig(fetus,'<f8'),'actual_prior_distinct_year_shell_rows':int((prior_shell>.018).sum()),'actual_same_host_prior_current_chronology_hold_rows':int(same.sum()),'actual_same_host_overlap_current_prior_ids':ids[same].tolist(),'actual_duplicate_current_same_site_actor_count':0})
 # Actual full source morphological body at all phase boundaries, no hidden topology swap.
 if sp=='sweetgum':
  for t in (.296,.61):
   x,g0,r0=female_shape(adult,rec,t-1e-6);y,g1,r1=female_shape(adult,rec,t+1e-6);need(np.max(np.abs(x-y))<1e-7 and abs(r0-r1)<1e-7,'actual smooth same topology female to mature growth boundary')
 source_actor_rows=[{'source_id':int(i),'source_kind':str(k),'source_host':int(h),'source_birth':float(b),'source_phase':float(p),'actual_mature_source_site_m':V[h].tolist(),'actual_original_source_scale':float(s),'actual_mature_source_biological_enabled_weight':float(w)}for i,k,h,b,p,s,w in zip(ids,kind,host,birth,phase,scale,weight)]
 out={'schema':'anuxeve.rare_trees.dec28.actual_mature_reproductive_lifecycle_source','species':sp,'actual_original_source_reproductive_actor_count':len(ids),'actual_corrected_mature_source_geometry_sha256':sha(key),'actual_original_source_bodies':source_bodies,'actual_original_source_host_position_sha256':dig(V[host],'<f4'),'actual_original_source_actor_rows':source_actor_rows,'actual_reproductive_source_season_rows':stages,'actual_same_female_to_mature_fruit_geometry_rows':geometry,'actual_current_source_female_fruit_topology_same':sp=='sweetgum','actual_prior_current_source_site_overlap_not_instantiated':True,'actual_initial_candidate_hold_preserved':'Earlier source check incorrectly required an individual proximal ring vertex invariant rather than actual stalk center/seat. This distinct candidate requires unchanged exact anatomical proximal ring centroid, allowing true stem radius growth.','scope':'Original pinned pure geometry methods for actual male pollen/raceme and female/fruit donor, actual mature exact material hosts/clock. Sweetgum distinct source same one female-to-45-follicle cluster lineage and continuous source head/stalk/role pigmentation; mature exact original body. Prior-year same-host history overlap explicitly held. No native, physical collision, true chronological release or artistic acceptance.'};a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(ids),[(k,v['actual_original_vertices'])for k,v in source_bodies.items()],flush=True)
if __name__=='__main__':main()
