"""Extend exact original five-station juvenile primary shoot template to later real primary source axes22–31 only, at their existing source birth clocks. Existing 50 earlier direct additions and all original IDs remain unchanged. Local host segment collision only, other wood/peers held."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,rotate_between,wood_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler,triangulate,valid
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,msg):
 if not q:raise RuntimeError(msg)
def pin(p,h):need(sha(p)==h,'exact actual source '+p.name);return json.loads(p.read_bytes())
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source output');W=a.workspace
 g=W/'ginkgo-dec28-v3-cache-cold';S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 prior=pin(D/'Ginkgo-Dec28-Actual-Mature-Canopy-Source.json','32df639b66358b9dc151a58c8e571a954e9e33f43c36e9d9350e01848fdd399b');whole=pin(D/'Ginkgo-Dec28-Actual-Whole-Mature-Growth-Annual-Point-Source.json','38d87d036bd7e10a52e738de7618f729d644fbeceab4dfb176532424f68cd6ca');tr=pin(D/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original member');return np.fromfile(p,t) if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(S/n)==j['original_stock_source_sha256'][n],'actual source stock template')
 sys.path.insert(0,str(S));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo'];GOLDEN=math.pi*(3-math.sqrt(5));dur=.059*.58/5*2.5
 md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');L,R=read('Original-Organ-Rows.json');rows={r['index']:r for r in L};used={r['host']for r in L+R};occupied=set(r['index']for r in L+R)
 earlier=[q['actual_source_actor']for q in prior['actual_new_and_preserved_direct_source_actor_rows']];need(len(earlier)==50 and set(r['branch']for r in earlier)==set(range(12,22)),'exact previously authored 50 primary development sites');used.update(r['host']for r in earlier);occupied.update(r['index']for r in earlier)
 axes=[r for r in md['axes']if r['order']==1 and r['id']>21];need([r['id']for r in axes]==list(range(22,32)) and not any(r['branch']in range(22,32)for r in L),'actual real omitted later primary geometry; no prior first-order leaf source')
 V0={};keys={}
 for q in tr['actual_older_mother_rows']:
  age=q['age']
  if age<=.46:continue
  pp=W/'ginkgo-dec28-mature-material-candidate'/f'Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));need(sha(pp)==q['actual_corrected_candidate_key_sha256'],'actual later mother geometry');V0[age]=np.fromfile(pp,'<f4').reshape(-1,3);keys[age]=sha(pp)
 candidates=[];held=[];cnt=0;localfaces=0
 # Whole source face offsets used only to identify exact original local host ring faces.
 facetid=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off))
 for q in axes:
  aid=q['id'];k=md['offset'][aid];ns=q['sides'];ring=dense[k:k+q['rings']*ns].reshape(q['rings'],ns)
  for i in range(5):
   t=.36+.58*(i+.30)/5;born=q['start']+.022+t*.059;rid=83182+(aid-22)*5+i;ref=rows[59648+i];need(rid not in occupied and ref['branch']==8 and ref['variant']==i%4,'new separate candidate source ID and exact original template')
   kr=round(t*(q['rings']-1));spin=q['angle']+i*GOLDEN;side0=int(spin%math.tau/math.tau*ns)%ns;choices=[int(x)for sj,x in sorted(enumerate(ring[kr]),key=lambda z:min(abs(z[0]-side0),ns-abs(z[0]-side0)))if x>=0 and x not in used];need(choices,'actual unoccupied source material node');host=choices[0];used.add(host);occupied.add(rid);row=dict(ref,index=rid,branch=aid,host=host,age=born,spin=spin,spur=0,source_template_actor=ref['index'],source_station=i)
   first=next(age for age,V in V0.items()if ref['scale']*smooth((age-born)/dur)*smooth((V[host,2]-.055)/.120)*smooth((.5-c['flush']-ref['phase']*c['flush_spread'])/.068)>.018)
   _,_,ax,rad,side=ring_basis(V0[first],ring,host);M0=euler(ref['tilt'],ref['roll'],spin);M=rotate_between(M0[:,1],rad)@M0
   v,faces,roles=lamina('ginkgo',row['variant']);v=np.asarray(v,float);states=[]
   near=ring[max(0,kr-2):min(len(ring),kr+3)].flatten();near=near[near>=0];ids=np.unique(facetid[np.isin(flat,near)]);woodfaces={int(f):flat[off[f]:off[f+1]].tolist()for f in ids};need(len(woodfaces)<600,'actual source-local ring scope face limit')
   tris=[triangulate(list(woodfaces.values()),list(woodfaces),diag)for diag in (0,1)];leaftris=[triangulate(faces,range(len(faces)),diag)for diag in (0,1)]
   for age,V in V0.items():
    w=float(row['scale']*smooth((age-born)/dur)*smooth((V[host,2]-.055)/.120)*smooth((.5-c['flush']-row['phase']*c['flush_spread'])/.068));st={'age':age,'actual_source_display_weight':w,'actual_visible':w>.018}
    if w>.018:
     X=v*w@M.T+V[host];h=[];kr0,sr,ax0,rad0,side=ring_basis(V,ring,host);radialdot=float(np.dot(M[:,1],rad0));need(np.isfinite(X).all(),'actual donor world source')
     for diag in (0,1):
      S,F,T=valid(V,*tris[diag]);s,f,tt=valid(X,*leaftris[diag]);localfaces+=len(F);r={'t':tt,'f':f,'role':np.asarray(roles)[f],'host':host,'seat':V[host].astype(float),'row':row};bad,e=wood_contacts(r,T,F,woodfaces);h.append({'diagonal':diag,'actual_exact_local_host_triangle_count':len(F),'actual_strict_nonintentional_pairs':sorted([list(z)for z in bad]),'actual_intentional_petiole_seat_crosses':e})
     st.update(actual_world_sha256=dig(X),actual_source_host_m=V[host].tolist(),actual_world_bounds_m=[np.asarray(X,'<f4').min(0).tolist(),np.asarray(X,'<f4').max(0).tolist()],actual_petiole_rest_radial_dot=radialdot,actual_local_source_checks=h);cnt+=1
     if any(x['actual_strict_nonintentional_pairs']for x in h):held.append((rid,age))
    states.append(st)
   candidates.append({'actual_new_source_candidate_actor':row,'actual_original_donor_sha256':dig(v,'<f8'),'actual_source_rest_matrix':M.tolist(),'actual_first_source_visible_age':first,'actual_material_ring':kr,'actual_local_original_source_face_ids_sha256':dig(np.asarray(ids),'<i4'),'actual_adult_source_states':states})
 stages=[]
 for age,V in V0.items():
  visible=[next(s for s in r['actual_adult_source_states']if s['age']==age)for r in candidates];visible=[s for s in visible if s['actual_visible']];top=float(V[:,2].max());st=next(r for r in whole['actual_whole_mother_rows']if r['age']==age);upper=[s for s in visible if s['actual_source_host_m'][2]>.7*top];stages.append({'age':age,'actual_prior_visible_count':st['actual_visible_count'],'actual_candidate_new_visible':len(visible),'actual_candidates_upper30_percent':len(upper),'actual_prior_upper30_visible':sum(x['leaf_count']for x in st['actual_source_height_bins'][7:]),'actual_candidate_maximum_source_host_z':max((p['actual_source_host_m'][2]for p in visible),default=None)})
 result={'schema':'anuxeve.ginkgo.dec28.actual_later_upper_primary_extension_source','actual_source_geometry_sha256s':keys,'actual_prior_50_primary_source_unchanged':True,'actual_new_source_candidate_count':len(candidates),'actual_new_source_actor_rows':candidates,'actual_original_source_ids_preserved':True,'actual_local_visible_pose_count':cnt,'actual_local_triangle_comparisons_available':localfaces,'actual_local_source_held_actor_age_pairs':held,'actual_later_source_stage_summary':stages,'scope':'New source proposals exclusively along previously unoccupied real first-order axes22–31. Original anatomical five alternating source-station template, actual source axis start and inherited .022+.059*t birth, same donor, no premature visible leaf. Actual local source ring faces on both diagonals only; full other wood/peer/wind/temporal contacts and native/optics remain held.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),cnt,len(held),[(r['age'],r['actual_candidate_new_visible'],r['actual_candidates_upper30_percent'])for r in stages],flush=True)
if __name__=='__main__':main()
