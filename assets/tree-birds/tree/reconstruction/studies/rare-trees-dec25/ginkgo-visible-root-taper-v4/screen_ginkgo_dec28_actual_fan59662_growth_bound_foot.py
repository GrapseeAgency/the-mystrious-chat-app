"""Actual growing branch10 leaf59662 proximal foot ratio cap. Apply the
same measured physically qualified neighboring leaf ratio to the actual
material host cross-section and current source leaf weight at each age.
Only the five original proximal vertices change; no donor lamina/vein,
pose, seat or clock change. Check each exact .236/.290/.345 source and
41/98 real later and 31 true earlier peers separately. Source only.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;G=R/'ginkgo-tagged-shoot-anatomy-v1';sys.path.insert(0,str(G));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis
ID=59662;PH='169d089338308c1aa4bf6e242a36802779bd98da5c5379e38de1befd6b281776';HELD='a95677a981a1bdd94ecb6a585e9db1f008bc4ce0fc88e4c08c42b507ca583322'
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def foot_ratio_limit(original_local_radius,display_weight,actual_host_radius,qualified_ratio):
 """Actual physical root foot width cap with no arbitrary age bump.
 Continuous for positive leaf display weight; invisible leaf has full
 donor width in its unused mesh, no prebirth actor."""
 need(original_local_radius>0 and actual_host_radius>0 and display_weight>=0 and 0<qualified_ratio<.5,'actual physical foot ratio operands')
 return min(1.,qualified_ratio*actual_host_radius/(original_local_radius*display_weight)) if display_weight>0 else 1.
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(mf)==BASE,'exact original source');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'exact source proof pin');return json.loads(p.read_bytes())
 ph=proof(D/'Ginkgo-Dec28-Actual-0290-Transported-Fan59662-Physical-Foot-Source.json',PH);need(not ph['actual_held']and ph['actual_selected_pose']['delta_deg']==0,'actual qualified measured root ratio');ratio=ph['actual_reference_foot_to_host_ratio']
 hold=proof(D/'Ginkgo-Dec28-Actual-0290-0345-Transported-Fan-Development-Source.json',HELD)
 tr=proof(D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json','a574b1cc42ba7009e581083eb62273d433969e933e7fe284d942ed39416c6385')
 p0=proof(G/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 p1=proof(G/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 p2=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json','d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a')
 p3=proof(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d')
 final=proof(D/'Ginkgo-Dec28-Actual-Young236-Final-Leader-Dormant29-Fan9-Source-Clearance.json','8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca')
 axil=proof(D/'Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source-v2.json','d1c1560a003b7134978929575fb54bb4cbf6a90aa028e8461ee76205b5f149d2')
 older=proof(D/'Ginkgo-Dec28-Actual-Older345-Primary-Extension-Sites-Source.json','fd45a2261524c60e4d110e7949be673fccad06c8eb789218c2fd80fc01057ea1')
 L,_=read('Original-Organ-Rows.json');rows={r['index']:r for r in L};rows.update({r['actual_source_new_actor']['index']:r['actual_source_new_actor']for r in axil['actual_proposed_real_axillary_sites']});rows.update({r['source_actor']['index']:r['source_actor']for r in older['actual_new_proposed_active_actor_rows']})
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json')
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact original fan donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo']
 patch={int(k):v for k,v in p0['actual_source_candidate_angle_patch'].items()};fixed={r['id']:r['actual_selected_matrix']for r in p1['actual_rows']};fixed.update({r['id']:r['actual_selected_matrix']for r in p3['actual_rows']});fixed[9]=final['actual_single_source_fan9']['actual_selected_pose']['matrix']
 grow={x['id']:x['new_actual_source_weight']for x in p2['actual_born_existing_primary_fan_growth_rows']};oldr={r['index']:r for r in p0['actual_source_visible_actor_rows']};oldr[59665]=rows[59665]
 reports=[]
 for age in (.236,.290,.345):
  rec=next(r for r in tr['actual_source_rows']if r['age']==age);key=a.keys/rec['actual_candidate_key'];need(sha(key)==rec['actual_candidate_key_sha256'],'actual exact transport mother');V=np.fromfile(key,'<f4').reshape(-1,3);A={}
  if age==.236:
   for i,r in oldr.items():A[i]=(r,grow[i]if i in grow else r['display_weight'],np.asarray(fixed[i])if i in fixed else euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']])))
   for r in axil['actual_proposed_real_axillary_sites']:
    rr=r['actual_source_new_actor'];A[rr['index']]=(rr,rr['display_weight'],np.asarray(r['actual_candidate_matrix']))
   need(len(A)==32,'actual prior exact V4 physical source roster')
  else:
   pr=next(r for r in hold['actual_reports']if r['age']==age)
   for i,r in rows.items():
    if r['age']>age:continue
    gate=(1-smooth((age-.30)/.20))*smooth((age-r['age'])/.071) if r['spur']==-1 else smooth((age-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
    w=float(r['scale']*gate*smooth((.5-c['flush']-r['phase']*c['flush_spread'])/.068))
    if w>.018:A[i]=(r,w,euler(r['tilt'],r['roll'],r['spin']))
   for st in pr['actual_target_actor_states']:
    i=st['source_id'];r=rows[i];need(r['host']==st['source_host']and r['age']==st['source_birth'],'actual exact prior target host and clock');A[i]=(r,st['actual_weight'],np.asarray(st['actual_matrix']))
   need(len(A)==pr['actual_total_active_leaf_rows'],'actual exact later previous visible source roster')
  r,w,M=A[ID];q=md['axes'][r['branch']];k=md['offset'][r['branch']];ring=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kr,jr,axis,rad,side=ring_basis(V,ring,r['host']);vv=V[ring[kr][ring[kr]>=0]].astype(float);hostradius=float(np.median(np.linalg.norm(vv-vv.mean(0),axis=1)))
  v0,f0,r0=lamina('ginkgo',r['variant']);v0=np.asarray(v0,float);ii=np.unique([i for ff,role in zip(f0,r0)if role==1 for i in ff]);foot=ii[np.abs(v0[ii,1])<1e-12];need(foot.tolist()==ph['actual_changed_original_foot_vertices'],'actual same five original proximal donor rows')
  radius=float(np.max(np.linalg.norm(v0[foot][:,[0,2]],axis=1)));scale=foot_ratio_limit(radius,w,hostradius,ratio);v=v0.copy();v[foot[:,None],[0,2]]*=scale
  need(np.array_equal(v[np.setdiff1d(np.arange(len(v)),foot)],v0[np.setdiff1d(np.arange(len(v0)),foot)]),'actual all blade/vein/rest donor geometry unchanged')
  if age==.290:need(abs(scale-ph['actual_foot_scale'])<1e-12,'actual exact previous measured source foot')
  def custom(kind,var):need(kind=='ginkgo'and var==r['variant'],'actual exact target donor');return v.tolist(),f0,r0
  lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);need(len(ids)<40000,'bounded actual juvenile source');faces={i:f[o[i]:o[i+1]]for i in ids};checks=[]
  for diag in (0,1):
   S,F=triangulate([faces[i]for i in ids],ids,diag);_,F,T=valid(V,S,F);x=leafgeom(r,V,w,M,custom,diag);l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);h,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);peer={}
   for i,(rr,ww,MM)in A.items():
    if i==ID:continue
    y=leafgeom(rr,V,ww,MM,lamina,diag);pp=peer_contacts(x,y)
    if pp:peer[i]=sorted(pp)
   checks.append({'diag':diag,'target_wood_held':sorted(h),'target_peer_held':peer,'intentional_own_proximal_hits':e,'actual_prior_peer_count':len(A)-1})
  reports.append({'age':age,'actual_source_key_sha256':sha(key),'actual_source_display_weight':w,'actual_host_radius_m':hostradius,'actual_original_world_foot_radius_m':radius*w,'actual_corrected_world_foot_radius_m':radius*w*scale,'actual_local_foot_scale':scale,'actual_foot_local_rows':v[foot].tolist(),'actual_source_pose_unchanged':True,'actual_source_checks':checks})
 held=any(q['target_wood_held']or q['target_peer_held']for r in reports for q in r['actual_source_checks'])
 out={'schema':'anuxeve.ginkgo.dec28.actual_fan59662_growth_bound_foot_source','actual_qualified_ratio_source_sha256':PH,'actual_physical_source_ratio':ratio,'actual_prior_transported_fan_hold_sha256':HELD,'actual_three_mother_rows':reports,'actual_held':held,'scope':'Actual current source host material radius caps only world petiole foot radius using nearest qualified real same branch leaf ratio. Original rest, whole donor blade and vein/other petiole unchanged. Exact .236/.290/.345 source contact tests for single target with all other actors. Prior V4 stock stays immutable; actual between-key physical contact pending direct evaluator.'}
 with a.out.open('x')as f0:json.dump(out,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),held,[(r['age'],r['actual_local_foot_scale'])for r in reports],flush=True)
if __name__=='__main__':main()
