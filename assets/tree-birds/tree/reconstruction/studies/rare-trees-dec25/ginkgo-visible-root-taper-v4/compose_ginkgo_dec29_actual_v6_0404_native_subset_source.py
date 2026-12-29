"""Exact actual V6 .404 material-development static source: 306 active, two explicitly retained impossible old axillary cohorts, 41 scoped physical source targets, 265 peers not globally certified. Real source current wood/material/terrain; no native launch or full lifecycle acceptance."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(S))
from botanical_geometry import lamina
KEY='1c11f9a945fbc89ebc31aee4b1b170fb7045cdce0fef0cfba3982a814ff92d4a';AV='535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d';BARK='1cdde62c90a4235c67a4fd9aaa129bf6da9913a5095e83a8cfce89f1db58af60';GRASS='57abc6808e45c42e5ec4e84b8d027cf5d4387fe25e57e4cf3cf81777a625af50'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def source(cache,key,bark):
 j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');av=pin(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json',AV)['actual_later_age_rows'][0];bm=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Bark-Binding-Source.json',BARK);grass=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Original-Yard-Meadow-Source.json',GRASS);p=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Primary-Crown-Contacts.json','4b7e0aa37413799a24c6808999491c676229704dcfc4ddc9cb7b107f49872291');q=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Remaining-Scoped-Crown-Contacts.json','962c0547b8b930288f4068f4c1d0bf8833cd09aad4fa54337a2e2fc4e82150a2');need(not p['actual_holds'] and not q['actual_holds'] and p['actual_v6_geometry_sha256']==q['actual_v6_geometry_sha256']==KEY,'all specific prior actual physical source checks passed');qualified=set(p['actual_scope_target_ids'])|set(q['actual_scope_target_ids']);need(len(qualified)==41,'actual 41 qualified targets')
 need(sha(key)==KEY==av['actual_v6_geometry_sha256']==bm['actual_v6_source_key_sha256']==grass['actual_corrected_wood_sha256'] and bm['actual_visible_source_rows']==bm['actual_bound_visible_rows']==37018 and len(grass['source_grass_rows'])==2428,'actual rooted V6 material and meadow source');need(sha(S/'botanical_geometry.py')==j['original_stock_source_sha256']['botanical_geometry.py'],'exact prior source donor')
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
 from compose_ginkgo_dec28_actual_0404_0460_later_fan_source import compose
 _,_,_,A,_,_=compose(cache,cache.parent/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound.f32le',.404)
 for q in av['actual_current_source_rows']:
  i=q['source_id'];r,w,_,v,ff,rm,_,_=A[i];r=dict(r,host=q['source_host']);M=np.asarray(q['actual_source_rest_matrix']);need(w==q['source_display_weight'],'same original leaf weight')
  # Exact donor already replayed, including original 59662 growth-bound petiole.
  need(dig(v,'<f8')==q['actual_source_donor_sha256']and dig(v*w@M.T+V[r['host']])==q['actual_source_world_sha256'],'exact retained original source body/seat/rest')
  if q['source_pigment'] is not None:colors[i]=q['source_pigment']
  leaves.append((r,w,M,v,ff,rm,i in qualified));report.append({'source_id':i,'source_host':r['host'],'source_rest_matrix':M.tolist(),'source_unchanged_body_sha256':dig(v,'<f8'),'actual_source_world_sha256':q['actual_source_world_sha256'],'actual_source_weight':w,'actual_physical_scoped_target':i in qualified})
 held=[x['actual_immutable_original_actor']['source_id']for x in av['actual_original_held_unavailable_records']];need(held==[83130,83131] and len(leaves)==306 and len(colors)==12 and sum(x[-1]for x in leaves)==41 and not set(held)&{x[0]['index']for x in leaves},'actual retained source subset and explicit material holds')
 manifest={'schema':'anuxeve.ginkgo.dec29.actual_v6_0404_native_subset_source_composition','actual_source_geometry_sha256':KEY,'actual_original_retained_source_actor_count':308,'actual_source_display_actor_count':len(leaves),'actual_held_internode_unavailable_actor_ids':held,'actual_scope_physically_source_checked_target_count':41,'actual_other_peer_not_globally_certified_count':265,'actual_fullsize_retirement_pigment_count':len(colors),'actual_source_bark_manifest_sha256':BARK,'actual_source_grass_manifest_sha256':GRASS,'actual_source_material_availability_sha256':AV,'actual_source_material_field_hashes':{k:dig(v)for k,v in bfields.items()},'actual_source_topology_hashes':{'off':dig(off,'<i4'),'flat':dig(flat,'<i4'),'roles':dig(roles,'<i4')},'actual_source_fan_rows':report,'scope':'Actual V6 .404 source static 306 visible material-supported subset; two early unavailable old actors fully retained in source but non-display, 41 scoped physical targets and 265 other peers not globally qualified, earlier/later/continuous/whole collision and realistic art not certified.'}
 return (V,off,flat,roles,bfields,bm,grass,leaves),manifest,colors
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source manifest');_,r,_=source(a.cache,a.key,a.bark);a.out.open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
