"""Transport actual previously qualified young fan pose and growth clocks
to exact directly evaluated .263/.3175 corrected source. Four V4 real main axillary
leaves transition under the original nursery retention envelope; later
actual nine first-order extension candidates enter only under their own
age gates. All old non-target source rows remain original. Compare
actual target leaves against all active wood and peers, both source
triangulations. Not full continuous source or native physical stock.
"""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;G=R/'ginkgo-tagged-shoot-anatomy-v1';sys.path.insert(0,str(G));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
TRANSPORT='a574b1cc42ba7009e581083eb62273d433969e933e7fe284d942ed39416c6385'
COLLAR='f2e878067441246655756f9cf9d119cbaee48e37c49a4e325f1a348112e8e7fd'
MID='4f4ad6e500484656005eb6d1469e23811809d998aad60114fa848430e92aa454'
GUARD='746cf10666d7d1352bf17354eeb64bbbe750d5efcb0a3cb3582cc2288ab660b1'
FOOT='9a5d4645dd3bfc9dea4fc4392ceb1e53026ea4bd1c9d40959e437537f4ff96e2'
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE,'exact source identity');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source cache');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'exact source proof pin');return json.loads(p.read_bytes())
 tr=proof(D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json',TRANSPORT);cl=proof(D/'Ginkgo-Dec28-Actual-Direct-Midpoint-Collar-Contacts-Source.json',COLLAR);mid=proof(a.keys/'receipt.json',MID);need(sha(a.keys/'guard.json')==GUARD and mid['actual_exact_regenerated_topology'] and not mid['actual_dormant_structure_held'],'actual exact direct source midpoint evaluator');foot=proof(D/'Ginkgo-Dec28-Actual-Fan59662-Growth-Bound-Foot-Source.json',FOOT);need(not foot['actual_held'],'actual previous measured foot ratio at three source mothers');ratio=foot['actual_physical_source_ratio'];need(tr['actual_scoped_growth_structure_qualified'] and not cl['actual_held_new_crossings'],'actual transported later growth and collar source')
 p0=proof(G/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 p1=proof(G/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 p2=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json','d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a')
 p3=proof(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d')
 final=proof(D/'Ginkgo-Dec28-Actual-Young236-Final-Leader-Dormant29-Fan9-Source-Clearance.json','8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca')
 axil=proof(D/'Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source-v2.json','d1c1560a003b7134978929575fb54bb4cbf6a90aa028e8461ee76205b5f149d2')
 older=proof(D/'Ginkgo-Dec28-Actual-Older345-Primary-Extension-Sites-Source.json','fd45a2261524c60e4d110e7949be673fccad06c8eb789218c2fd80fc01057ea1')
 need(final['actual_all28_static_source_qualified'] and not axil['held_axes'] and not older['actual_held_actor_ids'],'actual prior qualified target rows')
 L,_=read('Original-Organ-Rows.json');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');rows={r['index']:r for r in L};o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4')
 patch={int(k):v for k,v in p0['actual_source_candidate_angle_patch'].items()};fixed={r['id']:r['actual_selected_matrix']for r in p1['actual_rows']};fixed.update({r['id']:r['actual_selected_matrix']for r in p3['actual_rows']});fixed[9]=final['actual_single_source_fan9']['actual_selected_pose']['matrix']
 old28={r['index']for r in p0['actual_source_visible_actor_rows']}|{59665};need(len(old28)==28,'actual earlier physical original actor IDs')
 newax={r['actual_source_new_actor']['index']:(r['actual_source_new_actor'],np.asarray(r['actual_candidate_matrix']))for r in axil['actual_proposed_real_axillary_sites']}
 oldlater={r['source_actor']['index']:(r['source_actor'],np.asarray(r['actual_candidate_matrix']))for r in older['actual_new_proposed_active_actor_rows']}
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','actual original Ginkgo donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC
 c=SPEC['ginkgo'];duration=.017110000000000007;reports=[]
 def display(r,V,age,young):
  if r['age']>age:return 0.
  gate=smooth((age-r['age'])/(duration if young and r['spur']!=-1 else .071))
  if r['spur']==-1:gate*=1-smooth((age-.30)/.20)
  else:gate*=smooth((V[r['host'],2]-.055)/.120)
  return float(r['scale']*gate*smooth((.5-c['flush']-r['phase']*c['flush_spread'])/.068))
 for age in (.263,.3175):
  rec=next(r for r in mid['actual_midpoint_rows']if r['age']==age);p=a.keys/rec['actual_corrected_key'];need(sha(p)==rec['actual_corrected_key_sha256'],'actual exact transported source')
  V=np.fromfile(p,'<f4').reshape(-1,3);A={};target=set();st=[]
  for i,r in rows.items():
   isearly=r['branch'] in (8,9,10,11);w=display(r,V,age,isearly)
   if w<=.018:continue
   M=np.asarray(fixed[i])if i in fixed else euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']]))
   A[i]=(r,w,M)
   if i in old28 or isearly:target.add(i);st.append({'source_id':i,'actual_weight':w,'source_birth':r['age'],'source_host':r['host'],'actual_matrix':M.tolist(),'origin':'original existing juvenile source row'})
  for origin,B in (('new exact V4 real axillary site',newax),('new actual later source primary extension',oldlater)):
   for i,(r,M)in B.items():
    w=display(r,V,age,True)
    if w<=.018:continue
    A[i]=(r,w,M);target.add(i);st.append({'source_id':i,'actual_weight':w,'source_birth':r['age'],'source_host':r['host'],'actual_matrix':M.tolist(),'origin':origin})
  need(set(newax)<=target and old28<=target,'actual original juvenile and four axillary rows maintained in early transition')
  # Existing physical source foot ratio law, actual midpoint material radius.
  r,w,M=A[59662];q=md['axes'][r['branch']];k=md['offset'][r['branch']];ring=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);kr=int(np.argwhere(ring==r['host'])[0,0]);vv=V[ring[kr][ring[kr]>=0]].astype(float);hostrad=float(np.median(np.linalg.norm(vv-vv.mean(0),axis=1)))
  vv,ff,rr=lamina('ginkgo',r['variant']);vv=np.asarray(vv,float);ii=np.unique([i for f0,m0 in zip(ff,rr)if m0==1 for i in f0]);footidx=ii[np.abs(vv[ii,1])<1e-12];radius=float(np.max(np.linalg.norm(vv[footidx][:,[0,2]],axis=1)));scale=min(1.,ratio*hostrad/(radius*w));need(len(footidx)==5,'actual five rooted donor foot rows');vv[footidx[:,None],[0,2]]*=scale
  def custom_lamina(kind,var):need(kind=='ginkgo'and var==r['variant'],'actual exact target donor');return vv.tolist(),ff,rr
  lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);need(len(ids)<40000,'bounded actual younger source, not mature');faces={i:f[o[i]:o[i+1]]for i in ids};checks=[]
  for diag in (0,1):
   S,F=triangulate([faces[i]for i in ids],ids,diag);_,F,T=valid(V,S,F);actors={i:leafgeom(r0,V,w0,M0,custom_lamina if i==59662 else lamina,diag)for i,(r0,w0,M0)in A.items()};wood={};peers={};ex=0;checked=set()
   for i in sorted(target):
    x=actors[i];l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);h,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);ex+=e
    if h:wood[i]=sorted(h)
    for k,y in actors.items():
     if i==k:continue
     pair=tuple(sorted((i,k)))
     if pair in checked:continue
     checked.add(pair);pp=peer_contacts(x,y)
     if pp:peers[str(pair)]=sorted(pp)
   checks.append({'diag':diag,'actual_target_wood_held':wood,'actual_target_peer_held':peers,'actual_proximal_intentional_hits':ex,'actual_wood_triangles':len(T),'actual_target_peer_pair_count':len(checked)})
  reports.append({'age':age,'actual_transport_key_sha256':rec['actual_corrected_key_sha256'],'actual_total_active_leaf_rows':len(A),'actual_59662_foot_ratio':ratio,'actual_59662_host_radius_m':hostrad,'actual_59662_foot_world_radius_m':radius*w*scale,'actual_59662_foot_scale':scale,'actual_target_actor_count':len(target),'actual_target_actor_states':st,'actual_physical_source_checks':checks})
 held=any(c['actual_target_wood_held']or c['actual_target_peer_held']for r in reports for c in r['actual_physical_source_checks'])
 out={'schema':'anuxeve.ginkgo.dec28.actual_0263_03175_direct_midpoint_transported_fan_source','actual_transport_source_sha256':TRANSPORT,'actual_collar_source_sha256':COLLAR,'actual_direct_midpoint_receipt_sha256':MID,'actual_new_foot_source_sha256':FOOT,'actual_reports':reports,'actual_held':held,'scope':'Actual earlier 28 original corrected rest poses plus true four new V4 axillary actors retained by original nursery envelope. Existing young primary leaf expansion duration retained. Later true source first-order extension candidates birth-gated. Targets checked against all actual wood and all active visible source leaf peers, both diagonals. Exact independently evaluated two midpoint source positions and actual growing source foot ratio. No full older legacy peer clearance, native, contact between these five age samples or optical acceptance.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,[(r['age'],r['actual_total_active_leaf_rows'],r['actual_target_actor_count'],[(len(x['actual_target_wood_held']),len(x['actual_target_peer_held']))for x in r['actual_physical_source_checks']])for r in reports],flush=True)
if __name__=='__main__':main()
