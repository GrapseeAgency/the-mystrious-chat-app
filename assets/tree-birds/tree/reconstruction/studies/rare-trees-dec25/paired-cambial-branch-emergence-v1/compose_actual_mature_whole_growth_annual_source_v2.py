"""Source-only native-ready attached-canopy point data over ten actual adult mother ages and original annual phases. Preserve every prior source hold. One stable organ ID per point. No flight placement/collision/visual certification."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,msg):
 if not x:raise RuntimeError(msg)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def dig(a,t='<f4'):return hashlib.sha256(np.ascontiguousarray(a,dtype=t).tobytes()).hexdigest()
def s3(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def s5(x):t=np.clip(x,0,1);return t*t*t*(t*(6*t-15)+10)
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('ginkgo','sweetgum'));p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;sp=a.species;need(not a.out.exists(),'fresh whole growth source output')
 if sp=='ginkgo':
  Q=G;title='Ginkgo';g=W/'ginkgo-dec28-v3-cache-cold';stock=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';base='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';hh=['32df639b66358b9dc151a58c8e571a954e9e33f43c36e9d9350e01848fdd399b','7300509843da28a7e6463768fb27a37f7c7d72c29c270417c3305f016e9ff575','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907','0e98b538ac0df814a5b276f0771822aad1413ddba99587ebdf7afd55a78a6efc','18a9935512d35e0c3266c6d011f0351dc2ed243c7143eb4565014b288527c05f','c61bcce571fb0341262733dbe1a7ff1e44b095bc028d94d5be874cd475b00079'];early=range(8,12)
 else:
  Q=D;title='Sweetgum';g=W/'sweetgum-dec28-cold-source'/'geometry';stock=D.parent/'american-sweetgum-v4-cambial-crown';base='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';hh=['d72fa9f4fea7a8e47a127ff5d731119afea9bc5bd09ea8766c20ac26c65e8437','c9ed1fda16aace70015aecfa6fdf23f6a81df85c5d96132d6cb547b45c613b1c','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c','7b49abb5235d254ace327d323cf9c7849846886c78849a315a7d18fce397d763','d086c82ea24fb9f3a1f0fb31e5ff0511ded0d44823f2bcbbadbdc071d572c4e6','5a8e70ba5a3564f13e20b4bb0e8f3792f88605ef30c023bfadee40d3c64fc8a2'];early=range(8,15)
 names=['Mature-Canopy-Source','Mature-Canopy-Season-Binding-Source','Mature-Source-Transport-Candidate','Mature-Root-Grade-Source','Mature-Trunk-Bark-Relief-Patch-Source','Mature-Original-Yard-Meadow-Compact-Receipt']
 canopy,annual,tr,root,bark,meadow=[pin(Q/f'{title}-Dec28-Actual-{n}.json',h)for n,h in zip(names,hh)]
 j=pin(g/'Reconstructed-Cambial-Source-Cache.json',base)
 def read(n,t=None):x=g/n;need(sha(x)==j['members'][n]['sha256'],'exact source member');return np.fromfile(x,t) if t else json.loads(x.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(stock/n)==j['original_stock_source_sha256'][n],'exact stock donor/clock')
 sys.path.insert(0,str(stock));from botanical_presets import SPEC;from botanical_geometry import lamina;c=SPEC[sp]
 L,R=read('Original-Organ-Rows.json');md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');axes=md['axes'];original=len(L)
 added=canopy['actual_new_and_preserved_direct_source_actor_rows'];L=L+[x['actual_source_actor']for x in added]
 ids=np.asarray([r['index']for r in L],np.int32);br=np.asarray([r['branch']for r in L],np.int32);host=np.asarray([r['host']for r in L],np.int32);birth=np.asarray([r['age']for r in L]);phase=np.asarray([r['phase']for r in L]);scale=np.asarray([r['scale']for r in L]);var=np.asarray([r['variant']for r in L],np.int32);spur=np.asarray([r['spur']for r in L],np.int32);order=np.asarray([axes[i]['order']for i in br],np.int32);DUR=.059*.58/5*2.5;dur=np.where(np.isin(br,list(early)),DUR,.071);dur[original:]=DUR
 need(len(ids)==len(np.unique(ids)) and len(added)==50 and not root['actual_new_root_grade_holds'],'unique source IDs and exact source grade')
 # Exact original Euler angles; 50 direct sites retain their separately proven stable source rest matrix.
 rx,ry,rz=np.array([[r['tilt'],r['roll'],r['spin']]for r in L]).T;cx,sx=np.cos(rx),np.sin(rx);cy,sy=np.cos(ry),np.sin(ry);cz,sz=np.cos(rz),np.sin(rz)
 M=np.stack((cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx,sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx,-sy,cy*sx,cy*cx),axis=1).reshape(-1,3,3);M[original:]=[x['actual_source_rest_matrix']for x in added]
 if sp=='sweetgum':
  dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9');donors={r['source_variant']:np.asarray(pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/r['actual_output_file'],r['actual_output_sha256'])['vertices'],float)for r in dm['actual_all8_original_source_donors']if not r['nursery']}
 else:donors={i:np.asarray(lamina('ginkgo',i)[0],float)for i in range(4)}
 for x in added:
  need(dig(donors[x['actual_source_actor']['variant']],'<f8')==x['actual_actual_donor_sha256'],'actual distinct stable source donor body')
 # All source host branch rings, not arbitrary world-space nearest points. Shared/collar/caps unable to resolve on own axis remain explicitly unclassified.
 ring_table=np.full(len(ids),-1,np.int32);ringrows=[]
 for axis in axes:
  aid=axis['id'];q=dense[md['offset'][aid]:md['offset'][aid]+axis['rings']*axis['sides']].reshape(axis['rings'],axis['sides']);ringrows.append(q)
 sortedidx=np.argsort(br,kind='stable');cut=np.searchsorted(br[sortedidx],np.arange(len(axes)+1));idx=[]
 for aid,q in enumerate(ringrows):
  ii=sortedidx[cut[aid]:cut[aid+1]]
  if not len(ii):continue
  seen={int(v):i for i,row in enumerate(q)for v in row if v>=0}
  for k in ii:ring_table[k]=seen.get(int(host[k]),-1)
  idx.append((aid,ii[ring_table[ii]>=0]))
 # Actual original immutable per-organ data: reusable point-instancer input, no generated flight coordinates.
 a.out.mkdir();static={'ids':ids,'branch':br,'order':order,'host':host,'source_ring':ring_table,'variant':var,'spur':spur}
 for n,v in [('birth',birth),('phase',phase),('scale',scale),('duration',dur),('rest',M)]:static[n]=v
 files={}
 def write(n,q,t):
  path=a.out/n;np.asarray(q,dtype=t).tofile(path);files[n]={'bytes':path.stat().st_size,'sha256':sha(path),'dtype':t,'shape':list(q.shape)}
 for n,v in static.items():write(n+('.i32le'if v.dtype.kind=='i'else'.f64le'),v,'<i4'if v.dtype.kind=='i'else'<f8')
 bud=c['flush']+phase*c['flush_spread'];drop=c['fall_base']+phase*c['fall_spread'];dt=c['fall_time']*(.76+.24*phase);land=drop+dt
 offset=annual['actual_original_species_gold_or_multicolor_variant_offset'];aut=c['autumn_start']+offset*var;finish=aut+c['colour_span'];need(np.all(finish<drop)and np.all(land<1),'actual source phenology chronology')
 # No substitute litter or floating source fan. Physical release size held separate.
 for n,v in [('bud',bud),('autumn',aut),('colour_finish',finish),('release',drop),('landing',land)]:write(n+'.f64le',v,'<f8')
 reports=[]
 for stage,rt,cr in zip([r for r in tr['actual_older_mother_rows'] if r['age']>.46],root['actual_source_mother_age_rows'],canopy['actual_mature_source_stage_roster'],strict=True):
  age=stage['age'];need(age==rt['age']==cr['age'],'actual same mother age source')
  key=W/f'{sp}-dec28-mature-material-candidate'/f'{title}-Dec28-Actual-Adult-Source-Transport-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));need(sha(key)==stage['actual_corrected_candidate_key_sha256']==rt['actual_geometry_key_sha256'],'actual same adult root/crown source key');V=np.fromfile(key,'<f4').reshape(-1,3);pos=V[host];physical=scale*s3((age-birth)/dur)*s3((pos[:,2].astype(float)-.055)/.120);physical=np.where(spur==-1,0.,physical);summer=physical*s3((.5-bud)/.068);ok=summer>.018
  need(dig(ids[:original][ok[:original]],'<i4')==cr['actual_original_source_active_id_sha256']and dig(summer[:original][ok[:original]],'<f8')==cr['actual_original_source_material_host_age_weight_sha256']and dig(pos[:original][ok[:original]],'<f4')==cr['actual_original_source_host_position_sha256']and int(ok.sum())==cr['actual_total_source_visible_count'],'all original and added exact summer source roster/positions/weights')
  # Radial source orientation is a diagnostic only: actual leaf-rest axis relative to its own ring, no collision claim.
  radial=np.full(len(ids),np.nan);radius=np.full(len(ids),np.nan)
  for aid,ii in idx:
   ii=ii[ok[ii]]
   if not len(ii):continue
   q=ringrows[aid];valid=q>=0;P=V[np.maximum(q,0)].astype(float);center=(P*valid[...,None]).sum(1)/np.maximum(1,valid.sum(1))[:,None];r=pos[ii].astype(float)-center[ring_table[ii]];norm=np.linalg.norm(r,axis=1);good=norm>1e-7;ii=ii[good];r=r[good];norm=norm[good];radial[ii]=np.sum(r/norm[:,None]*M[ii,:,1],axis=1);radius[ii]=norm
  # Native consumer can instance exactly these source matrices and source positions. No full canopy expansion is performed.
  stem_max=float(V[:,2].max());height=np.clip(np.floor(pos[:,2]/max(stem_max,1e-8)*10).astype(int),0,9)
  bins=[]
  for h in range(10):
   ix=ok&(height==h);valid=ix&np.isfinite(radial);bins.append({'height_fraction':[h/10,(h+1)/10],'leaf_count':int(ix.sum()),'unique_supporting_axes':len(np.unique(br[ix])),'source_radial_resolved':int(valid.sum()),'original_rest_inward_count':int((valid&(radial<0)).sum()),'real_host_radial_reach_m':float(np.linalg.norm(pos[ix,:2],axis=1).max())if ix.any()else 0.})
  y=ok&np.isfinite(radial);orders={int(o):{'leaf_count':int((ok&(order==o)).sum()),'support_axis_count':len(np.unique(br[ok&(order==o)])),'rest_inward_count':int((y&(order==o)&(radial<0)).sum())}for o in np.unique(order[ok])}
  agefile=f'{age:.3f}'.replace('.','p')
  write(agefile+'-source-hosts.f32le',pos,'<f4');write(agefile+'-physical-size.f64le',physical,'<f8')
  phases=[]
  for t in (.0,.205,.23,.30,.5,.638,.71,.74,.79,.83,.87,.94,.99):
   attach=t<drop;size=physical*s3((t-bud)/.068);release=~attach;size=np.where(release,physical,size);visible=size>.018;flight=release&(t<land);landed=t>=land
   phases.append({'season':t,'attached_visible_count':int((visible&attach).sum()),'unplaced_flight_count':int((visible&flight).sum()),'unplaced_litter_count':int((visible&landed).sum()),'actual_source_size_sha256':dig(size,'<f8'),'actual_attached_source_identity_sha256':dig(ids[visible&attach],'<i4'),'actual_attached_source_world_seat_sha256':dig(pos[visible&attach],'<f4'),'actual_source_autumn_progress_sha256':dig(s5((t-aut)/(finish-aut)),'<f8')})
  if age==1:
   for x in phases:
    old=next(q for q in annual['actual_season_source_rows']if q['season']==x['season']);need([x['attached_visible_count'],x['unplaced_flight_count'],x['unplaced_litter_count']]==[old['actual_attached_visible'],old['actual_flying_visible'],old['actual_landed_visible']],'actual original mature annual counts exactly retained')
  reports.append({'age':age,'actual_geometry_sha256':sha(key),'actual_original_root_grade_sha256':hh[3],'actual_source_wood_height_m':stem_max,'actual_visible_canopy_support_count':len(np.unique(br[ok])),'actual_visible_count':int(ok.sum()),'actual_radial_source_resolved_count':int(y.sum()),'actual_rest_inward_count':int((y&(radial<0)).sum()),'actual_source_host_unresolved_count':int((ok&~np.isfinite(radial)).sum()),'actual_source_height_bins':bins,'actual_source_order_groups':orders,'actual_local_annual_source_phases':phases})
 res={'schema':'anuxeve.rare_trees.dec28.actual_whole_mature_growth_annual_point_source','species':sp,'actual_source_input_pins':dict(zip(names,hh)),'actual_original_cache_sha256':base,'actual_stable_source_point_count':len(ids),'actual_real_source_donor_sha256':{i:dig(v,'<f8')for i,v in donors.items()},'actual_new_direct_source_count':50,'actual_source_member_files':files,'actual_whole_mother_rows':reports,'scope':'Source-ready actual original plus 50 known native point-instancer IDs with unchanged annual source clocks and donor/rest/host, exact all ten later material mothers and root-grade source. True source host branch-ring radial orientation diagnostic, not physical contact proof. Flight/litter remain unplaced; no inferred path, wind, continuous pose, native or artistic claim.'}
 (a.out/'manifest.json').open('x').write(json.dumps(res,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),[(r['age'],r['actual_visible_count'],r['actual_rest_inward_count'])for r in reports],flush=True)
if __name__=='__main__':main()
