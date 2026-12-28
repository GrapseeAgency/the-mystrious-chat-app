"""One residual real leaf-peer correction only, preserving actually qualified
all28 host wood checks and every other pose. Rotate existing donor rigidly
about its measured already radial petiole; do not move its source seat.
Both diagonals, actor 50102 vs actual wood and every existing peer."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import geom,wood_contacts,peer_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,leaf_actors,NEW,BASE,STAGE,PROOF
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
PRIOR='85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9';LAST='44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';s=a.cold/'stage';D=Path(__file__).resolve().parent;pr=D/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json';p9=D/'Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json';p14=D/'Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json'
 need(not a.out.exists() and sha(a.key)==NEW and sha(pr)==PROOF and sha(p9)==PRIOR and sha(p14)==LAST and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(s/'source-stage-manifest.json')==STAGE,'exact all28 held source composition')
 last=json.loads(p14.read_bytes());need(all(not r['actual_held_wood_actors'] and list(r['actual_held_peer_pairs'])==['50100:50102'] for r in last['actual_all28_both_diagonal_final_source_clearance']),'only known actual residual pair, all28 wood passed')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((s/'source-stage-manifest.json').read_bytes())
 def read(n,d=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'exact source cache member');return np.fromfile(p,dtype=d) if d else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(s/n)==ss['files'][n]['sha256'],'exact original donor species source')
 sys.path.insert(0,str(s));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');q=json.loads(pr.read_bytes());weights={r['id']:r['candidate_actual_weight']for r in q['existing_leaf_only_expansion_rows']}
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids}
 records={r['actor']:r for r in json.loads(p9.read_bytes())['actual_rows']+last['actual_rows']};rows={r['index']:r for r in L if r['index']in records};old=records[50102];row=rows[50102];M=np.asarray(old['new_rest_matrix']);axis=M[:,1];need(abs(np.linalg.norm(axis)-1.)<1e-9,'qualified radial petiole direction')
 worlds=[];actors=[]
 for diag in (0,1):
  S,F=triangulate([faces[i] for i in ids],ids,diag);S,F,T=valid(V,S,F);ll=leaf_actors(V,L,weights,SPEC['sweetgum'],lamina,diag)
  for id,r in records.items():
   rr=rows[id];need(rr['host']==r['source_host'] and rr['age']==r['birth_age'] and rr['phase']==r['phase'] and rr['scale']==r['source_scale'],'actual source identity unchanged')
   ll[id]=geom(rr,ll[id]['weight'],V,np.asarray(r['new_rest_matrix']),lamina,diag)
  need(len(ll)==28,'all actual source-visible peers');worlds.append((T,F));actors.append(ll)
 tested=[];chosen=None
 for degrees in (0.,-12.,12.,-30.,30.,-45.,45.,-60.,60.):
  Q=Rotation.from_rotvec(axis*np.radians(degrees)).as_matrix()@M;need(np.max(np.abs(Q[:,1]-axis))<1e-9,'actual petiole direction unchanged')
  checks=[]
  for diag in (0,1):
   x=geom(row,actors[diag][50102]['weight'],V,Q,lamina,diag);T,F=worlds[diag];t0=x['t'];lo0=t0.min((0,1));hi0=t0.max((0,1));mask=np.all((T.min(1)<=hi0+1e-9)&(T.max(1)>=lo0-1e-9),axis=1)
   h,e=wood_contacts(x,T[mask],F[mask],faces) if np.any(mask) else (set(),0)
   peers={}
   for other,y in actors[diag].items():
    if other==50102:continue
    p=peer_contacts(x,y)
    if p:peers[other]=sorted(p)
   checks.append({'diag':diag,'actual_wood_contact_pairs':sorted(h),'actual_peer_contact_pairs':peers,'intentional_2mm_petiole_hits':e,'actual_peers_checked':len(actors[diag])-1})
  tested.append({'roll_degrees':degrees,'rows':checks})
  if degrees==0.:need(all(not x['actual_wood_contact_pairs'] and list(x['actual_peer_contact_pairs'])==[50100] for x in checks),'reproduced exact one prior residual pair')
  if all(not x['actual_wood_contact_pairs'] and not x['actual_peer_contact_pairs'] for x in checks):chosen={'roll_degrees':degrees,'matrix':Q.tolist(),'xyz_euler':Rotation.from_matrix(Q).as_euler('xyz').tolist(),'source_seat':row['host'],'unchanged_petiole_radial_dot':float(np.dot(axis,np.asarray(old['actual_radial']))),'source_birth_age':row['age'],'source_phase':row['phase'],'source_scale':row['scale'],'actual_display_weight':actors[0][50102]['weight'],'rows':checks};break
 result={'schema':'anuxeve.sweetgum.dec28.actual_single_residual_petiole_roll_source','actual_source_wood_key_sha256':NEW,'actual_previous9_source_sha256':PRIOR,'actual_previous14_full_all28_hold_sha256':LAST,'actor':50102,'fixed_neighbor':50100,'actual_tested':tested,'actual_selected':chosen,'held':chosen is None,'actual_final_all28_source_static_clearance_qualified':chosen is not None,'scope':'Prior actual all28 checked wood/peers; only actor50102 changes, all 27 actual neighbors checked both diagonals and exact same source wood. Rigid donor roll around already verified radial petiole, insertion/clock/phase/scale unchanged. No native/wind/continuous/optical claim.'}
 with a.out.open('x')as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),None if chosen is None else chosen['roll_degrees'],flush=True)
if __name__=='__main__':main()
