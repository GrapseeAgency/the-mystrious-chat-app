"""Exact actual V6 .345 material-development static source: 97 active, two explicitly retained impossible old axillary cohorts, 41 scoped physical source targets, 56 peers not globally certified. Real source current wood/material/terrain; no native launch or full lifecycle acceptance."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(S))
from botanical_geometry import lamina
KEY='e9e17fcf5d7b1b179034934d180c3754c8a06fab956bb8e7d2d41b494d026874';AV='9fd57d5d231dfbc3da749d01410fe1e74b359f29f449ae0f66e542bd846ac6d8';BARK='06215a0aa37613c73f79549f1d214f57764fcc5aebb162d6927232f44b0b0ce5';GRASS='852d6e6d5d285f4c355365d7c6f19e9cb9da50324e82547d4b572803ac1d76a2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def source(cache,key,bark):
 j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');av=pin(D/'Ginkgo-Dec28-Actual-V6-Axillary-Material-Availability-Source.json',AV);bm=pin(D/'Ginkgo-Dec28-Actual-V6-0345-Bark-Binding-Source.json',BARK);grass=pin(D/'Ginkgo-Dec28-Actual-V6-0345-Original-Yard-Meadow-Source.json',GRASS);ret=pin(D/'Ginkgo-Dec28-Actual-V6-0345-Retirement-Fan-Source.json','0f41f1fe54bdf6514a31f4c1c004e83868395b5df0cee3f5c0b61eec1f80c19e');foot=pin(D/'Ginkgo-Dec28-Actual-Fan59662-Growth-Bound-Foot-Source.json','9a5d4645dd3bfc9dea4fc4392ceb1e53026ea4bd1c9d40959e437537f4ff96e2')
 need(sha(key)==KEY==av['actual_v6_geometry_sha256']==bm['actual_v6_source_key_sha256']==grass['actual_corrected_wood_sha256'] and bm['actual_visible_source_rows']==bm['actual_bound_visible_rows']==32926 and len(grass['source_grass_rows'])==2444,'actual rooted V6 material and meadow source');need(sha(S/'botanical_geometry.py')==j['original_stock_source_sha256']['botanical_geometry.py'],'exact prior source donor')
 def read(n,t):p=cache/n;need(sha(p)==j['members'][n]['sha256'],'actual topology source');return np.fromfile(p,t)
 V=np.fromfile(key,'<f4').reshape(-1,3);off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4')
 fields={}
 for n,h in bm['members'].items():
  p=bark/n;need(sha(p)==h['sha256'] and p.stat().st_size==h['bytes'],'actual physical source material field');fields[n]=np.fromfile(p,'<f4')
 bfields={'source_axial_direction':fields['Flow.f32le'].reshape(-1,3),'source_axis_birth':fields['AxisBirth.f32le'],'physical_root_site':fields['RootSite.f32le'],'source_axis_order':fields['SourceOrder.f32le'],'source_grain_projector_diag':fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),'source_grain_projector_offdiag':fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3)}
 bm0=pin(cache.parent/'ginkgo-dec28-young236-bark-fields-final-wider-leader-v2'/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json','0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d')
 for k in ('native_young_bark_palette','native_proposed_millimetric_relief_m','native_proposed_oriented_pigment_cross_scale_m_inv','native_proposed_oriented_pigment_along_scale_m_inv'):bm[k]=bm0[k]
 bm['actual_visible_material_rows']=bm['actual_visible_source_rows']
 leaves=[];colors={};report=[]
 for q in av['actual_0345_display_source_rows']:
  i=q['source_id'];r={'index':i,'host':q['source_host'],'age':q['source_birth'],'phase':q['source_phase'],'scale':q['source_scale'],'branch':q['source_branch'],'variant':q['source_variant'],'spur':q['source_spur']};w=q['actual_display'];M=np.asarray(q['actual_source_rest']);v,ff,rm=lamina('ginkgo',r['variant']);v=np.asarray(v,float).copy()
  if i==59662:v[[265,266,267,268,269]]=np.asarray(next(x for x in foot['actual_three_mother_rows']if x['age']==.345)['actual_foot_local_rows'])
  need(dig(v,'<f8')==q['actual_source_donor_sha256']and dig(v*w@M.T+V[r['host']])==q['actual_source_world_sha256'],'exact retained original source body/seat/rest')
  if 'actual_fullsize_retirement_pigment_linear_by_role'in q:colors[i]=q['actual_fullsize_retirement_pigment_linear_by_role']
  leaves.append((r,w,M,v,ff,rm,q['actual_scoped_physical_target']));report.append({'source_id':i,'source_host':r['host'],'source_rest_matrix':M.tolist(),'source_unchanged_body_sha256':dig(v,'<f8'),'actual_source_world_sha256':q['actual_source_world_sha256'],'actual_source_weight':w,'actual_physical_scoped_target':q['actual_scoped_physical_target']})
 held=[x['actual_immutable_prior_actor']['source_id']for x in av['actual_0345_unavailable_original_actor_records']];need(held==[83130,83131] and len(leaves)==97 and len(colors)==12 and sum(x[-1]for x in leaves)==41 and not set(held)&{x[0]['index']for x in leaves},'actual finite material source subset; explicit retained unavailable actor IDs')
 manifest={'schema':'anuxeve.ginkgo.dec28.actual_v6_0345_native_subset_source_composition','actual_source_geometry_sha256':KEY,'actual_original_retained_source_actor_count':99,'actual_source_display_actor_count':len(leaves),'actual_held_internode_unavailable_actor_ids':held,'actual_scope_physically_source_checked_target_count':41,'actual_other_peer_not_globally_certified_count':56,'actual_fullsize_retirement_pigment_count':len(colors),'actual_source_bark_manifest_sha256':BARK,'actual_source_grass_manifest_sha256':GRASS,'actual_source_material_availability_sha256':AV,'actual_source_material_field_hashes':{k:dig(v)for k,v in bfields.items()},'actual_source_topology_hashes':{'off':dig(off,'<i4'),'flat':dig(flat,'<i4'),'roles':dig(roles,'<i4')},'actual_source_fan_rows':report,'scope':'Actual V6 .345 source static 97 visible material-supported subset; two early unavailable old actors fully retained in source but non-display, 41 scoped physical targets and 56 other peers not globally qualified, earlier/later/continuous/whole collision and realistic art not certified.'}
 return (V,off,flat,roles,bfields,bm,grass,leaves),manifest,colors
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source manifest');_,r,_=source(a.cache,a.key,a.bark);a.out.open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
