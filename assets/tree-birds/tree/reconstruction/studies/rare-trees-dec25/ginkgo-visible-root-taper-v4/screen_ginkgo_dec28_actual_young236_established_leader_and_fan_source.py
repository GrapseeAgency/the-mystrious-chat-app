"""Actual changed young Ginkgo primary source wood and original existing
fan actors after physically wider long shoots and measured birth-node
expansion. Both source diagonals; preserve held contacts, no native."""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;G=R/'ginkgo-tagged-shoot-anatomy-v1'
sys.path.insert(0,str(G));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
OLD='6f3e254e19b357d1648191dead91f62d3cb005dee89bd0fe71dc22cea05fbc0b'
NEW='8025daa39baea55312af6b0a329790c31f33375bf71416b0f4d6734a738294e3'
EXT='d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.old)==OLD and sha(a.new)==NEW,'actual four primary extension source key');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual exact cache member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'actual source proof');return json.loads(p.read_bytes())
 oldhold=proof(G/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 oldpass=proof(G/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 oldt=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Taper-All27-Leaf-Clearance.json','635dbf8e22ed2e13966ecb97336c99311a812ded278700a7464adca7c7639533');ext=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json',EXT)
 leader=proof(D/'Ginkgo-Dec28-Actual-Young236-Established-Leader-Growth-Scale-Source-Candidate.json','b749f6e05d62d27a8d044f73f61bade22e53d053aa42c3736f7772d010de5a94');last=proof(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d')
 need(not oldpass['held'] and not oldt['held'] and not last['held'] and len(ext['actual_born_existing_primary_fan_growth_rows'])==18 and leader['actual_candidate_key_sha256']==NEW,'actual prior source qualification and true leader scale correction')
 V=np.fromfile(a.old,'<f4').reshape(-1,3);W=np.fromfile(a.new,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json')
 delta=np.any(V!=W,axis=1);need(delta.sum()==leader['actual_source_changed_vertices'],'actual changed source geometry')
 affect=np.maximum.reduceat(delta[f],o[:-1]);lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);nl=np.minimum.reduceat(W[f],o[:-1],axis=0);nh=np.maximum.reduceat(W[f],o[:-1],axis=0);active=(np.sum(hi-lo>1e-9,axis=1)>=2)|(np.sum(nh-nl>1e-9,axis=1)>=2);ids=np.flatnonzero(active);faces={i:f[o[i]:o[i+1]]for i in ids}
 def woodpairs(S,F,T):
  ai=np.flatnonzero(affect[F]);P=broad(T[ai],T,idx(T));x,y=ai[P[:,0]],P[:,1];keep=(x!=y)&(F[x]!=F[y])&~np.any(S[x,:,None]==S[y,None,:],axis=(1,2));p=np.unique(np.sort(np.column_stack((x[keep],y[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,p,faceA=F,faceB=F);return {tuple(sorted(x)) for x in hh}
 rowmap={r['index']:r for r in L};prev={r['index']:r for r in oldhold['actual_source_visible_actor_rows']};newweights={r['id']:r['new_actual_source_weight']for r in ext['actual_born_existing_primary_fan_growth_rows']};need(len(prev)==27 and len(newweights)==18 and set(newweights)-set(prev)=={59665},'actual one existing original fan newly expanded beyond source display threshold')
 newrows={**prev,59665:rowmap[59665]}
 patch={int(k):v for k,v in oldhold['actual_source_candidate_angle_patch'].items()};fixed={r['id']:r['actual_selected_matrix']for r in oldpass['actual_rows']};fixed.update({r['id']:r['actual_selected_matrix']for r in last['actual_rows']})
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact original Ginkgo fan donor');sys.path.insert(0,str(STOCK));from botanical_geometry import lamina
 checks=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S0,F0,T0=valid(V,S,F);S1,F1,T1=valid(W,S,F);w0=woodpairs(S0,F0,T0);w1=woodpairs(S1,F1,T1)
  actors={}
  for id,r in newrows.items():
   row=rowmap[id];need(all(r[k]==row[k]for k in ('host','branch','age','phase','scale','variant','spur')),'true original fan identity')
   M=np.asarray(fixed[id])if id in fixed else euler(*patch.get(id,[r['tilt'],r['roll'],r['spin']]))
   weight=newweights[id]if id in newweights else prev[id]['display_weight'];actors[id]=leafgeom(r,W,weight,M,lamina,diag)
  hw={};hp={};ex=0
  for id,x in actors.items():
   t=x['t'];l=t.min((0,1));h=t.max((0,1));mask=np.all((T1.min(1)<=h+1e-9)&(T1.max(1)>=l-1e-9),axis=1);hh,e=wood_contacts(x,T1[mask],F1[mask],faces)if mask.any()else(set(),0);ex+=e
   if hh:hw[id]=sorted(hh)
  ii=sorted(actors)
  for k,id in enumerate(ii):
   for other in ii[k+1:]:
    hh=peer_contacts(actors[id],actors[other])
    if hh:hp[f'{id}:{other}']=sorted(hh)
  checks.append({'diag':diag,'actual_active_source_wood_triangles':len(T1),'actual_changed_active_wood_triangles':int(affect[F1].sum()),'actual_old_changed_wood_strict_pairs':sorted(w0),'actual_new_changed_wood_strict_pairs':sorted(w1),'actual_new_changed_wood_pairs':sorted(w1-w0),'actual_source_existing28_actor_ids':ii,'actual_held_leaf_wood_actors':hw,'actual_held_leaf_peer_pairs':hp,'actual_intentional_own_2mm_pairs':ex})
  print(diag,'wood',len(w0),len(w1),'held fan wood',len(hw),'held fan peers',len(hp),flush=True)
 result={'schema':'anuxeve.ginkgo.dec28.actual_young236_established_leader_scale_and_existing28_fan_source_clearance','actual_previous_key_sha256':OLD,'actual_candidate_key_sha256':NEW,'actual_source_candidate_sha256':'b749f6e05d62d27a8d044f73f61bade22e53d053aa42c3736f7772d010de5a94','actual_prior_wider_28_source_clearance_sha256':'c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d','rows':checks,'held':any(r['actual_new_changed_wood_pairs']or r['actual_held_leaf_wood_actors']or r['actual_held_leaf_peer_pairs']for r in checks),'scope':'Actual established leader scale and all28 original living fan source static pose clearance, both diagonals. New display actor 59665 is already original source row. Held if actual strict crossings. No native or continuous growth/wind/optic.'}
 with a.out.open('x')as fp:json.dump(result,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),result['held'],flush=True)
if __name__=='__main__':main()
