"""Exact source composition for actual larger Ginkgo .345 summer; 99 actual visible fan actors, 43 scoped clearance targets, 56 peers not globally certified. Original cultivar source anatomy and birth, source geometry identities retained. No native."""
import argparse,json,sys,hashlib,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-tagged-shoot-anatomy-v1';sys.path.insert(0,str(G));sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
KEY='58c1d8868db59ccfeff251c584fcb611bdadb09a85e582a2b77afb1e914fabb5';FAN='a95677a981a1bdd94ecb6a585e9db1f008bc4ce0fc88e4c08c42b507ca583322';FOOT='9a5d4645dd3bfc9dea4fc4392ceb1e53026ea4bd1c9d40959e437537f4ff96e2';COLLAR='6f53db89f38113fb4fd9e3108c40e2ac299edf9921ec772f6e577a173276ea14';BARK='04b55bbc0713eb5f308e10786c381ce514c80c3f658a83790b5a80e0bb148007';MEADOW='a4dca2b01eac9bfc2b9e27bedd1afd54c7fab620433755a23cb8de39ef4a6944';AGE=.345

def dig(a,t='<f4'):return hashlib.sha256(np.ascontiguousarray(a,dtype=t).tobytes()).hexdigest()
def exact(p,h):need(sha(p)==h,'exact actual source '+p.name);return json.loads(p.read_bytes())
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def compose(cache,key,bark):
 stock=exact(cache/'Reconstructed-Cambial-Source-Cache.json',BASE);need(sha(key)==KEY,'exact current geometry')
 def read(n,t=None):
  p=cache/n;r=stock['members'][n];need(sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],'exact original source member');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 def src(p,h):return exact(D/p,h)
 hold=src('Ginkgo-Dec28-Actual-0290-0345-Transported-Fan-Development-Source.json',FAN);foot=src('Ginkgo-Dec28-Actual-Fan59662-Growth-Bound-Foot-Source.json',FOOT);cl=src('Ginkgo-Dec28-Actual-Transported-Young-Collar-Contacts-Source.json',COLLAR)
 pr=next(r for r in hold['actual_reports']if r['age']==AGE);ft=next(r for r in foot['actual_three_mother_rows']if r['age']==AGE)
 need(pr['actual_transport_key_sha256']==ft['actual_source_key_sha256']==KEY and not cl['actual_held_new_crossings'] and all(not q['actual_target_wood_held']and not q['actual_target_peer_held']for q in pr['actual_physical_source_checks'])and all(not q['target_wood_held']and not q['target_peer_held']for q in ft['actual_source_checks']),'actual 43 targets and exact single physical foot proof, no global claim')
 original_foot=src('Ginkgo-Dec28-Actual-0290-Transported-Fan59662-Physical-Foot-Source.json','169d089338308c1aa4bf6e242a36802779bd98da5c5379e38de1befd6b281776')
 axil=src('Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source-v2.json','d1c1560a003b7134978929575fb54bb4cbf6a90aa028e8461ee76205b5f149d2');older=src('Ginkgo-Dec28-Actual-Older345-Primary-Extension-Sites-Source.json','fd45a2261524c60e4d110e7949be673fccad06c8eb789218c2fd80fc01057ea1')
 L,_=read('Original-Organ-Rows.json');rows={r['index']:r for r in L};rows.update({r['actual_source_new_actor']['index']:r['actual_source_new_actor']for r in axil['actual_proposed_real_axillary_sites']});rows.update({r['source_actor']['index']:r['source_actor']for r in older['actual_new_proposed_active_actor_rows']})
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(STOCK/n)==stock['original_stock_source_sha256'][n],'actual original donor and palette')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo']
 V=np.fromfile(key,'<f4').reshape(-1,3);off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4');need(len(V)==529990 and len(roles)==572844,'exact original topology')
 A={};target=set();
 for i,r in rows.items():
  if r['age']>AGE:continue
  gate=(1-smooth((AGE-.30)/.20))*smooth((AGE-r['age'])/.071) if r['spur']==-1 else smooth((AGE-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
  w=float(r['scale']*gate*smooth((.5-c['flush']-r['phase']*c['flush_spread'])/.068))
  if w>.018:A[i]=(r,w,euler(r['tilt'],r['roll'],r['spin']))
 for st in pr['actual_target_actor_states']:
  i=st['source_id'];r=rows[i];need(r['host']==st['source_host']and r['age']==st['source_birth'],'exact actual original target material seat/clock');A[i]=(r,st['actual_weight'],np.asarray(st['actual_matrix']));target.add(i)
 need(len(A)==99 and len(target)==43,'actual original physical proof roster')
 leaves=[]
 for i,(r,w,M) in sorted(A.items()):
  v0,f0,rm=lamina('ginkgo',r['variant']);v=np.asarray(v0,float)
  if i==59662:
   ids=original_foot['actual_changed_original_foot_vertices'];need(len(ids)==5 and w==ft['actual_source_display_weight'],'actual foot and old size');v[ids]=np.asarray(ft['actual_foot_local_rows']);need(np.array_equal(v[np.setdiff1d(np.arange(len(v)),ids)],np.asarray(v0)[np.setdiff1d(np.arange(len(v)),ids)]),'all other donor rows exact')
  leaves.append((r,w,M,v,f0,rm,i in target))
 bm=src('Ginkgo-Dec28-Actual-0345-Larger-Bark-Metrics-Source-Manifest.json',BARK);need(bm['actual_source_key_sha256']==KEY and bm['actual_bound_visible_material_rows']==bm['actual_visible_material_rows']==30506,'actual current bark field complete')
 fields={}
 for n,q in bm['members'].items():
  p=bark/n;need(sha(p)==q['sha256'] and p.stat().st_size==q['bytes'],'exact current geometry material field');fields[n]=np.fromfile(p,'<f4')
 bfields={'source_axial_direction':fields['Flow.f32le'].reshape(-1,3),'source_axis_birth':fields['AxisBirth.f32le'],'physical_root_site':fields['RootSite.f32le'],'source_axis_order':fields['SourceOrder.f32le'],'source_grain_projector_diag':fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),'source_grain_projector_offdiag':fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3)}
 grass=src('Ginkgo-Dec28-Actual-0345-Original-Yard-Meadow-Source.json',MEADOW);need(grass['actual_corrected_wood_sha256']==KEY and len(grass['source_grass_rows'])==2444,'actual stage original meadow')
 # Original species cortex palette source: use original four Ginkgo tones from qualified .236 rather than Sweetgum colours.
 bm0=exact(cache.parent/'ginkgo-dec28-young236-bark-fields-final-wider-leader-v2'/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json','0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d')
 for k in ('native_young_bark_palette','native_proposed_millimetric_relief_m','native_proposed_oriented_pigment_cross_scale_m_inv','native_proposed_oriented_pigment_along_scale_m_inv'):bm[k]=bm0[k]
 return V,off,flat,roles,bfields,bm,grass,leaves

def manifest(V,off,flat,roles,bfields,bm,grass,leaves):
 a=[]
 for r,w,M,v,ff,rm,qualified in leaves:
  P=np.asarray(v*w@M.T+V[r['host']],dtype='<f4');a.append({'source_id':r['index'],'source_branch':r['branch'],'source_host':r['host'],'source_birth':r['age'],'source_phase':r['phase'],'source_scale':r['scale'],'source_variant':r['variant'],'source_spur':r['spur'],'actual_display':w,'actual_source_rest':M.tolist(),'actual_source_donor_sha256':dig(v,'<f8'),'actual_source_donor_face_count':len(ff),'actual_source_world_sha256':dig(P),'actual_world_exact_float32_bounds_m':[P.min(0).tolist(),P.max(0).tolist()],'actual_scoped_physical_target':qualified})
 return {'schema':'anuxeve.ginkgo.dec28.actual_0345_larger_native_source_composition','actual_current_source_geometry_sha256':dig(V),'actual_face_offsets_sha256':dig(off,'<i4'),'actual_face_indices_sha256':dig(flat,'<i4'),'actual_material_roles_sha256':dig(roles,'<i4'),'actual_current_bark_source_sha256':BARK,'actual_current_meadow_source_sha256':MEADOW,'actual_current_source_fields_sha256':{k:dig(v)for k,v in bfields.items()},'actual_visible_leaf_count':len(a),'actual_scoped_physical_target_count':sum(q['actual_scoped_physical_target']for q in a),'actual_other_source_peers_not_globally_certified':sum(not q['actual_scoped_physical_target']for q in a),'actual_leaf_actor_rows':a,'actual_meadow_source_blades':len(grass['source_grass_rows']),'scope':'Actual larger .345 tree; source exact original geometry/99 visible fan actors incl 43 scoped source physical targets, 56 other source peers not globally certified. Old collar residual counts preserved. Exact source float32 world bounds. No native/full lifecycle/production.'}

def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'distinct fresh source receipt');j=manifest(*compose(a.cache,a.key,a.bark));a.out.open('x').write(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),j['actual_visible_leaf_count'],j['actual_scoped_physical_target_count'],flush=True)
if __name__=='__main__':main()
