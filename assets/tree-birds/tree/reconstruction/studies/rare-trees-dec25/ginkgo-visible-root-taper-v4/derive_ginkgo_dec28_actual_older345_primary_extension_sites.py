"""Actual larger Ginkgo age-.345 extension-site correction proposal.
The original source only assigned direct long-shoot leaves to four early
primaries. Use exact original authored station formula, onset clock and
existing template variants at real later first-order branch material rings.
At .345 no actor is awakened before its actual source-derived birth.
Compare new actual source geometry against all existing visible source
actors and actual wood, separately from unqualified legacy older stock.
No native launch, full-stage or photoreal claim.
"""
import argparse,sys,math,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;R=D.parent
sys.path.insert(0,str(R/'ginkgo-tagged-shoot-anatomy-v1'));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts,ring_basis,unit,rotate_between
PH='1f7627d8aad6e1a15ed6ef9f525e90261fb6ba42c7d02965b2cd7b8eb6a01479'
AGE=.345;SEASON=.5
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(D/'Ginkgo-Dec28-Actual-Older-Annual-Cohort-Phenology-Manifest.json')==PH,'exact actual older source identity');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact source member '+n);return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 V=read('Wood-Age-0p345.f32le','<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');L,R0=read('Original-Organ-Rows.json')
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact donor geometry')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC
 c=SPEC['ginkgo'];rows={r['index']:r for r in L};active={}
 for r in L:
  if r['age']>AGE and r['spur']!=-1:continue
  base=(1-smooth((AGE-.30)/.20))*smooth((AGE-r['age'])/.071) if r['spur']==-1 else smooth((AGE-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
  w=r['scale']*base*smooth((SEASON-c['flush']-r['phase']*c['flush_spread'])/.068)
  if w>.018:active[r['index']]=(r,float(w),euler(r['tilt'],r['roll'],r['spin']))
 need(len(active)==86,'actual prior older source visible roster, not claimed physically qualified')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2)
 # Source-only bounded active geometry; never attempt full mature broad search.
 need(len(ids)<100000,'older source local geometry bounded');faces={i:f[o[i]:o[i+1]]for i in ids};worlds=[];actors=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);_,F,T=valid(V,S,F);worlds.append((T,F));actors.append({i:leafgeom(r,V,w,M,lamina,diag)for i,(r,w,M)in active.items()})
 out=[];held=[];future=[];source_hosts={r['host']for r in L+R0};new0=83132
 GOLDEN=math.pi*(3.-math.sqrt(5.));duration=.059*.58/5*2.5
 for aid in (12,13,14,15,16,18):
  q=md['axes'][aid];need(q['order']==1 and 0<q['start']<AGE and not any(r['branch']==aid for r in L),'real source born primary without direct original leaves')
  k=md['offset'][aid];ns=q['sides'];ring=d[k:k+q['rings']*ns].reshape(q['rings'],ns)
  for j0 in range(5):
   t=.36+.58*(j0+.30)/5;birth=q['start']+.022+t*.059;rid=new0+(aid-12)*5+j0
   # Use exact same original ordinal donor from an existing early primary.
   ref=rows[59648+j0];need(ref['branch']==8 and ref['variant']==j0%4,'actual authored existing early template identity')
   w=ref['scale']*smooth((AGE-birth)/duration)
   if w<=.018:
    future.append({'source_axis':aid,'source_station':j0,'birth':birth,'source_actor_id':rid,'actual_weight':float(w)})
    continue
   kr=round(t*(q['rings']-1));spin=q['angle']+j0*GOLDEN;side0=int(spin%math.tau/math.tau*ns)%ns
   candidates=[int(x)for sj,x in sorted(enumerate(ring[kr]),key=lambda z:min(abs(z[0]-side0),ns-abs(z[0]-side0)))if x>=0 and x not in source_hosts][:3]
   row=dict(ref,index=rid,branch=aid,age=birth,spin=spin,spur=0,source_template_actor=ref['index'],source_station=j0);M0=euler(ref['tilt'],ref['roll'],spin)
   cs=[]
   for host in candidates:
    row['host']=host;_,_,ax,rad,side=ring_basis(V,ring,host);w0=float(w*smooth((V[host,2]-.055)/.120))
    dirs=[rad,unit(rad+.45*ax),unit(rad-.45*ax),unit(rad+.45*side),unit(rad-.45*side)]
    mats=[rotate_between(M0[:,1],di)@M0 for di in dirs]
    mats.extend([Rotation.from_rotvec(rad*math.radians(z)).as_matrix()@mats[0]for z in (-24.,24.)])
    for M in mats:
     cc=[];gg=[]
     for diag in (0,1):
      x=leafgeom(dict(row),V,w0,M,lamina,diag);T,F=worlds[diag];l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);h,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0);peer={}
      for i,y in actors[diag].items():
       pp=peer_contacts(x,y)
       if pp:peer[i]=sorted(pp)
      cc.append({'diag':diag,'wood_contacts':sorted(h),'peer_contacts':peer,'intentional_2mm_proximal_hits':e,'prior_actor_count':len(actors[diag])});gg.append(x)
     cs.append((dict(row),M,w0,cc,gg,float(M[:,1]@rad)))
     if not any(x['wood_contacts']or x['peer_contacts']for x in cc):break
    if not any(x['wood_contacts']or x['peer_contacts']for x in cs[-1][3]):break
   if not cs:
    held.append(rid);out.append({'source_axis':aid,'source_station':j0,'source_actor_id':rid,'held':'no retained parent ring host'});continue
   r,M,w0,cc,gg,dot=min(cs,key=lambda c0:sum(len(x['wood_contacts'])+sum(len(y)for y in x['peer_contacts'].values())for x in c0[3]))
   bad=any(x['wood_contacts']or x['peer_contacts']for x in cc)
   if bad:held.append(rid)
   else:
    source_hosts.add(r['host'])
    for diag in (0,1):actors[diag][rid]=gg[diag]
   out.append({'source_actor':r,'actual_ring':kr,'actual_source_host_m':V[r['host']].tolist(),'actual_source_weight':w0,'actual_candidate_matrix':M.tolist(),'actual_radial_dot':dot,'actual_source_checks':cc,'held':bad})
 j0={'schema':'anuxeve.ginkgo.dec28.actual_older345_primary_extension_sites','actual_old_geometry_key_sha256':j['members']['Wood-Age-0p345.f32le']['sha256'],'actual_prior_older_phenology_sha256':PH,'actual_original_legacy_visible_actor_count':len(active),'actual_new_proposed_active_actor_rows':out,'actual_future_held_before_growth_gate':future,'actual_held_actor_ids':held,'actual_qualified_new_actor_count':len(out)-len(held),'scope':'New primary-extension leaf source candidates at actual original later born axes, using existing early long-shoot template station pattern and true source age formula, original donor scale and phase. No previous legacy older actors altered or falsely physically certified. New actors compared both diagonals to all old visible source actors and actual active wood, no native, continuous or optical acceptance.'}
 with a.out.open('x')as fp:json.dump(j0,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),len(out),len(held),flush=True)
if __name__=='__main__':main()
