"""Actual .290 Ginkgo leaf59662 petiole root footprint is over 2.4x the nearest qualified neighbor footprint/shaft radius ratio. Constrain only original five proximal foot vertices using the actual already-qualified preceding branch10 leaf59661 as measured biological anchor. Keep donor blade, veins, other petiole, host, weight and clock exact. Earlier rotation-only hold preserved.
"""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;R=D.parent;G=R/'ginkgo-tagged-shoot-anatomy-v1';sys.path.insert(0,str(G));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis,unit,rotate_between,angle
HELD='a95677a981a1bdd94ecb6a585e9db1f008bc4ce0fc88e4c08c42b507ca583322'
AGE=.290;ID=59662
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def rest_bump(age,M0,rotvec):
 """Exact zero angular change at previous qualified .236/.345 endpoint.
 Both piecewise cubic envelope derivative zero at .290 and endpoints."""
 need(.236<=age<=.345,'bounded qualified endpoint interval')
 w=float(smooth((age-.236)/(.290-.236)) if age<=.290 else 1-smooth((age-.290)/(.345-.290)))
 return Rotation.from_rotvec(np.asarray(rotvec)*w).as_matrix()@M0
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';old=D/'Ginkgo-Dec28-Actual-0290-0345-Transported-Fan-Development-Source.json';need(not a.out.exists() and sha(mf)==BASE and sha(old)==HELD,'actual exact held source');j=json.loads(mf.read_bytes());hold=json.loads(old.read_bytes());pr=next(r for r in hold['actual_reports']if r['age']==AGE)
 need(all(set(q['actual_target_wood_held'])=={str(ID)}and not q['actual_target_peer_held']for q in pr['actual_physical_source_checks']) and all(not q['actual_target_wood_held']and not q['actual_target_peer_held'] for r in hold['actual_reports']if r['age']==.345 for q in r['actual_physical_source_checks']),'actual single held source actor and clear later stock')
 key=a.keys/'Ginkgo-Dec28-Actual-Transport-Age-0p290.f32le';need(sha(key)==pr['actual_transport_key_sha256'],'actual exact later candidate geometry')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'actual source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'actual source proof pin');return json.loads(p.read_bytes())
 axil=proof(D/'Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source-v2.json','d1c1560a003b7134978929575fb54bb4cbf6a90aa028e8461ee76205b5f149d2')
 V=np.fromfile(key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');L,_=read('Original-Organ-Rows.json');rows={r['index']:r for r in L};rows.update({q['actual_source_new_actor']['index']:q['actual_source_new_actor']for q in axil['actual_proposed_real_axillary_sites']})
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','actual original donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo']
 A={}
 for i,r in rows.items():
  if r['age']>AGE:continue
  gate=(1-smooth((AGE-.30)/.20))*smooth((AGE-r['age'])/.071) if r['spur']==-1 else smooth((AGE-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
  w=float(r['scale']*gate*smooth((.5-c['flush']-r['phase']*c['flush_spread'])/.068))
  if w>.018:A[i]=(r,w,euler(r['tilt'],r['roll'],r['spin']))
 for s in pr['actual_target_actor_states']:
  i=s['source_id'];r=rows[i];need(r['host']==s['source_host']and r['age']==s['source_birth'],'actual exact held target source seat and clock');A[i]=(r,s['actual_weight'],np.asarray(s['actual_matrix']))
 need(len(A)==pr['actual_total_active_leaf_rows']==42 and sha(D/'Ginkgo-Dec28-Actual-0290-Transported-Fan59662-Continuous-Rest-Source.json')=='56d9685f0b207b8570f09f41ccb5c399a6e615eacd4e81041ffeaa46cf496cca','actual prior roster and rotation-only hold')
 r,w,M0=A[ID];q=md['axes'][r['branch']];k=md['offset'][r['branch']];ring=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kr,jr,ax,rad,side=ring_basis(V,ring,r['host']);old_dir=M0[:,1]
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};worlds=[];others=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);_,F,T=valid(V,S,F);worlds.append((T,F));others.append({i:leafgeom(rr,V,ww,M,lamina,diag)for i,(rr,ww,M)in A.items()if i!=ID})
 # Actual nearest physically qualified branch10 actor59661 is on ring20;
 # use its own donor physical foot radius and true retained shaft radius.
 ref,wr,_=A[59661];kref=int(np.argwhere(ring==ref['host'])[0,0])
 def rad_at(k0):
  z=V[ring[k0][ring[k0]>=0]].astype(float);cent=z.mean(0);return float(np.median(np.linalg.norm(z-cent,axis=1)))
 def foot_of(variant):
  p,f,roles=lamina('ginkgo',variant);p=np.asarray(p,float);ii=np.unique([i for ff,role in zip(f,roles)if role==1 for i in ff]);foot=ii[np.abs(p[ii,1])<1e-12];need(len(foot)==5,'actual five original rooted foot rows');return p,f,roles,foot
 v0,f0,r0,foot=foot_of(r['variant']);rv,_,_,rf=foot_of(ref['variant']);rprev=float(np.max(np.linalg.norm(rv[rf][:,[0,2]],axis=1))*wr);ratio=rprev/rad_at(kref);rold=float(np.max(np.linalg.norm(v0[foot][:,[0,2]],axis=1))*w);s0=min(1.,ratio*rad_at(kr)/rold);need(0<s0<1,'actual oversized proximal donor relative material host')
 v=v0.copy();v[foot[:,None],[0,2]]*=s0;need(np.array_equal(v[np.setdiff1d(np.arange(len(v)),foot)],v0[np.setdiff1d(np.arange(len(v0)),foot)]),'original blade, veins and remaining petiole exact')
 def custom_lamina(kind,var):
  need(kind=='ginkgo'and var==r['variant'],'only exact target donor');return v.tolist(),f0,r0
 mats=[M0]
 for z in (-12.,12.,-24.,24.):
  mats.append(Rotation.from_rotvec(old_dir*math.radians(z)).as_matrix()@M0)
 candidates=[]
 for M in mats:
  checks=[]
  for diag in (0,1):
   x=leafgeom(r,V,w,M,custom_lamina,diag);T,F=worlds[diag];l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);h,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);peer={}
   for i,y in others[diag].items():
    pp=peer_contacts(x,y)
    if pp:peer[i]=sorted(pp)
   checks.append({'diag':diag,'wood_held':sorted(h),'peer_held':peer,'actual_prior_peers':len(others[diag]),'actual_proximal_hits':e})
  q={'matrix':M.tolist(),'delta_deg':angle(M,M0),'radial_dot':float(M[:,1]@rad),'checks':checks};candidates.append(q)
  if not any(x['wood_held']or x['peer_held']for x in checks):break
 best=min(candidates,key=lambda q:(sum(len(x['wood_held'])+sum(len(y)for y in x['peer_held'].values())for x in q['checks']),q['delta_deg']));held=any(x['wood_held']or x['peer_held']for x in best['checks']);rv=Rotation.from_matrix(np.asarray(best['matrix'])@M0.T).as_rotvec();need(np.max(np.abs(rest_bump(.236,M0,rv)-M0))<1e-15 and np.max(np.abs(rest_bump(.345,M0,rv)-M0))<1e-15 and np.max(np.abs(rest_bump(.290,M0,rv)-np.asarray(best['matrix'])))<1e-12,'actual zero endpoint angular change and peak source selection')
 out={'schema':'anuxeve.ginkgo.dec28.actual_0290_transported_fan59662_physical_foot','actual_prior_held_source_sha256':HELD,'actual_wood_key_sha256':sha(key),'actual_source_actor':r,'actual_original_weight':w,'actual_source_material_ring':kr,'actual_source_material_side':jr,'actual_previous_held_pose':next(x for x in pr['actual_physical_source_checks'] if x['diag']==0)['actual_target_wood_held'],'actual_nearest_qualified_reference_actor':59661,'actual_reference_host_radius_m':rad_at(kref),'actual_reference_foot_to_host_ratio':ratio,'actual_target_host_radius_m':rad_at(kr),'actual_original_target_foot_radius_m':rold,'actual_new_target_foot_radius_m':rold*s0,'actual_foot_scale':s0,'actual_changed_original_foot_vertices':foot.tolist(),'actual_target_foot_coordinates':v[foot].tolist(),'actual_selected_pose':best,'actual_relative_rotation_vector_rad':rv.tolist(),'actual_zero_endpoint_ages':[.236,.345],'actual_peak_age':.290,'actual_endpoint_rotation_unchanged':True,'actual_foot_width_continuous_age_rebind_requires_source_endpoint_clearance':True,'actual_intermediate_contact_held_until_direct_evaluation':True,'actual_held':held,'scope':'Actual actor59662 same original donor blade/veins and all other petiole rows, unchanged clock/seat and weight; five proximal foot vertices narrowed by measured nearest physically qualified branch10 actor ratio. Both .290 source diagonals against all active actual wood and 41 existing peers. Smooth angular envelope is zero at the exact endpoints. It is not continuous physical clearance or native acceptance.'}
 with a.out.open('x')as f0:json.dump(out,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),held,best['delta_deg'],flush=True)
if __name__=='__main__':main()
