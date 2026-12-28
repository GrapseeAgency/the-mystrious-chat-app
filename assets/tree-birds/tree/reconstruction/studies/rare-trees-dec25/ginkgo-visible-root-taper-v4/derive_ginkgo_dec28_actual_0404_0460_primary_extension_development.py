"""Actual later Ginkgo first-order shoot source development, common source
actor IDs from .345 through exact .404/.460 corrected older geometry,
existing original five-station primary template and real onset clock.
Preserve nine earlier physically qualified source actors (now unqualified
at later ages until actual physical contact). New material rows are
authored with exact later host, original donor and explicit age gate.
No extra premature leaf clusters. No later full physical proof/nativity.
"""
import argparse,json,sys,math,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R/'ginkgo-tagged-shoot-anatomy-v1'));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,rotate_between
PRIOR='fd45a2261524c60e4d110e7949be673fccad06c8eb789218c2fd80fc01057ea1'
TRANS='9428d49fdaad4c5bae3c8514c7f299f3ef4bac1ec44ff40d536f93dcff5c459d'
REBIND='ed6a8c311b9491f6590fee9c733b4af7c825f98ebc5fde976dde6201b9f0ccc6'
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','rebind','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(mf)==BASE,'exact original reconstructed stock');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source cache member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'exact prior source proof');return json.loads(p.read_bytes())
 old=proof(D/'Ginkgo-Dec28-Actual-Older345-Primary-Extension-Sites-Source.json',PRIOR);tr=proof(D/'Ginkgo-Dec28-Actual-Continuous-Material-Transport-To0460-Source.json',TRANS);reb=proof(D/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound-Source.json',REBIND);need(not old['actual_held_actor_ids']and tr['actual_scoped_growth_structure_qualified']and not reb['actual_held']and sha(a.rebind)==reb['actual_candidate_key_sha256'],'actual earlier source anatomy and current .404 collar delta resolved')
 sources={};keys={}
 for age in (.404,.460):
  rec=next(r for r in tr['actual_source_rows']if r['age']==age);p0=a.keys/rec['actual_candidate_key'];need(sha(p0)==rec['actual_candidate_key_sha256'],'actual exact older candidate mother')
  p0=a.rebind if age==.404 else p0;sources[age]=np.fromfile(p0,'<f4').reshape(-1,3);keys[age]=sha(p0)
 md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');L,R0=read('Original-Organ-Rows.json');rows={r['index']:r for r in L};used={r['host']for r in L+R0}
 oldrows={r['source_actor']['index']:r for r in old['actual_new_proposed_active_actor_rows']};need(len(oldrows)==9,'actual nine prior source actor identities')
 used.update(r['source_actor']['host']for r in oldrows.values())
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','actual exact original donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo'];GOLDEN=math.pi*(3-math.sqrt(5));duration=.059*.58/5*2.5
 out=[];unborn=[]
 # Actual direct primary branches12..21 born by .460, original source
 # entirely omitted their direct first-order extension leaves.
 axes=[q['id']for q in md['axes']if q['order']==1 and q['start']<.460 and not any(r['branch']==q['id']for r in L if r['branch']>=8 and r['branch']<=31)]
 need(axes==list(range(12,22)),'actual original later primary roster')
 def weight(row,V,age):
  if row['age']>=age:return 0.
  return float(row['scale']*smooth((age-row['age'])/duration)*smooth((V[row['host'],2]-.055)/.120)*smooth((.5-c['flush']-row['phase']*c['flush_spread'])/.068))
 for aid in axes:
  q=md['axes'][aid];k=md['offset'][aid];ns=q['sides'];ring=d[k:k+q['rings']*ns].reshape(q['rings'],ns)
  for j0 in range(5):
   t=.36+.58*(j0+.30)/5;birth=q['start']+.022+t*.059;rid=83132+(aid-12)*5+j0;ref=rows[59648+j0];need(ref['branch']==8 and ref['variant']==j0%4,'actual original template identity')
   if rid in oldrows:
    oldrow=oldrows[rid];row=oldrow['source_actor'];M=np.asarray(oldrow['actual_candidate_matrix']);need(row['branch']==aid and row['source_station']==j0 and row['age']==birth and row['source_template_actor']==ref['index'],'exact same previously source-qualified actor identity');first=.345
   else:
    first=next((age for age in (.404,.460)if ref['scale']*smooth((age-birth)/duration)>.018),None)
    if first is None:
     unborn.append({'actual_source_axis':aid,'actual_station':j0,'actual_source_id':rid,'actual_true_birth':birth});continue
    kr=round(t*(q['rings']-1));spin=q['angle']+j0*GOLDEN;side0=int(spin%math.tau/math.tau*ns)%ns;available=[int(x)for sj,x in sorted(enumerate(ring[kr]),key=lambda z:min(abs(z[0]-side0),ns-abs(z[0]-side0)))if x>=0 and x not in used]
    need(available,'actual retained new axial material seat');host=available[0]
    row=dict(ref,index=rid,branch=aid,host=host,age=birth,spin=spin,spur=0,source_template_actor=ref['index'],source_station=j0)
    _,_,axis,rad,side=ring_basis(sources[first],ring,host);M0=euler(ref['tilt'],ref['roll'],spin);M=rotate_between(M0[:,1],rad)@M0;used.add(host)
   states=[];v,faces,roles=lamina('ginkgo',row['variant']);v=np.asarray(v,float);kr,sr=map(int,np.argwhere(ring==row['host'])[0])
   for age,V in sources.items():
    w=weight(row,V,age)
    if w<=.018:states.append({'age':age,'actual_source_visible':False,'actual_weight':w,'actual_original_birth_clock_held':True});continue
    X=v*w@M.T+V[row['host']];need(np.isfinite(X).all(),'actual real source donor world coordinates')
    states.append({'age':age,'actual_source_visible':True,'actual_source_weight':w,'actual_material_host_m':V[row['host']].tolist(),'actual_world_vertex_sha256':hashlib.sha256(np.ascontiguousarray(X,dtype='<f4').tobytes()).hexdigest(),'actual_world_vertex_count':len(X),'actual_world_aabb_m':[X.min(0).tolist(),X.max(0).tolist()]})
   out.append({'actual_source_actor':row,'actual_first_sample_visible_age':first,'actual_source_material_ring':kr,'actual_source_material_side':sr,'actual_fixed_source_rest_matrix':M.tolist(),'actual_geometry_states':states,'actual_previous345_physically_qualified_actor':rid in oldrows})
 summary={str(age):sum(any(r['age']==age and r['actual_source_visible']for r in q['actual_geometry_states'])for q in out)for age in (.404,.460)}
 need(summary['0.46']>=summary['0.404']>=9 and len(out)+len(unborn)==50,'actual all later first-order original sites accounted')
 out0={'schema':'anuxeve.ginkgo.dec28.actual_0404_0460_primary_extension_development','actual_prior345_physically_qualified_source_sha256':PRIOR,'actual_continuous_source_field_sha256':TRANS,'actual_0404_local_collar_rebind_sha256':REBIND,'actual_geometry_keys':{str(a):h for a,h in keys.items()},'actual_existing_source_axis_birth_roster':axes,'actual_original_node_spacing_formula':'.36 + .58*(station+.30)/5; birth = actual axis.start+.022+t*.059; display duration 2.5 times real node clock gap','actual_proposed_source_actor_rows':out,'actual_true_not_yet_visible_rows':unborn,'actual_visible_source_counts':summary,'actual_later_physical_contacts_held_not_evaluated':True,'scope':'Actual later recurring primary extension source sites, same stable prior nine rows and fixed original donor anatomy, stable actual source host and birth/size. Real donor world geometry SHA and bounds at exact .404/.460 source positions, no physical later contacts yet, no native, no continuous between-samples source acceptance.'}
 with a.out.open('x')as fp:json.dump(out0,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),summary,len(unborn),flush=True)
if __name__=='__main__':main()
