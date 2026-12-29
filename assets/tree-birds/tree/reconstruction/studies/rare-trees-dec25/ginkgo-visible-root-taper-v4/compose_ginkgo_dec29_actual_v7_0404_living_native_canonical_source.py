"""Standalone actual V7 .404 combined root/taper/terminal cap source, native
author inputs without scientific replay libraries. All 306 true source actors
retained, 41 scoped contacts passed, broader source remains held.
"""
import argparse,json,hashlib,sys,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(S))
from botanical_geometry import lamina
KEY='dc29963dd040a7ecc4b43fdeea7f70ba4082c6ad552a16f784a401571b961636'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual source '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def source(cache,key,bark):
 j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');cr=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json','38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710');bm=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Bark-Binding-Source.json','ca514e9fdffd829d76dc2939b330d8f604ed36f1ca1384d963d7e82b7a702272');grass=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Yard-Meadow-Source.json','d22755a44e382f4383a7839aa0f26f56111ecd0b0079f3f912dc36c396ccc9f2');ap=pin(D/'Ginkgo-Dec29-Actual-V7-Living-Terminal-Cap-Source.json','fc37f42193815487bc0d3dc2bc187af3c6c33c518bf8e42828dbf9e64995c7c8');prior=pin(D/'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json','ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1')
 need(sha(key)==KEY==cr['actual_combined_geometry_sha256']==bm['actual_v6_source_key_sha256']==grass['actual_corrected_wood_sha256'] and not cr['actual_held_rows'] and not ap['actual_held_candidates'],'actual checked root/taper/crown source and terminal cap candidate')
 need(sha(S/'botanical_geometry.py')==j['original_stock_source_sha256']['botanical_geometry.py'],'actual original source donor')
 def read(n,t):p=cache/n;need(sha(p)==j['members'][n]['sha256'],'exact topology source');return np.fromfile(p,t)
 V=np.fromfile(key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4')
 cap=next(q for q in ap['actual_candidate_state_rows']if q['actual_age']==.404 and q['actual_candidate_state']=='living_meristem');r=np.asarray(cap['actual_source_unchanged_terminal_ring_vertex_ids'],np.int32);i=cap['actual_source_cap_face_id_held_for_replacement'];need(np.array_equal(f[o[i]:o[i+1]],r)and roles[i]==0,'actual original terminal aperture exact')
 extra=np.asarray(cap['actual_new_vertices_m'],'<f4');need(dig(np.vstack((V[r],extra)))==cap['actual_candidate_patch_sha256'],'exact qualified original graft and same current material ring')
 nb=len(V);V=np.vstack((V,extra));mapping=np.r_[r,np.arange(nb,len(V),dtype=np.int32)]
 newfaces=[mapping[np.asarray(x,np.int32)]for x in cap['actual_candidate_faces_local']]
 o2=np.r_[0,np.cumsum(np.r_[np.delete(np.diff(o),i),[len(x)for x in newfaces]],dtype=np.int32)]
 f2=np.r_[f[:o[i]],f[o[i+1]:],np.concatenate(newfaces).astype(np.int32)]
 r2=np.r_[np.delete(roles,i),np.zeros(len(newfaces),np.int32)]
 need(len(V)==nb+211 and len(o2)==len(o)+251 and np.array_equal(f2[:o[i]],f[:o[i]])and np.array_equal(f2[o[i]:len(f)-len(r)],f[o[i+1]:]),'only one flat original cap replaced, every earlier/later other face exact')
 bounds=np.asarray([x['actual_world_bounds_m']for x in cr['actual_original_source_actor_rows']]);caplo=V[mapping].min(0);caphi=V[mapping].max(0);need(not np.any(np.all((bounds[:,0]<=caphi+1e-9)&(bounds[:,1]>=caplo-1e-9),axis=1)),'actual new living cap bounds disjoint from every active original source fan')
 fields={}
 tangent=np.asarray(cap['actual_growth_tangent'],float);P=tangent[:,None]*tangent[None,:]
 for n,h in bm['members'].items():
  p=bark/n;need(sha(p)==h['sha256'] and p.stat().st_size==h['bytes'],'actual current V7 material field');fields[n]=np.fromfile(p,'<f4')
 bfields={'source_axial_direction':np.vstack((fields['Flow.f32le'].reshape(-1,3),np.tile(tangent,(len(extra),1)))).astype('<f4'),'source_axis_birth':np.r_[fields['AxisBirth.f32le'],np.zeros(len(extra),'<f4')],'physical_root_site':np.r_[fields['RootSite.f32le'],np.zeros(len(extra),'<f4')],'source_axis_order':np.r_[fields['SourceOrder.f32le'],np.zeros(len(extra),'<f4')],'source_grain_projector_diag':np.vstack((fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),np.tile(np.diag(P),(len(extra),1)))).astype('<f4'),'source_grain_projector_offdiag':np.vstack((fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3),np.tile([P[0,1],P[0,2],P[1,2]],(len(extra),1)))).astype('<f4')}
 bm0=pin(cache.parent/'ginkgo-dec28-young236-bark-fields-final-wider-leader-v2'/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json','0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d')
 for k in ('native_young_bark_palette','native_proposed_millimetric_relief_m','native_proposed_oriented_pigment_cross_scale_m_inv','native_proposed_oriented_pigment_along_scale_m_inv'):bm[k]=bm0[k]
 bm['actual_visible_material_rows']=bm['actual_visible_source_rows']+len(extra)
 leaves=[];colors={};report=[]
 for q in cr['actual_original_source_actor_rows']:
  r=q['actual_original_source_actor'];i=r['index'];w=q['actual_source_display_weight'];M=np.asarray(q['actual_source_rest_matrix']);v,ff,rm=lamina('ginkgo',r['variant']);v=np.asarray(v,float).copy()
  if str(i) in prior['actual_only_special_corrected_donor_rows']:
   special=prior['actual_only_special_corrected_donor_rows'][str(i)];v[special['source_rows']]=special['actual_original_donor_vertices']
  need(dig(v,'<f8')==q['actual_source_donor_sha256'] and dig(v*w@M.T+V[r['host']])==q['actual_world_sha256'],'exact prior material, donor and actual new combined leaf world')
  if q['actual_source_pigment'] is not None:colors[i]=q['actual_source_pigment']
  leaves.append((r,w,M,v,ff,rm,q['actual_scoped_physical_target']));report.append({'source_id':i,'source_host':r['host'],'actual_world_sha256':q['actual_world_sha256'],'actual_scope':q['actual_scoped_physical_target']})
 need(len(leaves)==306 and len(colors)==12 and sum(x[-1]for x in leaves)==41,'exact actual source scope')
 # Full source camera fit, preserve prior direction, explicit vertical
 # sensor fit and full tree/leaf bounds. Do not crop real large branches.
 direction=np.array([2.8,-3.6,.55]);direction/=np.linalg.norm(direction);right=np.cross(-direction,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-direction);lens=52.;sensor_h=36.;aspect=360/540;tv=sensor_h/(2*lens);th=tv*aspect;fraction=.88
 corners=np.array([[q[k,i]for i,k in enumerate(bits)]for q in bounds for bits in itertools.product((0,1),repeat=3)]);X=np.vstack((V,corners));center=(X.min(0)+X.max(0))*.5;R=X-center;x=R@right;y=R@up;z=R@direction;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));loc=center+dist*direction;depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.min(depth)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'complete actual source tree fits corrected camera')
 camera={'actual_camera_location_m':loc.tolist(),'actual_camera_target_m':center.tolist(),'actual_lens_mm':lens,'actual_sensor_height_mm':sensor_h,'actual_sensor_fit':'VERTICAL','actual_normalized_screen_bounds_conservative_ppb':[np.floor(ndc.min(0)*1e9-1.e-6).astype(np.int64).tolist(),np.ceil(ndc.max(0)*1e9+1.e-6).astype(np.int64).tolist()],'actual_normalized_screen_bound_unit':1e-9}
 manifest={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_living_native_canonical_source','actual_previous_combined_wood_sha256':KEY,'actual_current_wood_sha256':dig(V),'actual_current_source_topology_hashes':{'off':dig(o2,'<i4'),'flat':dig(f2,'<i4'),'roles':dig(r2,'<i4')},'actual_current_source_material_field_hashes':{k:dig(x)for k,x in bfields.items()},'actual_original_cap_face_id_replaced':3336,'actual_current_cap_new_material_vertex_count':211,'actual_current_cap_new_face_count':252,'actual_original_source_visible_actor_count':306,'actual_scoped_physical_target_count':41,'actual_other_source_peers_not_global_count':265,'actual_current_grass_blade_count':len(grass['source_grass_rows']),'actual_current_bark_material_rows':bm['actual_visible_material_rows'],'actual_source_original_hold_ids':[83130,83131],'actual_current_camera':camera,'actual_current_source_actor_rows':report,'scope':'Actual V7 .404 root/taper source and qualified living terminal cap with complete actual original visible crown, original donor/rest/clocks, full tree camera, exact 41 scoped physical source targets. No V7 branch-length candidate integrated, physical thick shell remains separate, broader/continuous/whole crown and native artistic acceptance held.'}
 return (V,o2,f2,r2,bfields,bm,grass,leaves),manifest,colors
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh bounded native source manifest');_,q,_=source(a.cache,a.key,a.bark);a.out.open('x').write(json.dumps(q,indent=2,sort_keys=True)+'\n');print(sha(a.out),q['actual_current_wood_sha256'],flush=True)
if __name__=='__main__':main()
