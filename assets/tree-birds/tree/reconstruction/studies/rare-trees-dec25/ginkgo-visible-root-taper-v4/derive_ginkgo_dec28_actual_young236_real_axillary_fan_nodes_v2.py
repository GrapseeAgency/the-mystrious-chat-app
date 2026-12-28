"""Actual established young Ginkgo leaf anatomy. Fill only verified unoccupied actual dormant axillary material sites at the proximal and distal gaps. Preserve prior 28 original source stocks, exact source leaf birth formula and donor variants. Both diagonals, no native."""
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
 for n in ('cache','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.key)==NEW,'exact final actual source');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual source member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'actual source proof pin');return json.loads(p.read_bytes())
 p0=proof(G/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 p1=proof(G/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 p2=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json','d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a')
 p3=proof(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d')

 final=proof(D/'Ginkgo-Dec28-Actual-Young236-Final-Leader-Dormant29-Fan9-Source-Clearance.json','8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca')
 need(final['actual_all28_static_source_qualified'] and sha(D/'Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source.json')=='1ae3e8ed581b0f92ffb2baa2b4a56b8fba417f10ea798da9ca9b3e1d74603148','actual previous all28 and shallow distal contrast')
 V=np.fromfile(a.key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');L,R0=read('Original-Organ-Rows.json')
 rows={r['index']:dict(r)for r in p0['actual_source_visible_actor_rows']};growth={r['id']:r['new_actual_source_weight']for r in p2['actual_born_existing_primary_fan_growth_rows']};rows[59665]=dict(next(r for r in L if r['index']==59665))
 for i,w in growth.items():rows[i]['display_weight']=w
 patch={int(k):v for k,v in p0['actual_source_candidate_angle_patch'].items()};fixed={r['id']:r['actual_selected_matrix']for r in p1['actual_rows']};fixed.update({r['id']:r['actual_selected_matrix']for r in p3['actual_rows']})
 def rest(i,r):return np.asarray(fixed[i])if i in fixed else euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']]))

 fixed[9]=final['actual_single_source_fan9']['actual_selected_pose']['matrix']
 need(len(rows)==28 and sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact old living source and donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};worlds=[];actors=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);_,F,T=valid(V,S,F);worlds.append((T,F));actors.append({i:leafgeom(r,V,r['display_weight'],rest(i,r),lamina,diag)for i,r in rows.items()})
 q=md['axes'][0];ns=q['sides'];k=md['offset'][0];ring=dense[k:k+q['rings']*ns].reshape(q['rings'],ns);rm={int(v):(i,j)for i,row in enumerate(ring)for j,v in enumerate(row)if v>=0};olds=[rm[r['host']][0]for r in L if r['branch']==0];need(olds==[38,42,46,50,54,58,64,68,72,76],'actual original leader source locations')
 fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));source_hosts={r['host']for r in L+R0};new_id=max(r['index']for r in L+R0)+1;new=[];held=[]
 # Original dormant axillary sites 12/13 lower and 30/31 distal are real source nodes. Older preformed proximal fans use shallow original variants 0/1; the distal extension fans use existing deeper sinus variants 2/3, as documented for Ginkgo long-shoot late extension foliage. Site 14 adjacent to 13 and 29 adjacent to original leaf9 excluded.
 for aid,refid in ((12,0),(13,1),(30,6),(31,7)):
  q=md['axes'][aid];need(q['parent']==0 and q['order']==1 and q['start']>.236,'actual dormant parent')
  c0=dense[md['collar_offsets'][aid][0]:md['collar_offsets'][aid][0]+q['sides']];ff=np.unique(fi[np.isin(f,c0)]);attached=sorted({rm[int(v)]for i in ff for v in f[o[i]:o[i+1]] if int(v)in rm});kr=min(i for i,jj in attached)-1;js=sorted({j0 for i,j0 in attached});need(min(abs(kr-x)for x in olds)>=3,'true unoccupied parent material ring')
  vec=np.mean([(math.cos(j0*math.tau/ns),math.sin(j0*math.tau/ns))for j0 in js],axis=0);side0=(math.atan2(vec[1],vec[0])%math.tau)/(math.tau/ns)
  candidates=[int(x)for j0,x in sorted(enumerate(ring[kr]),key=lambda z:min(abs(z[0]-side0),ns-abs(z[0]-side0))) if x>=0 and x not in source_hosts]
  ref=rows[refid];M0=rest(refid,ref);birth=.065+q['t']*.059;row=dict(ref,index=new_id+len(new),branch=0,age=birth,source_parent_latent_axis=aid,spur=-1)
  cs=[]
  for host in candidates[:3]:
   row['host']=host;rk,rj,axis,rad,side=ring_basis(V,ring,host)
   dirs=[rad,unit(rad+.45*axis),unit(rad-.45*axis),unit(rad+.45*side),unit(rad-.45*side)]
   mats=[rotate_between(M0[:,1],x)@M0 for x in dirs];mats.extend([Rotation.from_rotvec(rad*math.radians(z)).as_matrix()@mats[0]for z in (-24.,24.,-45.,45.)])
   for i,M in enumerate(mats):
    checks=[];gs=[]
    for diag in (0,1):
     x=leafgeom(dict(row),V,ref['display_weight'],M,lamina,diag);T,F=worlds[diag];t=x['t'];l=t.min((0,1));u=t.max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);h,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);peer={}
     for z,y in actors[diag].items():
      pp=peer_contacts(x,y)
      if pp:peer[z]=sorted(pp)
     checks.append({'diag':diag,'wood_contacts':sorted(h),'peer_contacts':peer,'intentional_2mm_proximal_hits':e,'all_prior_peers_checked':len(actors[diag])});gs.append(x)
    cs.append({'row':dict(row),'M':M,'checks':checks,'actors':gs,'radial_dot':float(M[:,1]@rad),'ring':rk,'side':rj})
    if not any(x['wood_contacts']or x['peer_contacts']for x in checks):break
   if not any(x['wood_contacts']or x['peer_contacts']for x in cs[-1]['checks']):break
  c=min(cs,key=lambda a0:sum(len(x['wood_contacts'])+sum(len(q0)for q0 in x['peer_contacts'].values())for x in a0['checks']))
  bad=any(x['wood_contacts']or x['peer_contacts']for x in c['checks']);row=c['row'];result={'actual_source_dormant_axis':aid,'actual_parent_aperture_rings':[min(i for i,jj in attached),max(i for i,jj in attached)],'actual_parent_angular_sides':js,'actual_existing_ref_actor':refid,'actual_source_new_actor':row,'actual_source_material_ring':c['ring'],'actual_source_material_side':c['side'],'actual_host_m':V[row['host']].tolist(),'actual_old_branch_start':q['start'],'actual_new_leaf_birth_formula':'original .065 + site.t*.059','actual_candidate_matrix':c['M'].tolist(),'actual_radial_dot':c['radial_dot'],'actual_physical_source_checks':c['checks'],'held':bad}
  if bad:held.append(aid)
  else:
   source_hosts.add(row['host'])
   for diag in (0,1):actors[diag][row['index']]=c['actors'][diag]
  new.append(result)
 out={'schema':'anuxeve.ginkgo.dec28.actual_young236_real_axillary_fan_nodes','actual_previous_all28_sha256':'8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca','actual_geometry_key_sha256':NEW,'actual_original_existing_leader_rings':olds,'actual_proposed_real_axillary_sites':new,'held_axes':held,'qualified_new_actors':4-len(held),'source_actor_count':32-len(held),'references':['https://trees.umn.edu/ginkgo-ginkgo-biloba','https://research.fs.usda.gov/treesearch/32795'],'prior_shallow_distal_candidate_sha256':'1ae3e8ed581b0f92ffb2baa2b4a56b8fba417f10ea798da9ca9b3e1d74603148','scope':'New candidate fan actors at actual existing dormant source axillary sites; not original row recovery. Established biological main leaf age formula and original template donor phase and shape, previous 28 actual actors unchanged. Both source diagonals only, no optical, native or lifecycle claim.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
