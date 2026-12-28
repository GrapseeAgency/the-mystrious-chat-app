"""Distinct physically sized petiole-foot repair after actual source distal node candidate hold.
Only two actually authored dormant distal primary nodes: 34/35. The
old source generated no leader organ rows after ring 76 although those
actual parent/aperture material sites exist. Use real parent ring below
each axillary attachment, existing seed() main-leaf birth formula,
source five-lobed donor and original source scale/phase, not random count.
All 28 earlier qualified actors unchanged. Both source diagonals compare
new wood/peer contacts; no native/continuous/render claim."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import geom,wood_contacts,peer_contacts,ring_basis,unit,rotate_between
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,leaf_actors,NEW,BASE,STAGE,PROOF
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
HELD='ceb2b73dee9f87ce04ffc04d07934250b81ce3a94d704df66f8a8c0d9bd8e889'
P9='85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9';P14='44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c';LAST='6d4af0cc6a6e3d442d45f336c5c3ec1c9382dfa136d71f22328062ba7fd1611e'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';s=a.cold/'stage';D=Path(__file__).resolve().parent
 pins={D/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json':PROOF,D/'Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json':P9,D/'Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json':P14,D/'Sweetgum-Dec28-Residual50102-Actual-Petiole-Roll-Source-Candidate.json':LAST}
 need(not a.out.exists() and sha(a.key)==NEW and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(s/'source-stage-manifest.json')==STAGE and all(sha(p)==h for p,h in pins.items()),'exact physically qualified actual source composition')
 crown,prior9,prior14,last=[json.loads(p.read_bytes())for p in pins];need(last['actual_final_all28_source_static_clearance_qualified'],'exact previous all28 source qualification');hp=D/'Sweetgum-Dec28-Actual-Distal-Axillary-Leaf-Source-Candidate.json';need(sha(hp)==HELD,'exact earlier held distal source material seats');held0=json.loads(hp.read_bytes());need(held0['held_axes']==[34,35],'actual original two held distal sites')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((s/'source-stage-manifest.json').read_bytes())
 def read(n,t=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual source cache member '+n);return np.fromfile(p,dtype=t) if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(s/n)==ss['files'][n]['sha256'],'exact source donor and clock')
 sys.path.insert(0,str(s));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,R=read('Original-Organ-Rows.json');md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');weights={x['id']:x['candidate_actual_weight']for x in crown['existing_leaf_only_expansion_rows']}
 rows={r['index']:r for r in L};records={r['actor']:r for r in prior9['actual_rows']+prior14['actual_rows']};records[50102]={**records[50102],'new_rest_matrix':last['actual_selected']['matrix']}
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};worlds=[];actors=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S,F,T=valid(V,S,F);ll=leaf_actors(V,L,weights,SPEC['sweetgum'],lamina,diag)
  for id,r in records.items():
   rr=rows[id];need(rr['host']==r['source_host'] and rr['age']==r['birth_age'] and rr['phase']==r['phase'] and rr['scale']==r['source_scale'],'exact prior source seat and clock')
   ll[id]=geom(rr,ll[id]['weight'],V,np.asarray(r['new_rest_matrix']),lamina,diag)
  need(len(ll)==28,'exact existing qualified source peers');worlds.append((T,F));actors.append(ll)
 main=md['axes'][0];ns=main['sides'];ring=d[md['offset'][0]:md['offset'][0]+main['rings']*ns].reshape(main['rings'],ns)
 ringmap={int(v):(i,j)for i,row in enumerate(ring)for j,v in enumerate(row)if v>=0};original_leader=[r for r in L if r['branch']==0];need(len(original_leader)==10 and max(ringmap[r['host']][0]for r in original_leader)==76,'actual missing distal original leader organ roster')
 fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));source_hosts={r['host']for r in L+R};newrows=[];held=[];new_id=max(r['index']for r in L+R)+1
 for k,aid in enumerate((34,35)):
  q=md['axes'][aid];need(q['parent']==0 and q['order']==1 and q['start']>.236,'actual dormant distal parent node exists')
  c0=d[md['collar_offsets'][aid][0]:md['collar_offsets'][aid][0]+q['sides']];ff=np.unique(fi[np.isin(f,c0)])
  attached=sorted({ringmap[int(v)]for i in ff for v in f[o[i]:o[i+1]] if int(v)in ringmap});need(len(attached)>4,'actual original parent aperture material seats')
  kr=min(i for i,jj in attached)-1;js=sorted({j0 for i,j0 in attached});need(kr>76 and len(js)>=4,'distal unoccupied real node and material ring just below axil')
  # Choose retained parent bark side nearest actual aperture angular centre.
  vec=np.mean([(math.cos(j0*math.tau/ns),math.sin(j0*math.tau/ns))for j0 in js],axis=0);phase=math.atan2(vec[1],vec[0])%math.tau;side0=phase/(math.tau/ns)
  candidates=[int(x)for j0,x in sorted(enumerate(ring[kr]),key=lambda z:min(abs(z[0]-side0),ns-abs(z[0]-side0))) if x>=0 and x not in source_hosts]
  need(candidates,'actual retained new leaf site');host=candidates[0];rk,rj,axis,rad,side=ring_basis(V,ring,host)
  # Existing true donor variant/scale/phase from comparable nursery actor
  # (variant 2/3), now use original normal five-lobed donor at new distal
  # physically established leaf node. No random additional foliage.
  ref=rows[2 if k==0 else 7];birth=.065+q['t']*.059
  row={'index':new_id+k,'branch':0,'host':host,'age':birth,'phase':ref['phase'],'scale':ref['scale'],'variant':ref['variant'],'spur':0,'kind':'leaf','source_parent_latent_axis':aid}
  need(birth<.236 and ref['scale']>.75 and ref['scale']<1.,'actual source age and existing scale regime')
  old_candidate=held0['source_candidate_rows'][k];need(old_candidate['actual_source_new_actor']==row and old_candidate['actual_material_leaf_ring']==rk,'same exact held new actor, foot and clock')
  # Existing qualified top leader actor 9 physically measures acceptable
  # petiole-foot/parent-radius ratio. Apply that ratio to the thinner true
  # distal host, changing only the five proximal donor foot vertices.
  ref9=rows[9];key9=int(np.argwhere(ring==ref9['host'])[0,0])
  def radius(kr0):
   rr=ring[kr0];n=len(rr);pp=[(V[int(rr[i])].astype(float)+V[int(rr[i+n//2])].astype(float))*.5 for i in range(n//2) if rr[i]>=0 and rr[i+n//2]>=0];c=np.mean(pp,axis=0)
   return float(np.median(np.linalg.norm(V[rr[rr>=0]].astype(float)-c,axis=1)))
  rv,rf,rm=lamina('sweetgum',ref9['variant'],True);rv=np.asarray(rv);ref_ids=np.unique([i for f0,m0 in zip(rf,rm)if m0==1 for i in f0]);ref_foot=ref_ids[np.abs(rv[ref_ids,1])<1e-12];need(len(ref_foot)==5,'actual existing five source petiole root foot vertices')
  ref_rad=float(np.max(np.linalg.norm(rv[ref_foot][:,[0,2]],axis=1))*ref9['scale']);rr0=radius(key9);new_rad=radius(rk);ratio=min(ref_rad/rr0,.5)
  v0,f0,m0=lamina('sweetgum',row['variant'],False);v0=np.asarray(v0,dtype=float);ii=np.unique([i for ff0,mr0 in zip(f0,m0)if mr0==1 for i in ff0]);foot=ii[np.abs(v0[ii,1])<1e-12];need(len(foot)==5,'actual five existing mature-donor foot vertices')
  oldrad=float(np.max(np.linalg.norm(v0[foot][:,[0,2]],axis=1))*row['scale']);scale=min(1.,ratio*new_rad/oldrad);need(0<scale<1.,'measured real distal petiole is too wide, source cap applies')
  vv=v0.copy();vv[foot[:,None],[0,2]]=vv[foot[:,None],[0,2]]*scale
  need(np.array_equal(vv[np.setdiff1d(np.arange(len(v0)),foot)],v0[np.setdiff1d(np.arange(len(v0)),foot)]),'all blade/veins and other petiole coordinates preserved')
  def custom_lamina(kind,var,nursery):
   need(kind=='sweetgum' and var==row['variant'] and not nursery,'only exact new distal donor');return vv.tolist(),f0,m0
  oldM=np.asarray(old_candidate['actual_candidate_matrix']);need(np.dot(oldM[:,1],rad)>.75,'exact original held radial pose')
  mats=[oldM]+[Rotation.from_rotvec(rad*math.radians(z)).as_matrix()@oldM for z in (-12.,12.,-24.,24.,-45.,45.)]
  cs=[]
  for i0,M in enumerate(mats):
   checks=[];gs=[]
   for diag in (0,1):
    x=geom(row,ref['scale'],V,M,custom_lamina,diag);T,F=worlds[diag];t=x['t'];lo0=t.min((0,1));hi0=t.max((0,1));mask=np.all((T.min(1)<=hi0+1e-9)&(T.max(1)>=lo0-1e-9),axis=1)
    h,e=wood_contacts(x,T[mask],F[mask],faces) if np.any(mask) else (set(),0);peer={}
    for id,y in actors[diag].items():
     pp=peer_contacts(x,y)
     if pp:peer[id]=sorted(pp)
    checks.append({'diag':diag,'wood_contacts':sorted(h),'peer_contacts':peer,'intentional_2mm_proximal_hits':e,'all_existing_peers_checked':len(actors[diag])});gs.append(x)
   cs.append({'candidate':i0,'M':M,'checks':checks,'actors':gs,'dot':float(np.dot(M[:,1],rad))})
  c=min(cs,key=lambda a0:(sum(len(x['wood_contacts'])+sum(len(q0)for q0 in x['peer_contacts'].values())for x in a0['checks']),a0['candidate']))
  bad=any(x['wood_contacts'] or x['peer_contacts']for x in c['checks']);v0,ff0,rr0=lamina('sweetgum',row['variant'],False);v=np.asarray(v0);bl=np.unique([i for f0,rr in zip(ff0,rr0)if rr==0 for i in f0]);bd=v[bl]
  result={'actual_source_dormant_branch_axis':aid,'actual_parent_aperture_material_rings':[min(i for i,j in attached),max(i for i,j in attached)],'actual_parent_aperture_sides':js,'actual_material_leaf_ring':rk,'actual_material_leaf_side':rj,'actual_existing_reference_actor':ref['index'],'actual_source_new_actor':row,'actual_native_source_host_m':V[host].tolist(),'actual_source_blade_width_m':float(np.ptp(bd[:,0])*ref['scale']),'actual_source_blade_length_m':float(np.ptp(bd[:,1])*ref['scale']),'actual_original_bud_start':q['start'],'actual_leaf_birth_clock_formula':'original seed(main,t): .065 + t*.059','actual_qualified_existing_foot_actor':9,'actual_existing_foot_to_host_ratio':ratio,'actual_prior_donor_foot_radius_m':oldrad,'actual_new_host_radius_m':new_rad,'actual_new_donor_foot_radius_m':oldrad*scale,'actual_source_foot_vertices':foot.tolist(),'actual_source_foot_scale':scale,'actual_candidate_matrix':c['M'].tolist(),'actual_candidate_euler':Rotation.from_matrix(c['M']).as_euler('xyz').tolist(),'actual_candidate_radial_dot':c['dot'],'actual_wood_peer_source_checks':c['checks'],'held':bad}
  if bad:held.append(aid)
  else:
   source_hosts.add(host)
   for diag in (0,1):actors[diag][row['index']]=c['actors'][diag]
  newrows.append(result)
 # Two new sites jointly qualified only if both pass. The prior 28 were
 # not altered, second new leaf checks first new candidate when qualified.
 j={'schema':'anuxeve.sweetgum.dec28.actual_distal_axillary_leaf_foot_source_candidate','previous_all28_qualified_sha256':LAST,'previous_distal_axillary_held_sha256':HELD,'corrected_wood_key_sha256':NEW,'original_leader_last_leaf_ring':76,'original_leader_last_leaf_z_m':float(max(V[r['host'],2]for r in original_leader)),'actual_leader_tip_z_m':float(V[:,2].max()),'actual_dormant_primary_axes':[34,35],'source_candidate_rows':newrows,'held_axes':held,'qualified_new_actor_count':2-len(held),'full_source_actor_count_if_qualified':28+2-len(held),'scope':'Two source-backed newly proposed leaf actors on existing latent distal primary parent material sites. Original 28 qualified poses/clock/scale untouched. New actors retain exact blade, vein and distal petiole source geometry; only five proximal petiole root foot vertices narrowed by measured qualified existing foot/host ratio; source-based main-leaf birth unchanged. Static strict source contacts only; no native, stage animation, biological proof of exact specimen, or optical acceptance.','references':['https://research.fs.usda.gov/feis/species-reviews/liqsty','https://ask.ifas.ufl.edu/publication/ST358','https://landscapeplants.oregonstate.edu/plants/liquidambar-styraciflua','https://www.ibiblio.org/openkey/intkey/web/LIST2.htm']}
 with a.out.open('x')as f0:json.dump(j,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),len(held),flush=True)
if __name__=='__main__':main()
