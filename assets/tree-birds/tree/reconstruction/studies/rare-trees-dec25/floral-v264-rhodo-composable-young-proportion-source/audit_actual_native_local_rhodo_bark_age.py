"""Actual accepted Rhodo V24731 raw editable source bark age fields,
species-specific earlier age optical weakness. Pure source only: read
actual native stored per-vertex chronological reach/root masks and real
native original bark-age FCurve (two material donors share exact clock).
Prove original illustrative local juvenile bark candidate gives aged
basal living tissue more subtle physical relief than new young tissue
while actual roots and f365+ original source output remain exact.
No bpy, binary transfer, native execution or optical acceptance claim."""
import hashlib,math,json,struct,statistics,sys,os,resource
from pathlib import Path
from audit_actual_legacy_action_roster import CambialKeys,P,PIN,PY,need,sha,pointer,integer,name,dna
from audit_fast_actual_action_semantics import curve_rows
from fast_exact_fcurve_clock_v264 import evaluator,old_age
from exact_fcurve_reparameterization import old_segments
from native_true_rhododendron_young_bark import age_local_fields
D=Path(__file__).resolve().parent
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 need(len(os.sched_getaffinity(0))==1 and sha(Path(sys.executable))==PY and sha(P)==PIN and 'bpy' not in sys.modules,'exact isolated official pure source/accepted native input needed')
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(100,100));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 import read_current_v2441_cambial_keys as r
 slug='rhododendron-arboreum';r.SPECS[slug]=('native-v24731-living-cambium-owner-clean',P.name,PIN,P.stat().st_size);raw=CambialKeys(slug);need(raw.vertex_count==34265 and len(raw.coords)==56,'actual exact old cambial native body count differs');n=raw.vertex_count;bodies=[]
 raw.walk(lambda c,n,p,t,k:t==raw.defs['Mesh'][0],lambda c,n,p,t,k,b:bodies.append(b)if name(b,40,66)=='MEWelded cambial tissue | root to scaffold'else None);need(len(bodies)==1,'exact old native connected cambial material mesh not unique');mesh=bodies[0];dp=pointer(mesh,264);layers=[]
 raw.walk(lambda c,n,p,t,k:p==dp,lambda c,n,p,t,k,b:layers.append(b));need(len(layers)==1 and len(layers[0])==integer(mesh,264+220)*120,'actual raw native source point attribute table changed');l=layers[0];wanted={'source_axis_id','V243 actual cambial source reach frame','V243 actual nonroot living stem mask'};pp={name(l,i+32,68):pointer(l,i+104)for i in range(0,len(l),120)if name(l,i+32,68) in wanted};need(set(pp)==wanted and all(pp.values()),'actual original local chronological tissue/root point attributes missing');data={}
 raw.walk(lambda c,n,p,t,k:p in pp.values(),lambda c,n,p,t,k,b:data.update({p:b}));need(set(data)==set(pp.values())and all(len(b)==n*4 for b in data.values()),'actual original per-vertex attribute byte arrays changed')
 axes=struct.unpack('<'+'i'*n,data[pp['source_axis_id']]);birth=struct.unpack('<'+'f'*n,data[pp['V243 actual cambial source reach frame']]);stem=struct.unpack('<'+'f'*n,data[pp['V243 actual nonroot living stem mask']]);need(all(x in (0.,1.)for x in stem)and all(math.isfinite(v) and 1<=v<=365 for v in birth)and min(axes)>=0,'actual original chronological native tissue attributes invalid')
 # Exact actual actual old native node action curve path, not recalled
 # age scalar interpolation. Both original species donor node-tree global
 # bark curves share identical source six-key clock.
 fc={};paths={};bp={};raw.walk(lambda c,n,p,t,k:t==54,lambda c,n,p,t,k,b:fc.update({p:b}));ptr={pointer(b,88)for b in fc.values()};need(0 not in ptr,'actual old source FCurve path absent')
 raw.walk(lambda c,n,p,t,k:p in ptr,lambda c,n,p,t,k,b:paths.update({p:b.split(b'\0',1)[0].decode('utf8','strict')}));sources=[b for b in fc.values()if 'V22 cambial tissue maturity' in paths[pointer(b,88)] and 'default_value' in paths[pointer(b,88)]];need(len(sources)==2 and all(integer(b,64)==6 for b in sources),'actual native old bark age two exact species donor six-key clocks differ');key_ptrs={pointer(b,48)for b in sources};raw.walk(lambda c,n,p,t,k:p in key_ptrs,lambda c,n,p,t,k,b:bp.update({p:b}));ks=[curve_rows(bp[pointer(b,48)])for b in sources];need(ks[0]==ks[1],'actual same original Rhodo/Cam shader global age key geometry differs');age=evaluator(old_segments(ks[0]),ks[0]);groups=[];dates=(1,36,58,85,115,140,180,205,263,365,407,533,648,720)
 rooted=[i for i in range(n)if stem[i]==0.];mainstem=[i for i in range(n)if axes[i]==0 and stem[i]==1.];other=[i for i in range(n)if axes[i]!=0 and stem[i]==1.];need(rooted and mainstem and other,'actual source root/main/new branch tissue distinction absent')
 def group(ids,f,g):
  if not ids:return None
  z=[age_local_fields(f,birth[i],stem[i],g)for i in ids];return dict(actual_control_vertices=len(z),actual_source_minimum_birth=min(birth[i]for i in ids),actual_source_maximum_birth=max(birth[i]for i in ids),source_candidate_real_local_relief_range=[min(x['source_actual_new_age_local_bark_relief']for x in z),max(x['source_actual_new_age_local_bark_relief']for x in z)],source_candidate_real_local_relief_median=statistics.median(x['source_actual_new_age_local_bark_relief']for x in z),source_candidate_tone_gate_range=[min(x['source_early_tissue_color_blend']for x in z),max(x['source_early_tissue_color_blend']for x in z)])
 for f in dates:
  g=age(f);assert 0<=g<=1
  live0=[i for i in mainstem if birth[i]<=f];older=[i for i in live0 if f-birth[i]>=76];fresh=[i for i in live0 if 0<=f-birth[i]<=12];branch=[i for i in other if birth[i]<=f];z=group(rooted,f,g)
  need(z['source_candidate_real_local_relief_range']==[g,g] and z['source_candidate_tone_gate_range']==[0.,0.],'source local age bark helper accidentally changes actual original roots')
  if f>=365:
   for q in (live0,branch):
    t=group(q,f,g)
    if t is not None:need(t['source_candidate_real_local_relief_range']==[g,g] and t['source_candidate_tone_gate_range']==[0.,0.],'source original adult bark output changed')
  b=group(older,f,g);t=group(fresh,f,g)
  if f in (85,115,140,180,205)and b and t:need(b['source_candidate_real_local_relief_median']>t['source_candidate_real_local_relief_median'],'actual source older established juvenile stem not more naturally textured than freshly emerged same branch tissue')
  groups.append(dict(actual_old_biological_frame=f,actual_original_native_global_bark_maturity_g=g,actual_original_source_root_group=z,actual_living_main_stem_reached_control_vertex_count=len(live0),actual_source_older_main_stem_candidate=b,actual_source_recent_main_stem_candidate=t,actual_source_living_branch_candidate=group(branch,f,g),local_age_living_tissue_not_future_or_inactive=True))
 need(sha(P)==PIN,'original native master changed during exact source attribute analysis')
 out=D/'v264-actual-native-local-rhodo-bark-chronology-source-proof.json';need(not out.exists(),'fresh immutable source proof')
 rec=dict(scope='Exact actual old native editable body source per-vertex chronological reach and true root mask data plus actual original six-key bark global maturity. Source-only age-local shade/physical relief candidate, not actual native shader applied or art approved. No roots/old adult color/relief gate change across all observed source ages; genuine old lower cambial tissue receives more locally age-coherent shallow relief than source fresh stem. All geometry untouched.',actual_original_native_source_sha256=PIN,actual_original_complete_native_body_control_vertices=n,actual_original_body_key_count=56,actual_native_root_mask_zero_vertices=len(rooted),actual_old_main_axis_tissue_vertices=len(mainstem),actual_native_other_tissue_vertices=len(other),actual_original_native_raw_point_attribute_sha256={k:hashlib.sha256(data[v]).hexdigest()for k,v in pp.items()},actual_original_native_exact_bark_global_age_curve=ks[0],source_candidate_all_actual_original_root_mask_gate_exact=True,source_candidate_original_mature_f365_plus_exact_at_actual_source_dates=True,source_candidate_native_current_shader_still_unapplied=True,source_candidate_actual_source_age_group_witnesses=groups)
 out.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(path=out.name,bytes=out.stat().st_size,sha256=sha(out),root_count=len(rooted),mainstem_count=len(mainstem),branch_count=len(other),actual_old_f115=next(x for x in groups if x['actual_old_biological_frame']==115)),indent=2))
if __name__=='__main__':main()
