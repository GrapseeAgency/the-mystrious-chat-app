"""Exact final changed-only dormant29 source wood screen and single
actual leaf9 radial host rest repair, both source diagonals. Preserve
all other 27 qualified living source fan shape/seat clocks; no native."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;R=D.parent;G=R/'ginkgo-tagged-shoot-anatomy-v1';sys.path.insert(0,str(G));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis,unit,rotate_between,angle
OLD='8025daa39baea55312af6b0a329790c31f33375bf71416b0f4d6734a738294e3';NEW='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.old)==OLD and sha(a.new)==NEW,'actual exact source final local repair pair');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual source member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'actual source proof pin');return json.loads(p.read_bytes())
 p0=proof(G/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 p1=proof(G/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 p2=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json','d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a')
 p3=proof(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d')
 hold=proof(D/'Ginkgo-Dec28-Actual-Young236-Established-Leader-And-Fan-Source-Clearance.json','be58d9b964f5a62c8f77d50ccb5fbe1237e20fd49678d6de74b206a4ac87d7bf')
 local=proof(D/'Ginkgo-Dec28-Actual-Leader-Scale-Dormant29-Collar-Repair-Source.json','bbcf019fc6a6844cb6d1d28e5710ebfb5e3ab0333dc82b1314d94d013ac4a35b')
 need(not p3['held'] and not local['held'] and all(list(r['actual_held_leaf_wood_actors'])==['9']and not r['actual_held_leaf_peer_pairs']for r in hold['rows']),'actual prior broader source held only actual single fan')
 V=np.fromfile(a.old,'<f4').reshape(-1,3);W=np.fromfile(a.new,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');L,_=read('Original-Organ-Rows.json')
 delta=np.any(V!=W,axis=1);need(delta.sum()==local['actual_changed_original_coordinate_rows'],'actual exact dormant local geometry delta');aff=np.maximum.reduceat(delta[f],o[:-1]);lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);nl=np.minimum.reduceat(W[f],o[:-1],axis=0);nh=np.maximum.reduceat(W[f],o[:-1],axis=0);active=(np.sum(hi-lo>1e-9,axis=1)>=2)|(np.sum(nh-nl>1e-9,axis=1)>=2);ids=np.flatnonzero(active);faces={i:f[o[i]:o[i+1]]for i in ids}
 def changed_wood(S,F,T):
  ii=np.flatnonzero(aff[F]);P=broad(T[ii],T,idx(T));a0,b0=ii[P[:,0]],P[:,1];keep=(a0!=b0)&(F[a0]!=F[b0])&~np.any(S[a0,:,None]==S[b0,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((a0[keep],b0[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=F,faceB=F);return {tuple(sorted(x))for x in hh}
 rows={r['index']:dict(r)for r in p0['actual_source_visible_actor_rows']};growth={r['id']:r['new_actual_source_weight']for r in p2['actual_born_existing_primary_fan_growth_rows']};rows[59665]=dict(next(r for r in L if r['index']==59665))
 for i,w in growth.items():rows[i]['display_weight']=w
 patch={int(k):v for k,v in p0['actual_source_candidate_angle_patch'].items()};fixed={r['id']:r['actual_selected_matrix']for r in p1['actual_rows']};fixed.update({r['id']:r['actual_selected_matrix']for r in p3['actual_rows']})
 def rest(i,r):return np.asarray(fixed[i])if i in fixed else euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']]))
 need(len(rows)==28 and all(np.array_equal(V[r['host']],W[r['host']])for r in rows.values()),'actual all28 living hosts untouched by dormant repair');need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact original donor');sys.path.insert(0,str(STOCK));from botanical_geometry import lamina
 worlds=[];actors=[];checks=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S0,F0,T0=valid(V,S,F);S1,F1,T1=valid(W,S,F);w0=changed_wood(S0,F0,T0);w1=changed_wood(S1,F1,T1);worlds.append((T1,F1));others={};hwood={};at=np.flatnonzero(aff[F1])
  for i,r in rows.items():
   x=leafgeom(r,W,r['display_weight'],rest(i,r),lamina,diag);others[i]=x
   if i==9:continue
   need(np.array_equal(x['t'],leafgeom(r,V,r['display_weight'],rest(i,r),lamina,diag)['t']),'actual all unchanged27 source fan world triangles exact')
   t=x['t'];l=t.min((0,1));h=t.max((0,1));ii=at[np.all((T1[at].min(1)<=h+1e-9)&(T1[at].max(1)>=l-1e-9),axis=1)];hh,_=wood_contacts(x,T1[ii],F1[ii],faces)if len(ii)else(set(),0)
   if hh:hwood[i]=sorted(hh)
  actors.append(others);checks.append({'diag':diag,'actual_changed_active_wood_triangles':len(at),'old_changed_wood_pairs':sorted(w0),'new_changed_wood_pairs':sorted(w1),'actual_unchanged27_fan_vs_changed_wood_held':hwood})
 r=rows[9];q=md['axes'][0];k=md['offset'][0];ring=dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kr,sr,ax,rad,side=ring_basis(W,ring,r['host']);M=rest(9,r);d0=M[:,1];tan=d0-np.dot(d0,rad)*rad;tan=unit(tan)if np.linalg.norm(tan)>1e-9 else ax
 dirs=[rad,unit(rad+.45*tan),unit(rad+.65*tan),unit(rad+.45*ax),unit(rad-.45*ax),unit(rad+.5*side),unit(rad-.5*side)]
 matrices=[M]+[rotate_between(d0,v)@M for v in dirs];matrices.extend([Rotation.from_rotvec(rad*math.radians(z)).as_matrix()@matrices[1]for z in (-24.,24.)])
 candidates=[]
 for Q in matrices:
  hh=[];pp=[]
  for diag in (0,1):
   x=leafgeom(r,W,r['display_weight'],Q,lamina,diag);T,F=worlds[diag];l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);w,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);hh.append(sorted(w));p0={}
   for i,y in actors[diag].items():
    if i==9:continue
    p1=peer_contacts(x,y)
    if p1:p0[i]=sorted(p1)
   pp.append(p0)
  candidates.append({'matrix':Q.tolist(),'actual_wood_pairs':hh,'actual_peer_pairs':pp,'actual_radial_dot':float(Q[:,1]@rad),'actual_rigid_rest_delta_deg':angle(Q,M)})
 selected=min(candidates,key=lambda x:(sum(len(r)for r in x['actual_wood_pairs']),sum(len(p)for p in x['actual_peer_pairs']),x['actual_rigid_rest_delta_deg']))
 held=any(x['new_changed_wood_pairs']or x['actual_unchanged27_fan_vs_changed_wood_held']for x in checks)or any(selected['actual_wood_pairs'])or any(selected['actual_peer_pairs'])
 out={'schema':'anuxeve.ginkgo.dec28.actual_young236_final_leader_dormant29_and_fan9_source_clearance','actual_prior_leader_held_key_sha256':OLD,'actual_final_corrected_key_sha256':NEW,'actual_prior_dormant29_local_source_sha256':'bbcf019fc6a6844cb6d1d28e5710ebfb5e3ab0333dc82b1314d94d013ac4a35b','actual_prior_all28_leader_hold_sha256':'be58d9b964f5a62c8f77d50ccb5fbe1237e20fd49678d6de74b206a4ac87d7bf','actual_all28_static_source_qualified':not held,'actual_changed_only_wood_and_other27_checks':checks,'actual_single_source_fan9':{'source_id':9,'source_host':r['host'],'source_branch':r['branch'],'source_birth':r['age'],'source_phase':r['phase'],'source_scale':r['scale'],'actual_display_weight':r['display_weight'],'actual_host_ring':kr,'actual_host_side':sr,'actual_prior_held_pose':candidates[0],'actual_selected_pose':selected},'held':held,'scope':'Actual previously held leader scale wood pairs removed by dormant29 source rebind; changed local wood compared to all active actual wood, other unchanged27 fans tested against changed wood, actor9 physical radial rest checked all actual wood/all27 peers both source diagonals. No native, continuous growth or optic acceptance.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,checks,selected,flush=True)
if __name__=='__main__':main()
