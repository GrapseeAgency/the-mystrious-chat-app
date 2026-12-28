"""Actual current V2 f115 upper terminal leaf allocation on original
source actors. Exact original clock and petiole retained; compare against
actual current grade wood and nearby existing source actors only.
"""
import hashlib,json,sys,copy
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
prior=D/'floral-ap3-rhodo-distal-v2-native-composed-source-dec28-proof.json';assert sha(prior)=='07940ade3f06808a48bc9ac7a49c404670a63d68813a86d79f1ecca0f2a86658'
s=P.read_text();prefix=s[:s.index('tip_rows=[]')];assert prefix.count('matrix(host)@matrix(wind)')==1
prefix=prefix.replace('matrix(host)@matrix(wind)','matrix(wind)@matrix(host)')
exec(compile(prefix,str(P)+' actual native semantic source actors','exec'))
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source
from floral_ap3_rhodo_dec28_qualified_artist_candidate import apply_existing_leaf,QUALIFIED_LEAVES
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply,TARGETS,amount
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits
from plant_graph import depth_fraction
output_path=a.output
new,station,meta=source(skin,raw,115);root=transition(skin,new,115,cfg['base_radius']*depth_fraction(axes[0],115))
assert hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in root.points)).hexdigest()==json.loads(prior.read_text())['new_root_raw_sha256']
f_axis=[skin.face_axis[j]for j,f in enumerate(skin.faces)for _ in root.replacements.get(j,(f,))]
metrics=[];selected=[]
for r in visible:
 i=r['id'];g=copy.deepcopy(r['g'])
 if i in QUALIFIED_LEAVES:apply_existing_leaf(g,i,r['site']['variant'],115)
 d=np.asarray(station(r['site']['axis'],r['site']['station']));loc=r['loc']+d;r['loc']=loc
 r['g']=g;r['old_world']=r['scale']*np.asarray(g.v)@r['R'].T+loc
 r['new_g']=g;r['new_world']=r['old_world']
 if r['kind']!='upper' or i not in TARGETS:continue
 st=r['site'];w=r['scale'];a,b=amount(st,w,115)
 v=copy.deepcopy(g);apply(v,i,st,w,115)
 assert v.v[:18]==g.v[:18]and v.f==g.f
 world=w*np.asarray(v.v)@r['R'].T+loc
 r['new_g']=v;r['new_world']=world
 # Actual blade length from finite preserved base, extent transverse to
 # true petiole direction; source age and actor opening remain unmutated.
 x=np.asarray(g.v[12:18]).mean(0)-np.asarray(g.v[:6]).mean(0);x/=np.linalg.norm(x)
 y=np.array((-x[1],x[0],0.));y/=np.linalg.norm(y);p=np.asarray(g.v[12:18]).mean(0)
 def dim(p0):
  vv=np.asarray(p0[18:])-p
  return dict(actual_axial_length_m=float((vv@x).max()*w),actual_transverse_width_m=float(np.ptp(vv@y)*w))
 olddim=dim(g.v);newdim=dim(v.v)
 row=dict(site=i,axis=st['axis'],station=st['station'],birth=st['birth'],age=115-st['birth'],fade_start=st['fade_start'],opening_scale=w,actual_site_location_m=loc.tolist(),old_blade=olddim,new_blade=newdim,unchanged_petioles_and_original_clock=True,actual_length_factor=a,actual_width_factor=b,old_world_upward=top_area(g,r['old_world'],M),new_world_upward=top_area(v,world,M))
 metrics.append(row)
 if a!=1 or b!=1:selected.append(r)
print('actual terminal existing selected',len(selected),'target roster',[(x['site'],x['birth'],round(x['opening_scale'],3),round(x['new_blade']['actual_axial_length_m']*1000,2))for x in metrics],flush=True)
for p0 in live_tip_poses(skin,new,115):
 b=build(p0,org,M);visible.append(dict(id='tip-'+str(p0['axis']),g=types.SimpleNamespace(f=b['faces']),old_world=np.asarray(b['points']),new_world=np.asarray(b['points'])))
def bbox(A,B):return not(np.any(A[4].max(0)<B[3].min(0)-MARGIN)or np.any(A[3].min(0)>B[4].max(0)+MARGIN))
checks=[]
for diag in (0,1):
 wood=mesh_tri(root.points,root.faces,diag);cache={r['id']:[mesh_tri(r['old_world'],r['g'].f,diag),mesh_tri(r['new_world'],r['g'].f,diag)]for r in visible}
 for r in selected:
  x,y=cache[r['id']];own=r['site']['axis']
  c0,n0,_=finite_hits(x,wood,bounded_gap,MARGIN);c1,n1,_=finite_hits(y,wood,bounded_gap,MARGIN)
  Foreign0={p for p in c0 if f_axis[p[1]]!=own};Foreign1={p for p in c1 if f_axis[p[1]]!=own}
  neighbors={};tests=0
  for o in visible:
   if o['id']==r['id']:continue
   u,v=cache[o['id']]
   if not(bbox(x,u)or bbox(y,v)):continue
   p0,n0_,_=finite_hits(x,u,bounded_gap,MARGIN)if bbox(x,u)else(set(),0,0)
   p1,n1_,_=finite_hits(y,v,bounded_gap,MARGIN)if bbox(y,v)else(set(),0,0)
   tests+=n0_+n1_;neighbors[str(o['id'])]=dict(old=len(p0),new=len(p1),added=len(p1-p0))
  own0=len(c0)-len(Foreign0);own1=len(c1)-len(Foreign1)
  ok=not(Foreign1-Foreign0)and all(not v['added']for v in neighbors.values())and (own1>0 or own0==0) and not(c1-c0)
  checks.append(dict(site=r['id'],diagonal=diag,old_own_pairs=own0,new_own_pairs=own1,new_wood_pairs=len(c1-c0),added_foreign_pairs=len(Foreign1-Foreign0),neighbor_results=neighbors,actual_wood_pair_tests=n0+n1,actual_neighbor_tests=tests,pass_finite=ok))
  print('LEAF',diag,r['id'],ok,len(c0),len(c1),[(j,v['added'])for j,v in neighbors.items()if v['added']],flush=True)
receipt=dict(scope='actual V2 source f115 preformed existing terminal lamina longitudinal/breadth allocation; no new actors/clocks, no native or full lifecycle acceptance',source_sha256=sha(D/'floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28.py'),audit_sha256=sha(Path(__file__)),actual_previous_compose_proof_sha256=sha(prior),actual_target_metrics=metrics,actual_changed_sites=[r['id']for r in selected],actual_checked_old_neighbor_roster=len(visible),checks=checks,pass_all_local=all(x['pass_finite']for x in checks),primary_botanical_basis=['https://scholar.lib.vt.edu/ejournals/JARS/v22n2/v22n2-ticknor1.html','https://www.worldfloraonline.org/taxon/wfo-0001229495'],native_acceptance=False)
output_path.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('TERMINAL',receipt['pass_all_local'],sha(output_path),flush=True)
