"""Actual Sweetgum complete established juvenile source composition:
qualified lower material-centerline growth scale, four explicit physical
collar triangles, true nonconvex leaf lamina and existing surface-conformed
veins, three qualified heteroblastic leader donors and two measured distal
feet. All30 original source leaf actors against actual wood and peers,
both remaining wood/petiole diagonals. No native launch."""
import argparse,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler,BASE,STAGE,PROOF
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import geom,wood_contacts,peer_contacts
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
KEY='f1b083e445dbf60ec65c7b9a740658471c257583311165ee2c9174e11942c54d'
LOW='13a4e5bebd98a5d72f9c89cf93896772367faadd512aa59faa00ffa6388440c1'
EXPLICIT='80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38'
DONORS='ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9'
HET='42a1825c1204cf85608cc93e4c4719a94bd868786bbe38f292aab1f59b682198'
P9='85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9';P14='44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c';LAST='6d4af0cc6a6e3d442d45f336c5c3ec1c9382dfa136d71f22328062ba7fd1611e';DISTAL='7beeac1148b2d968fcea46dac49006f12f19465e185033f5dcf85f538613e30d'
def dig(a,t='<f8'):
 return hashlib.sha256(np.ascontiguousarray(a,dtype=t).tobytes()).hexdigest()
def source_donor(row,manifest,donors,lamina):
 """Exact original retained source-material ID map permits the two
 measured distal feet and three mature donor/old nursery feet without
 touching any actual new conforming vein geometry."""
 nur=row['spur']==-1;hetero=row['index']in (7,8,9)
 q=manifest[(nur and not hetero,row['variant'])];data=donors[(nur and not hetero,row['variant'])]
 V=np.asarray(data['vertices'],float).copy();f=data['faces'];m=data['roles'];ret=q['actual_nonconvex_blade_retessellation']['actual_original_source_retained_vertex_ids'];mapping={int(v):i for i,v in enumerate(ret)}
 if hetero:
  new=np.asarray(lamina('sweetgum',row['variant'],False)[0],float);old=np.asarray(lamina('sweetgum',row['variant'],True)[0],float)
  i0=np.flatnonzero((new[:,1]==0)&(np.linalg.norm(new[:,[0,2]],axis=1)>0));i1=np.flatnonzero((old[:,1]==0)&(np.linalg.norm(old[:,[0,2]],axis=1)>0));need(len(i0)==len(i1)==5,'actual original upper three source nursery foot ring')
  ii=[mapping[int(i)]for i in i0];need(np.array_equal(V[ii],new[i0]),'actual original refined adult donor foot mapping');V[ii]=old[i1]
 if '_foot_source' in row:
  ii=[mapping[int(i)]for i in row['_foot_source']];need(len(ii)==5 and np.all(V[ii,1]==0),'actual original distal narrow foot mapping')
  V[np.asarray(ii)[:,None],[0,2]]*=row['_foot_scale']
 return V,f,m
def source_rows(cold,key,donordir):
 g=cold/'geometry';s=cold/'stage';need(sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(s/'source-stage-manifest.json')==STAGE and sha(key)==KEY,'actual qualified lower established key')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((s/'source-stage-manifest.json').read_bytes())
 def read(n,t=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original source member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 def pin(name,h):
  p=D/name;need(sha(p)==h,'actual source clearance pin');return json.loads(p.read_bytes())
 low=pin('Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-And-All30-Source-Clearance.json',LOW);ex=pin('Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar-Explicit-Triangles-Source-Clearance.json',EXPLICIT);het=pin('Sweetgum-Dec28-Actual-Upper-Leader-Heteroblasty-Three-Source-Clearance.json',HET);dm=pin('Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json',DONORS)
 need(not low['held']and not ex['held']and not het['held']and ex['actual_source_geometry_key_sha256']==KEY and [r['actor']for r in het['actual_target_existing_leaf_donors']]==[7,8,9],'actual lower architecture, explicit collar and upper donor source qualification')
 cv=pin('Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json',PROOF);n=pin('Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json',P9);f=pin('Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json',P14);last=pin('Sweetgum-Dec28-Residual50102-Actual-Petiole-Roll-Source-Candidate.json',LAST);distal=pin('Sweetgum-Dec28-Actual-Distal-Petiole-Foot-Source-Candidate.json',DISTAL)
 need(last['actual_final_all28_source_static_clearance_qualified']and not distal['held_axes'],'actual earlier source leaf clearance')
 for name in ('botanical_geometry.py','botanical_presets.py'):need(sha(s/name)==ss['files'][name]['sha256'],'actual original donor source')
 sys.path.insert(0,str(s));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f0=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json')
 weights={r['id']:r['candidate_actual_weight']for r in cv['existing_leaf_only_expansion_rows']};records={r['actor']:r for r in n['actual_rows']+f['actual_rows']};records[50102]={**records[50102],'new_rest_matrix':last['actual_selected']['matrix']}
 ids=low['rows'][0]['actual_all30_leaf_actor_ids'];rowmap={r['index']:dict(r)for r in L if r['index']in ids};expected=[]
 for i,r in sorted(rowmap.items()):
  w=weights[i]if i in weights else r['scale'];rec=records.get(i)
  if rec:
   need(rec['source_host']==r['host']and rec['birth_age']==r['age']and rec['phase']==r['phase']and rec['source_scale']==r['scale']and abs(rec['actual_display_scale']-w)<1e-9,'actual original qualified source identity/weight')
   M=np.asarray(rec['new_rest_matrix'])
  else:M=euler(r['tilt'],r['roll'],r['spin'])
  expected.append((r,w,M))
 for re in distal['source_candidate_rows']:
  r=dict(re['actual_source_new_actor']);r['_foot_source']=re['actual_source_foot_vertices'];r['_foot_scale']=re['actual_source_foot_scale'];expected.append((r,float(r['scale']),np.asarray(re['actual_candidate_matrix'])))
 need(sorted(r['index']for r,w,M in expected)==ids and len(expected)==30,'actual all30 retained original source actors')
 manifests={(r['nursery'],r['source_variant']):r for r in dm['actual_all8_original_source_donors']};data={}
 for key0,q in manifests.items():
  p=donordir/q['actual_output_file'];need(sha(p)==q['actual_output_sha256']and p.stat().st_size==q['actual_output_bytes'],'actual exact refined original donor geometry file');data[key0]=json.loads(p.read_bytes())
 need(len(manifests)==len(data)==8,'actual all eight source donors')
 return V,o,f0,expected,manifests,data,lamina,ex
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','donordir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh receipt');V,o,f,expected,manifest,donors,lamina,ex=source_rows(a.cold,a.key,a.donordir)
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};overrides={r['actual_original_source_face_id']:r['actual_explicit_native_triangles']for r in ex['actual_exact_four_source_quad_overrides']};checks=[];source_rows0=[]
 local={}
 for r,w,M in expected:
  vv,ff,mm=source_donor(r,manifest,donors,lamina);local[r['index']]=(vv,ff,mm)
  source_rows0.append({'source_id':r['index'],'actual_source_host':r['host'],'actual_source_birth':r['age'],'actual_source_phase':r['phase'],'actual_source_scale':r['scale'],'actual_display_scale':w,'actual_source_host_m':V[r['host']].tolist(),'actual_refined_donor_vertices':len(vv),'actual_refined_donor_faces':len(ff),'actual_refined_donor_coords_sha256':dig(vv),'actual_rest_matrix':M.tolist()})
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag)
  # Four original nonplanar quad faces use exact previously qualified
  # alternate diagonal triangles; all other source wood faces unchanged.
  keep=~np.isin(F,np.asarray(list(overrides),np.int32));S=np.concatenate((S[keep],np.asarray([t for q in overrides.values()for t in q],np.int32)));F=np.r_[F[keep],np.repeat(np.asarray(list(overrides),np.int32),2)]
  S,F,T=valid(V,S,F);lo1=T.min(1);hi1=T.max(1);actors={};hw={};hp={};e0=0
  for r,w,M in expected:
   vv,ff,mm=local[r['index']]
   def lam(kind,i,nur):return vv,ff,mm
   x=geom(r,w,V,M,lam,diag);actors[r['index']]=x;t=x['t'];l=t.min((0,1));u=t.max((0,1));mask=np.all((lo1<=u+1e-9)&(hi1>=l-1e-9),axis=1);hh,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);e0+=e
   if hh:hw[r['index']]=sorted(hh)
  ii=sorted(actors);peerchecks=0
  for k,i in enumerate(ii):
   for j in ii[k+1:]:
    x=actors[i];y=actors[j]
    # Actual disjoint complete world AABB fast reject; overlapping real
    # actor bounds go through original strict triangle narrow phase.
    if np.any(x['t'].max((0,1))<y['t'].min((0,1)))or np.any(y['t'].max((0,1))<x['t'].min((0,1))):continue
    peerchecks+=1;hh=peer_contacts(x,y)
    if hh:hp[f'{i}:{j}']=sorted(hh)
  checks.append({'diag':diag,'actual_source_wood_triangles':len(T),'actual_refined_leaf_actor_count':len(actors),'actual_refined_leaf_world_triangle_count':sum(len(x['t'])for x in actors.values()),'actual_complete_peer_pair_count':len(ii)*(len(ii)-1)//2,'actual_nonseparated_peer_narrow_count':peerchecks,'actual_held_leaf_wood_actors':hw,'actual_held_leaf_peer_pairs':hp,'actual_intentional_own_2mm_pairs':e0})
  print(diag,'wood held',len(hw),'peer held',len(hp),'actual refined leaf triangles',checks[-1]['actual_refined_leaf_world_triangle_count'],flush=True)
 result={'schema':'anuxeve.sweetgum.dec28.actual_complete_established_young_architecture_refined_donor_source_clearance','actual_source_key_sha256':KEY,'actual_lower_leader_source_clearance_sha256':LOW,'actual_wood_explicit_triangle_source_sha256':EXPLICIT,'actual_eight_donor_manifest_sha256':DONORS,'actual_upper_three_heteroblasty_source_sha256':HET,'actual_all30_existing_source_actor_rows':source_rows0,'rows':checks,'held':any(r['actual_held_leaf_wood_actors']or r['actual_held_leaf_peer_pairs']for r in checks),'scope':'Actual all30 existing qualified source leaf sites and true corrected donor geometry, physically checked against actual complete wood explicit source triangulation and all peer actors. No new leaf sites or source density; native/continuous growth/wind/optic acceptance not claimed.'}
 with a.out.open('x')as fp:json.dump(result,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),result['held'],flush=True)
if __name__=='__main__':main()
