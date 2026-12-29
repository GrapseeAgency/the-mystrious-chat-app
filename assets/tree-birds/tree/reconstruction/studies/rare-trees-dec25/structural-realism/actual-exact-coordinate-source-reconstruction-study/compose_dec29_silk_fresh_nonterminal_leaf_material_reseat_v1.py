"""Recover physically held adult Albizia nonterminal leaves without adding
actors. True living material station within original
inter-node Voronoi interval, original rank/clock/donor and exact canopy retained."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire,scalar
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CONTACT_KERNEL
from derive_dec28_silk_jac_species_seasonal_cohort_events_v1 import phase
def main(out):
 A=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
 C=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';c=need(C/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a');cr=need(C/'fresh-silk-mature-whole-canopy-common-subset-source-receipt.json','d12a11b7bd570bd9f8d64f70e6c7928e7ad8147eaf1c74a89df52702b9429f8b')
 P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a')
 H=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 REC=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9');RR=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery-receipt.json','de5683211b4156cf32698885b359c1543f2f067244b3bb3d8814d073d56b2a33');J=json.loads(A.read_bytes());R0=json.loads(cr.read_bytes());DG=json.loads(H.read_bytes());Z=np.load(REC,allow_pickle=False);W=np.load(P,allow_pickle=False);K={};exec(compile(CONTACT_KERNEL.read_bytes(),CONTACT_KERNEL.name,'exec'),K)
 leaf=J['leaf_anchor_witnesses'];ids=Z['all_original_adult_actor_ids'];events=Z['all_original_actor_events'];ix={int(i):k for k,i in enumerate(ids)};qualified=set(int(i)for i in Z['source_actor_ids']);actual_ids=Z['source_actor_ids'];axids=Z['source_actor_axis'];F=Z['source_frames'];wood=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];order={};by={}
 for i in ids:by.setdefault(leaf[int(i)]['axis'],[]).append(int(i))
 for a,k in by.items():
  for j,i in enumerate(sorted(k,key=lambda i:(leaf[i]['station'],leaf[i]['name']))):order[i]=j
 heldids=R0['actual_physical_bad_socket_actors_held'];terminal=[i for i in heldids if leaf[i]['station']<.98 and i not in qualified];assert len(terminal)==32 and not qualified.intersection(terminal)
 donor={r['variant']:r for r in DG['rows']};cache={k:{x:W[f'donor_{k}_{x}']for x in('root_vertices','root_adaptive_vertex_indices','root_center_vertex_index','root_triangles')}for k in range(2,7)}
 def root(k,loc,M,r):
  p=cache[k];v=p['root_vertices'].copy().astype('f8');ix=p['root_adaptive_vertex_indices'];cc=v[int(p['root_center_vertex_index'])];v[ix]=cc+(v[ix]-cc)*r;return (v@M.T+loc)[p['root_triangles']]
 report=[];held=[];archive={}
 for i in terminal:
  row=leaf[i];ax=row['axis'];orig=float(row['station']);N,M=sh[ax];previous=max([float(leaf[k]['station'])for k in by[ax]if float(leaf[k]['station'])<orig],default=0.)
  # Actual last intended node interval only, no change of rank or
  # previous genuine station; at least half original internode retained.
  following=min([float(leaf[k]['station'])for k in by[ax]if float(leaf[k]['station'])>orig],default=1.);low=(previous+orig)*.5;high=(following+orig)*.5;var=2+int(scalar(row['name']+'|adult donor')*5);pet0=donor[var]['actual_base_petiolar_radius_m']
  WW=wood[:,off[ax]:off[ax+1]].astype('f8').reshape(len(F),N,M,3);TT=[tuple(v.reshape(-1,3)[wire(N,M,f)]for f in (0,1))for v in WW];theta=2*np.pi*scalar(str(ax)+'|stable adult first alternate')+order[i]*np.radians(141.5322423235814)+(scalar(row['name']+'|small angular variation')-.5)*.16
  neighbors=[k for k in np.flatnonzero(axids==ax)if abs(float(Z['source_actor_stations'][k])-orig)<.25]
  def measure(u):
   out=[]
   for fi,(v,tri)in enumerate(zip(WW,TT)):
    C0=v.mean(1);x=u*(N-1);j=min(N-2,int(x));q=x-j;v0=C0[j+1]-C0[j]
    if np.linalg.norm(v0)<1e-8:return
    tang=unit(v0);c0=C0[j]*(1-q)+C0[j+1]*q;ref=(v[j,0]-C0[j])*(1-q)+(v[j+1,0]-C0[j+1])*q;ref-=tang*(ref@tang)
    if np.linalg.norm(ref)<1e-9:return
    ref=unit(ref);side=unit(np.cross(tang,ref));radial=unit(ref*np.cos(theta)+side*np.sin(theta));E=[hits(t,c0,radial)for t in tri]+[hits(t,c0,-radial)for t in tri]
    if not all(len(e)%2 for e in E)or min(e[0]for e in E[:2])<.00035:return
    r=float(min(e[0]for e in E[:2]));pet=min(float(pet0),.32*r);seat=c0+radial*(r-.65*pet)
    if not all(len(hits(t,seat,radial))%2 and len(hits(t,seat+2*pet*radial,radial))%2==0 for t in tri):return
    rise=np.array([0.,0.,1.]);Y=unit(radial+(.10+.18*scalar(row['name']+'|tip raise'))*rise);xx=np.cross(Y,rise)
    if np.linalg.norm(xx)<1e-6:xx=np.cross(Y,tang)
    xx=unit(xx);zz=unit(np.cross(xx,Y));B=np.column_stack((xx,Y,zz));r0=root(var,seat,B,pet/pet0);nn=0
    for k in neighbors:
     kk=int(Z['source_actor_donor_variants'][k]);old=root(kk,Z['source_actor_world_locations'][fi,k],Z['source_actor_world_basis'][fi,k],Z['source_actor_parent_radius_and_petiole_base'][fi,k,2]);n0,h0=pairs(r0,old,K);nn+=n0
     if len(h0):return
    gn,at,op=phase(events[ix[i]],float(F[fi]));out.append((seat,B,[r,pet,pet/pet0],gn,at,op,nn,[float(E[0][0]),float(E[1][0])]))
   return out
  # Deterministic nearest physical viable material location; all selected
  # dates same station. No actual source tip extrapolation.
  choice=None
  for u in sorted(np.r_[np.linspace(orig,low,33),np.linspace(orig,high,33)[1:]],key=lambda x:abs(x-orig)):
   result=measure(float(u))
   if result is not None:choice=(float(u),result);break
  if choice is None:held.append([i,ax,orig,previous,'no actual five-date subapical material support and proximal neighbor clearance']);continue
  u,rr=choice;key=f'actor_{i:04d}';archive[key+'_locations']=np.asarray([q[0]for q in rr],dtype='f4');archive[key+'_basis']=np.asarray([q[1]for q in rr],dtype='f4');archive[key+'_radii']=np.asarray([q[2]for q in rr],dtype='f4');archive[key+'_generation']=np.asarray([q[3]for q in rr],dtype='i1');archive[key+'_gate']=np.asarray([q[4]for q in rr],dtype='i1');archive[key+'_opening']=np.asarray([q[5]for q in rr],dtype='f4');report.append(dict(actual_old_actor_id=i,actual_original_parent_axis=ax,actual_old_station=orig,actual_previous_original_station=previous,actual_next_original_station=following,fresh_same_internode_actual_material_station=u,actual_original_rank=order[i],actual_original_adult_donor=var,actual_leaf_clock_unchanged=True,actual_five_date_parent_radii=[q[2][0]for q in rr],actual_neighbor_root_narrow_counts=[q[6]for q in rr],actual_five_date_fan_exits=[q[7]for q in rr]))
 assert len(report)+len(held)==32
 # Original actor IDs and qualified old canopy never remove/duplicate.
 # New same-axis candidate pair cross-check if a source axis has two
 # old terminal actors in the considered set.
 bad=set();co=[]
 for i,a in enumerate(report):
  for b in report[i+1:]:
   if a['actual_original_parent_axis']!=b['actual_original_parent_axis']:continue
   if abs(a['fresh_same_internode_actual_material_station']-b['fresh_same_internode_actual_material_station'])<1e-6:bad.update((a['actual_old_actor_id'],b['actual_old_actor_id']));continue
   aa=f'actor_{a["actual_old_actor_id"]:04d}';bb=f'actor_{b["actual_old_actor_id"]:04d}'
   for fi in range(5):
    p=root(a['actual_original_adult_donor'],archive[aa+'_locations'][fi],archive[aa+'_basis'][fi],archive[aa+'_radii'][fi,2]);q=root(b['actual_original_adult_donor'],archive[bb+'_locations'][fi],archive[bb+'_basis'][fi],archive[bb+'_radii'][fi,2]);n,hit=pairs(p,q,K);co.append([a['actual_old_actor_id'],b['actual_old_actor_id'],fi,n,len(hit)])
    if len(hit):bad.update((a['actual_old_actor_id'],b['actual_old_actor_id']))
 report=[r for r in report if r['actual_old_actor_id']not in bad];archive={k:v for k,v in archive.items()if int(k.split('_')[1])not in bad}
 assert len(report)+len(held)+len(bad)==32
 assert not out.exists();out.mkdir();p=out/'fresh-silk-nonterminal-leaf-material-reseat.npz';np.savez_compressed(p,**archive);r=out/'fresh-silk-nonterminal-leaf-material-reseat-receipt.json';r.write_text(json.dumps(dict(scope='Fresh same-original-actor subapical material reseat subset for 32 actual held nonterminal adult Albizia leaves. Closest actual living material coordinate in within halfway to either adjacent original node, exact original actor/rank/clock/donor, all five selected dates and both source fan parent ray/min .35mm and actual neighboring pulvinus-root strict checks. Old source original station and all old canopy retained. Full distal leaf/branch and cross-crown contacts, continuous, native/art held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,c,cr,REC,RR,P,H,CONTACT_KERNEL)},actual_old_nonterminal_held_count=32,actual_selected_fresh_same_actor_count=len(report),actual_other_held_count=len(held),actual_simultaneous_new_root_holds=sorted(bad),actual_original_whole_canopy_hold_preserved=True,actual_source_subset_pass=bool(report),actual_rows=report,actual_holds=held,actual_simultaneous_checks=co,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in archive.items()}),indent=2)+'\n');print(sha(r),len(report),len(held),len(bad),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
