"""Pure source composition for a distinct actual .345 Sweetgum specimen.
Exact V6 dense source topology with prior four explicit triangles,
current actual .345 corrected key and current true geometry-bound bark
fields, source grade and original meadow. 82 actual source-visible actors:
23 target source-checked (12 full-sized retirement, 11 new extension).
Other 59 legacy/existing peers retained exactly as in the target proof;
not globally certified. No native or previous scene recovery.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
from screen_sweetgum_dec28_actual_complete_established_v4_v5_refined_donors import source_rows,source_donor,dig
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
TEMP='53d1bfcb75b997ea4ae26b81337dade3218c06a738bb5b5d195847c83d92e6b1';RET='99391635fe7d1b726caec68b1e824703ca14de73215b19b5c3959a85c3821504'
COLL='3fa08ed52f78d6cdd9d664b98a0c1b44c73aa644922418a23d686de6cd9c6292'
MAIN='3537953bd2bd08b508a2ba7b78213f0491978c89c30060dc449a1100cb043c82'
EXT='85bcc5139f42d2ba5ac9a396f2b4706f8cc3421330d851ab9191997ca85fa07e'
KEY='97146e8b2d8eb19a1b89e6a7d2bbedd933a0c46073de69162fd4eb57bdfa41a2'
BARK='452f2318af51ba1fbb21b1003d9d53b9b8414e68a5c327afaac706a3b1902732'
MEADOW='3ba087167c6e780b15f69d666c5cb3fa0022a7e579f2007a1e2e3a27a34a56e5'
ROOTGRADE='c2b58381a471dd818c35c30473407408a7ae856a009b4922b3a66e5e5aa4c025'
AGE=.345
def smooth(t):t=float(np.clip(t,0,1));return t*t*(3-2*t)
def srgb(c):
 a=np.asarray(c,float)/255.;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).tolist()
def proof(name,h):
 p=D/name;need(sha(p)==h,'exact actual source '+name);return json.loads(p.read_bytes())
def compose(cold,anchor,key,donordir,barkdir):
 temp=proof('Sweetgum-Dec28-Actual-V6-Temporal-Primary-Leaf-Anatomy-Source.json',TEMP);ret=proof('Sweetgum-Dec28-Actual-V6-Main-Cohort-Age-Retirement-Source.json',RET);cl=proof('Sweetgum-Dec28-Actual-V6-Transported-0290-0345-Collar-Contacts-Source.json',COLL);main=proof('Sweetgum-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json',MAIN);ext=proof('Sweetgum-Dec28-Actual-0345-New-Primary-Extension-Contacts-Source.json',EXT);root=proof('Sweetgum-Dec28-Actual-Five-V27-Age-Root-Grade-Source.json',ROOTGRADE)
 c345=next(q for q in cl['actual_older_key_rows']if q['age']==AGE)
 need(all(not r['actual_new_crossing_pairs']for r in c345['checks']) and not main['actual_fullsize_target_held'] and not ext['actual_new_extension_targets_held'] and not root['actual_new_root_tip_or_floating_ring_holds'] and sha(key)==KEY==main['actual_later_geometry_sha256']==ext['actual_later_geometry_sha256'],'actual scoped 23 source target, root and collar clearance')
 _,o,f,expected,manifest,donors,lamina,ex=source_rows(cold,anchor,donordir);V=np.fromfile(key,'<f4').reshape(-1,3);orig={r['index']:r for r,_,_ in expected};targets={r['source_id']:r for r in ret['actual_individual_source_rows']}
 L,_=json.loads((cold/'geometry'/'Original-Organ-Rows.json').read_bytes());rows={r['index']:r for r in L}
 xt=proof('Sweetgum-Dec28-Actual-0345-0404-0460-Primary-Extension-Development-Source.json','55df649db3a3ff79b0866d6a491a19faec2584465f111e411164d8ffa2342df8');rows.update({r['actual_source_actor']['index']:r['actual_source_actor']for r in xt['actual_proposed_source_actor_rows']});rows.update(orig);A={};states={}
 # Actual original source 24 secondary legacy peers with original donor
 # geometry and source weight used by the exact target clearance.
 for r in L:
  if r['age']>AGE or r['branch']==0 or 8<=r['branch']<=14:continue
  w=r['scale']*smooth((AGE-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
  if w>.018:
   v,ff,mm=lamina('sweetgum',r['variant'],False);A[r['index']]=(r,float(w),euler(r['tilt'],r['roll'],r['spin']),np.asarray(v,float),ff,mm,'legacy_original_donor')
 need(len(A)==24,'actual old secondary visible original roster')
 for q in temp['actual_source_actor_rows']:
  i=q['source_id'];st=next(r for r in q['actual_source_states']if r['age']==AGE)
  if not st['visible_source']:continue
  r=rows[i];M=np.asarray(q['actual_stable_rest_matrix'])
  if i in orig:v,ff,mm=source_donor(r,manifest,donors,lamina)
  else:
   data=donors[(False,r['variant'])];v=np.asarray(data['vertices'],float);ff=data['faces'];mm=data['roles']
  need(dig(v)==q['actual_source_refined_donor_sha256'],'actual source donor body')
  w=st['actual_display_weight'];origin='retained_refined_direct_donor'
  if i in targets:
   rr=next(v0 for v0 in targets[i]['actual_source_age_states']if v0['age']==AGE);need(rr['source_age_state']=='age_senescing','actual main source full-sized senescing state');w=rr['source_physical_size'];states[i]=rr;origin='qualified_fullsize_main'
   need(dig(np.asarray(v)*w@M.T+V[r['host']],'<f4')==rr['actual_attached_world_sha256'],'actual exact full-size source world actor')
  else:
   need(dig(np.asarray(v)*w@M.T+V[r['host']],'<f4')==st['actual_world_vertex_sha256'],'actual exact temporal source world actor')
   if i in ext['actual_new_source_actor_ids']:origin='qualified_new_extension'
  A[i]=(r,w,M,v,ff,mm,origin)
 need(len(A)==82 and len(states)==12 and sum(r[-1]=='qualified_new_extension'for r in A.values())==11,'actual source-visible roster and scoped physical target count')
 # Exact original source topology and V6 four already explicit splits.
 roles=np.fromfile(cold/'geometry'/'Face-Material-Roles.i32le','<i4')
 override={r['actual_original_source_face_id']:r for r in ex['actual_exact_four_source_quad_overrides']};need(set(override)=={7858,7859,9043,9044},'actual V6 four explicit faces')
 faces=[];mat=[];fid=[]
 for i,k in enumerate(roles):
  q=f[o[i]:o[i+1]]
  if i in override:
   r=override[i];need(q.tolist()==r['actual_original_source_vertices']and int(k)==r['actual_material_role'],'same original face boundary/role')
   for t in r['actual_explicit_native_triangles']:faces.append(t);mat.append(k);fid.append(i)
  else:faces.append(q);mat.append(k);fid.append(i)
 of=np.r_[0,np.cumsum([len(q)for q in faces],dtype=np.int32)];flat=np.concatenate(faces).astype(np.int32);mat=np.asarray(mat,np.int32);fid=np.asarray(fid,np.int32)
 need(len(mat)==308413 and len(flat)==len(f)+8,'actual original source topology and four explicit split faces')
 # Exact original material-site mask independent of age.
 md=json.loads((cold/'geometry'/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(cold/'geometry'/'Dense-Vertex-Map.i32le','<i4');mask=np.zeros(len(V),np.float32)
 for q in md['axes'][:8]:
  if q['order']!=-1:continue
  ids=np.r_[d[md['offset'][q['id']]:md['offset'][q['id']]+q['rings']*q['sides']],*[d[x:x+q['sides']]for x in md['collar_offsets'][q['id']]]];mask[ids[ids>=0]]=1.
 q=md['axes'][0];k=md['offset'][0]
 for i,w in enumerate((1.,.88,.58,.25)):
  ids=d[k+i*q['sides']:k+(i+1)*q['sides']];mask[ids[ids>=0]]=w
 need(int((mask>0).sum())==1621,'actual same original root material mask')
 bm=proof('Sweetgum-Dec28-Actual-0345-Larger-Bark-Metrics-Source-Manifest.json',BARK);need(bm['actual_source_key_sha256']==KEY and bm['actual_bound_visible_material_rows']==bm['actual_visible_material_rows']==28005,'actual complete visible current bark metric field')
 fields={}
 for n,r in bm['members'].items():
  p=barkdir/n;need(sha(p)==r['sha256']and p.stat().st_size==r['bytes'],'actual current bark field member');fields[n]=np.fromfile(p,'<f4')
 bfields={'source_axial_direction':fields['Flow.f32le'].reshape(-1,3),'source_birth_age':fields['Birth.f32le'],'source_grain_projector_diag':fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),'source_grain_projector_offdiag':fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3),'physical_root_site':mask}
 grass=proof('Sweetgum-Dec28-Actual-0345-Original-Yard-Meadow-Source.json',MEADOW);need(grass['actual_corrected_wood_sha256']==KEY and len(grass['source_grass_rows'])==2469 and grass['actual_min_conservative_root_clearance_m']>0,'actual original-stage root clear meadow')
 from botanical_presets import SPEC;c=SPEC['sweetgum'];actors=[]
 for i,(r,w,M,v,ff,mm,origin)in sorted(A.items()):
  if i in states:colors=states[i]['source_pigment_linear_by_role']
  else:
   greens=c['leaf_green'][r['variant']];cols=[greens,(109,98,56),tuple(round(x*.83+y*.17)for x,y in zip(greens,(162,179,91)))];colors=[srgb(q)for q in cols]
  actors.append({'row':r,'weight':w,'matrix':M,'vertices':np.asarray(v,float),'faces':ff,'roles':mm,'color_linear':colors,'origin':origin,'physical_target':origin.startswith('qualified_')})
 return V,of,flat,mat,fid,bfields,grass,actors
def manifest(V,off,flat,mat,fid,bfields,grass,actors):
 rows=[]
 for a in actors:
  r=a['row'];v=a['vertices'];w=a['weight'];M=a['matrix'];P=v*w@M.T+V[r['host']]
  rows.append({'source_id':r['index'],'source_branch':r['branch'],'source_host':r['host'],'source_birth':r['age'],'source_phase':r['phase'],'source_scale':r['scale'],'actual_display_scale':w,'actual_rest_matrix':M.tolist(),'actual_source_donor_coords_sha256':dig(v),'actual_source_donor_vertices':len(v),'actual_source_donor_faces':len(a['faces']),'actual_source_world_sha256':dig(P,'<f4'),'actual_source_world_bounds_m':[P.min(0).tolist(),P.max(0).tolist()],'actual_role_linear_rgb':a['color_linear'],'origin':a['origin'],'physical_target':a['physical_target']})
 return {'schema':'anuxeve.sweetgum.dec28.actual_0345_larger_native_source_composition','actual_geometry_sha256':dig(V,'<f4'),'actual_face_offsets_sha256':dig(off,'<i4'),'actual_face_indices_sha256':dig(flat,'<i4'),'actual_material_roles_sha256':dig(mat,'<i4'),'actual_original_source_face_ids_sha256':dig(fid,'<i4'),'actual_current_bark_source_sha256':BARK,'actual_meadow_source_sha256':MEADOW,'actual_source_fields_sha256s':{k:dig(v,'<f4')for k,v in bfields.items()},'actual_visible_leaf_count':len(rows),'actual_scoped_physical_target_count':sum(r['physical_target']for r in rows),'actual_other_visible_source_peers_not_globally_certified':len(rows)-sum(r['physical_target']for r in rows),'actual_leaf_actor_rows':rows,'actual_meadow_source_blades':len(grass['source_grass_rows']),'scope':'Distinct actual .345 source-native composition, not native scene. True original wood topology and prior four explicit triangles, exact later source geometry, actual bark, original terrain and approved source meadow. 82 actual visible source leaf actors; 23 scoped target physical clearance only. No full source contact, native, optics, full lifecycle or production claim.'}
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','anchor','key','donordir','barkdir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh composition receipt');x=compose(a.cold,a.anchor,a.key,a.donordir,a.barkdir);j=manifest(*x)
 with a.out.open('x')as fp:json.dump(j,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),j['actual_visible_leaf_count'],j['actual_scoped_physical_target_count'],flush=True)
if __name__=='__main__':main()
